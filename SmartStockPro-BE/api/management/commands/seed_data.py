import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from api.models import Warehouse, Category, Supplier, Product, InventoryStock, Transaction, TransactionDetail, AuditLog

User = get_user_model()

class Command(BaseCommand):
    help = 'Mengisi data dummy komprehensif (seeding) untuk sistem SmartStock Pro'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('Memulai proses seeding data skala penuh...'))

        # 1. Bersihkan data lama untuk menghindari pelanggaran Unique Constraints / FK Constraints
        AuditLog.objects.all().delete()
        InventoryStock.objects.all().delete()
        TransactionDetail.objects.all().delete()
        Transaction.objects.all().delete()
        Product.objects.all().delete()
        Supplier.objects.all().delete()
        Category.objects.all().delete()
        User.objects.all().delete()
        Warehouse.objects.all().delete()

        self.stdout.write('Database lama telah dibersihkan secara menyeluruh.')

        # 2. Seed 5 Gudang Utama
        warehouses_data = [
            {"warehouse_name": "Gudang Utama Jakarta", "city": "Jakarta", "latitude": -6.2088, "longitude": 106.8456},
            {"warehouse_name": "Gudang Regional Surabaya", "city": "Surabaya", "latitude": -7.2575, "longitude": 112.7521},
            {"warehouse_name": "Gudang Hub Bandung", "city": "Bandung", "latitude": -6.9175, "longitude": 107.6191},
            {"warehouse_name": "Gudang Transit Medan", "city": "Medan", "latitude": 3.5952, "longitude": 98.6722},
            {"warehouse_name": "Gudang Logistik Makassar", "city": "Makassar", "latitude": -5.1477, "longitude": 119.4327},
        ]
        warehouses = []
        for w_data in warehouses_data:
            w = Warehouse.objects.create(**w_data)
            warehouses.append(w)
        self.stdout.write(self.style.SUCCESS(f'Berhasil membuat {len(warehouses)} objek entitas gudang.'))

        # 3. Seed Pengguna Global (Tanpa Afiliasi Gudang Fisik)
        admin_user = User.objects.create_superuser(
            username='admin_melnn',
            email='admin@majubersama.com',
            role='Admin'
        )
        admin_user.set_password('password_0')
        admin_user.save()
        
        viewer_user = User.objects.create_user(
            username='eksekutif_viewer',
            email='viewer@majubersama.com',
            role='Viewer'
        )
        viewer_user.set_password('password_0')
        viewer_user.save()

        # 4. SPREAD USERS: Iterasi untuk membuat 1 Manager dan 1 Staff di SETIAP Gudang
        managers_pool = []
        staff_pool = []

        for index, wh in enumerate(warehouses, start=1):
            city_slug = wh.city.lower()
            
            # Pembuatan Akun Manager untuk Gudang Terkait
            manager = User.objects.create_user(
                username=f'manager_{city_slug}',
                email=f'manager.{city_slug}@majubersama.com',
                role='Manager',
                warehouse_id=wh.id  # Menyimpan nilai ID integer mentah
            )
            manager.set_password('password_0') # Enkripsi password hashing Django standar
            manager.save()
            managers_pool.append(manager)

            # Pembuatan Akun Staff Lapangan untuk Gudang Terkait
            staff = User.objects.create_user(
                username=f'staff_{city_slug}',
                email=f'staff.{city_slug}@majubersama.com',
                role='Staff',
                warehouse_id=wh.id  # Menyimpan nilai ID integer mentah
            )
            staff.set_password('password_0')
            staff.save()
            staff_pool.append(staff)

        self.stdout.write(self.style.SUCCESS(
            f'Berhasil menyebarkan pengguna: Total {User.objects.count()} user dibuat '
            f'(Termasuk 1 Manager & 1 Staff khusus di masing-masing dari {len(warehouses)} gudang).'
        ))

        # 5. Seed Kategori Produk
        categories_name = ['Smartphone', 'Laptop & PC', 'Audio & Speaker', 'Televisi', 'Aksesoris']
        categories = [Category.objects.create(category_name=name) for name in categories_name]

        # 6. Seed Suppliers
        suppliers_data = [
            {"supplier_name": "PT Elektronik Maju Jaya", "contact_number": "+6281234567890"},
            {"supplier_name": "Global Tech Distribution", "contact_number": "+6281987654321"},
            {"supplier_name": "Sinar Audio Indonesia", "contact_number": "+6285211223344"},
        ]
        suppliers = [Supplier.objects.create(**s_data) for s_data in suppliers_data]

        # 7. Seed Katalog Master Produk Lengkap
        products_data = [
            {"product_name": "iPhone 15 Pro Max 256GB", "sku": "SP-IPH15PM-01", "buy_price": 20000000, "sell_price": 23500000, "minimum_stock": 15, "category_id": categories[0].id, "supplier_id": suppliers[1].id},
            {"product_name": "Samsung Galaxy S24 Ultra", "sku": "SP-SAMS24U-02", "buy_price": 18000000, "sell_price": 21000000, "minimum_stock": 12, "category_id": categories[0].id, "supplier_id": suppliers[1].id},
            {"product_name": "ASUS ROG Zephyrus G14", "sku": "LP-ROGZ14-01", "buy_price": 25000000, "sell_price": 28999000, "minimum_stock": 5, "category_id": categories[1].id, "supplier_id": suppliers[0].id},
            {"product_name": "MacBook Air M3 13-inch", "sku": "LP-MBAIRM3-02", "buy_price": 15500000, "sell_price": 18500000, "minimum_stock": 8, "category_id": categories[1].id, "supplier_id": suppliers[1].id},
            {"product_name": "Sony WH-1000XM5 Wireless", "sku": "AU-SONYXM5-01", "buy_price": 4500000, "sell_price": 5499000, "minimum_stock": 20, "category_id": categories[2].id, "supplier_id": suppliers[2].id},
            {"product_name": "LG OLED TV 55 Inch 4K", "sku": "TV-LGOLED55-01", "buy_price": 13000000, "sell_price": 15500000, "minimum_stock": 4, "category_id": categories[3].id, "supplier_id": suppliers[0].id},
            {"product_name": "Anker PowerBank 20000mAh", "sku": "AK-POW20K-01", "buy_price": 500000, "sell_price": 750000, "minimum_stock": 30, "category_id": categories[4].id, "supplier_id": suppliers[0].id},
        ]
        products = [Product.objects.create(**p_data) for p_data in products_data]
        self.stdout.write(self.style.SUCCESS(f'Berhasil memetakan {len(products)} item ke tabel master produk.'))

        # 8. Seed Inventory Stock (Mendistribusikan Alokasi Awal ke Semua Gudang)
        for w in warehouses:
            for p in products:
                # Menghasilkan angka acak antara 10 sampai 60 unit per lokasi
                initial_stock = random.randint(10, 60)
                InventoryStock.objects.create(
                    warehouse_id=w.id,
                    product_id=p.id,
                    current_stock=initial_stock
                )
        self.stdout.write(self.style.SUCCESS('Matriks relasi stok riil awal seluruh gudang berhasil diintegrasikan.'))

        # 9. Seed Log Transaksi Multi-Variasi (In, Out, Transfer)
        self.stdout.write('Membangun riwayat sampel mutasi logistik barang...')
        
        # Skenario 1: Stock In Massal oleh Staff Jakarta
        tx_in = Transaction.objects.create(
            user=staff_pool[0], # staff_jakarta
            transaction_type='in',
            destination_warehouse_id=warehouses[0].id,
            completion_status=True,
            transaction_date=timezone.now() - timezone.timedelta(days=5)
        )
        for prod in products[:3]:
            TransactionDetail.objects.create(
                transaction=tx_in,
                product_id=prod.id,
                count=30,
                singular_price=prod.buy_price,
                stock_leftover=100
            )

        # Skenario 2: Inter-warehouse Transfer (Dari Jakarta Ke Surabaya) Disetujui Manager Surabaya
        tx_transfer = Transaction.objects.create(
            user=managers_pool[1], # manager_surabaya
            transaction_type='transfer',
            source_warehouse_id=warehouses[0].id,
            destination_warehouse_id=warehouses[1].id,
            completion_status=True,
            transaction_date=timezone.now() - timezone.timedelta(days=2)
        )
        TransactionDetail.objects.create(
            transaction=tx_transfer,
            product_id=products[0].id, # iPhone 15
            count=5,
            singular_price=products[0].buy_price,
            stock_leftover=45
        )

        # Skenario 3: Stock Out (Barang Keluar/Penjualan) oleh Staff Medan
        tx_out = Transaction.objects.create(
            user=staff_pool[3], # staff_medan
            transaction_type='out',
            source_warehouse_id=warehouses[3].id,
            completion_status=True,
            transaction_date=timezone.now() - timezone.timedelta(hours=12)
        )
        TransactionDetail.objects.create(
            transaction=tx_out,
            product_id=products[4].id, # Sony Headphones
            count=12,
            singular_price=products[4].sell_price,
            stock_leftover=18
        )

        self.stdout.write(self.style.SUCCESS('Berhasil merekam rekam jejak aktivitas mutasi inventaris awal.'))

        # 10. Terbitkan Jejak Audit Keamanan Sistem
        AuditLog.objects.create(
            user=admin_user,
            action="FULL_COMPREHENSIVE_DATABASE_SEEDING_COMPLETED",
            ip_address="127.0.0.1"
        )

        self.stdout.write(self.style.SUCCESS('=== SYSTEM SMARTSTOCK PRO SEEDING SELESAI ==='))