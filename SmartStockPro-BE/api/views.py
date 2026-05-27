from .serializers import *
from .models import *
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.views import APIView
from rest_framework import generics, viewsets, permissions
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction
from django.db.models import Q
from dotenv import load_dotenv
import math

load_dotenv()


class LoginView(APIView):
    def post(self, request):
        username = request.data.get("username")
        password = request.data.get("password")

        user = User.objects.filter(username=username).first()
        if user is None:
            user = User.objects.filter(email=username).first()
        if user is None:
            raise AuthenticationFailed("User not Found")

        if not user.check_password(password):
            raise AuthenticationFailed("Incorrect Password!")

        tokens = RefreshToken.for_user(user)

        return Response(
            {
                "access": str(tokens.access_token),
                "refresh": str(tokens),
                "username": user.username,
                "userid": user.id,
                "role": user.role,
                "warehouseid": user.warehouse_id.id if user.warehouse_id else None,
            }
        )


class CategoryListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        cat = Category.objects.all().order_by("category_name")

        serial = CategorySerializer(cat, many=True)
        return Response(serial.data)
    
class WarehouseListView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, format=None):
        ware = Warehouse.objects.all().order_by("id")
        user = request.user
        # if user.warehouse_id_id:
            # ware = ware.exclude(id=user.warehouse_id_id)

        serial = WarehouseSerializer(ware, many=True)
        return Response(serial.data)


class WarehouseItemListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        user = request.user
        query = request.GET.get("query", "")
        category = request.GET.getlist("category", None)
        page_len = int(request.GET.get("page_len", 10))
        ware_id = request.GET.get("ware_id", None)
        

        try:
            page = int(request.GET.get("page", 1))
            if page < 1:
                page = 1
        except ValueError:
            page = 1

        if not ware_id:
            ware_id = user.warehouse_id_id
            
        
        stock = (
            InventoryStock.objects.filter(warehouse_id=ware_id)
            .select_related("product", 'product__category')
            .order_by("id")
        )

        if query:
            stock = stock.filter(
                Q(product__product_name__icontains=query)
                | Q(product__sku__icontains=query)
            )
            
        if category and category != '':
            stock = stock.filter(product__category_id__in=category)

        total_items = stock.count()
        total_pages = math.ceil(total_items / page_len) if total_items > 0 else 1
        start = (page - 1) * page_len
        end = start + page_len

        stock = stock[start:end]

        serial = WarehouseItemSerializer(stock, many=True)
        return Response(
            {
                "data": serial.data,
                "pagin": {
                    "current_page": page,
                    "page_len": page_len,
                    "total_items": total_items,
                    "total_pages": total_pages,
                },
            }
        )

    
class CreateInventoryTransactionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, format=None):
        user = request.user
        serializer = CreateTransactionSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated_data = serializer.validated_data
        tx_type = validated_data['transaction_type']
        source_wh = validated_data.get('source_warehouse')
        dest_wh = validated_data.get('destination_warehouse')
        items_data = validated_data['items']

        # ✨ Membuka blok aman transaksi database (ACID Principle)
        try:
            with transaction.atomic():
                # 1. Rekam data induk Transaksi
                tx = Transaction.objects.create(
                    user=user,
                    transaction_type=tx_type,
                    source_warehouse=source_wh,
                    destination_warehouse=dest_wh,
                    completion_status=  False if tx_type == 'transfer' else True # Langsung diselesaikan
                )
                

                # 2. Iterasi setiap item produk yang dikirim oleh frontend
                for item in items_data:
                    product_id = item['product_id']
                    count = item['count']
                    price = item['singular_price']

                    # Pastikan produknya valid di database master
                    try:
                        product = Product.objects.get(id=product_id)
                    except Product.DoesNotExist:
                        raise ValueError(f"Produk dengan ID {product_id} tidak ditemukan.")

                    # --- LOGIKA A: STOCK IN (Barang Masuk) ---
                    if tx_type == 'in':
                        stock_record, created = InventoryStock.objects.get_or_create(
                            warehouse=dest_wh,
                            product=product,
                            defaults={'current_stock': 0}
                        )
                        stock_record.current_stock += count
                        stock_record.save()

                    # --- LOGIKA B: STOCK OUT (Barang Keluar) ---
                    elif tx_type == 'out':
                        try:
                            stock_record = InventoryStock.objects.get(warehouse=source_wh, product=product)
                        except InventoryStock.DoesNotExist:
                            raise ValueError(f"Stok produk '{product.product_name}' tidak ditemukan di gudang asal.")

                        if stock_record.current_stock < count:
                            raise ValueError(f"Stok tidak mencukupi untuk '{product.product_name}'. Sisa: {stock_record.current_stock}")

                        stock_record.current_stock -= count
                        stock_record.save()

                    # --- LOGIKA C: TRANSFER ANTAR GUDANG ---
                    elif tx_type == 'transfer':
                        # Kurangi stok di gudang asal
                        try:
                            source_stock = InventoryStock.objects.get(warehouse=source_wh, product=product)
                        except InventoryStock.DoesNotExist:
                            raise ValueError(f"Stok produk '{product.product_name}' tidak ditemukan di gudang asal.")

                        if source_stock.current_stock < count:
                            raise ValueError(f"Stok di gudang asal kurang untuk '{product.product_name}'. Sisa: {source_stock.current_stock}")

                        source_stock.current_stock -= count
                        source_stock.save()

                        # # Tambahkan stok di gudang tujuan
                        # dest_stock, created = InventoryStock.objects.get_or_create(
                        #     warehouse=dest_wh,
                        #     product=product,
                        #     defaults={'current_stock': 0}
                        # )
                        # dest_stock.current_stock += count
                        # dest_stock.save()
                        
                    # 3. Catat history ke detail transaksi logistik
                    TransactionDetail.objects.create(
                        transaction=tx,
                        product=product,
                        count=count,
                        singular_price=price,
                        stock_leftover=stock_record.current_stock if tx_type != 'transfer' else source_stock.current_stock
                    )

                # 4. Amankan dengan menulis Audit Log aktivitas staff
                AuditLog.objects.create(
                    user=user,
                    action=f"CREATE_TRANSACTION_{tx_type.upper()}_ID_{tx.id}",
                    ip_address=request.META.get('REMOTE_ADDR')
                )

            # Jika berhasil melewati blok atomic tanpa crash/error
            return Response({
                "message": "Transaksi berhasil disimpan, stok gudang diperbarui.",
                "transaction_id": tx.id
            }, status=status.HTTP_201_CREATED)

        except ValueError as e:
            # Otomatis dibatalkan secara atomic jika kondisi bisnis melanggar aturan (misal: low stock)
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            # Fallback jika terjadi error sistem internal database
            return Response({"error": "Terjadi kesalahan internal pada server database."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
class TransactionListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, format=None):
        user = request.user
        query = request.GET.get("query", "")
        category = request.GET.getlist("category", None)
        page_len = int(request.GET.get("page_len", 10))
        ware_id = request.GET.get("ware_id", None)
        
        try:
            page = int(request.GET.get("page", 1))
            if page < 1:
                page = 1
        except ValueError:
            page = 1

        if not ware_id:
            ware_id = user.warehouse_id_id
            
        trans = Transaction.objects.filter(Q(destination_warehouse_id=ware_id) | Q(source_warehouse_id=ware_id)).order_by('completion_status')
        trans = trans.filter(transaction_type = 'transfer')
        
        total_items = trans.count()
        total_pages = math.ceil(total_items / page_len) if total_items > 0 else 1
        start = (page - 1) * page_len
        end = start + page_len

        trans = trans[start:end]

        serial = TransactionSerializer(trans, many=True)
        return Response(
            {
                "data": serial.data,
                "pagin": {
                    "current_page": page,
                    "page_len": page_len,
                    "total_items": total_items,
                    "total_pages": total_pages,
                },
            }
        )