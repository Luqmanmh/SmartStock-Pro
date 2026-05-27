from rest_framework import serializers
from rest_framework.response import Response
from django.utils import timezone
from .models import *
import json
import pandas as pd


# product
class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    supplier_name = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "sku",
            "product_name",
            "supplier",
            "supplier_name",
            "category",
            "category_name",
            "buy_price",
            "sell_price",
            "minimum_stock",
            "image_path"
        ]
        
    def get_category_name(self, model):
        cat = Category.objects.get(id = model.category.id)
        return cat.category_name
    
    def get_supplier_name(slef, model):
        sup = Supplier.objects.get(id = model.supplier.id)
        return sup.supplier_name


# category
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"


# InventoryStock
class WarehouseItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)

    class Meta:
        model = InventoryStock
        fields = ["id", "current_stock", "product"]

    def get_product(self, model):
        product = Product.objects.get(id=model.product.id)
        return product
    
    
# warehouse
class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = '__all__'
        
# TransactionDetail
class TransactionDetailInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    count = serializers.IntegerField(min_value=1)
    singular_price = serializers.DecimalField(max_digits=12, decimal_places=2)
    
class TransactionDetailSerializer(serializers.Serializer):
    product = ProductSerializer(read_only=True)
    
    class Meta:
        model = TransactionDetail
        fields = ['id', 'transaction_id','count', 'singular_price', 'stock_leftover', 'product_id', 'product']
        
    def get_product(self, model):
        product = Product.objects.get(id=model.product.id)
        return product

# transaction
class CreateTransactionSerializer(serializers.ModelSerializer):
    # Menangkap array dari produk yang ditransaksikan
    items = TransactionDetailInputSerializer(many=True, write_only=True)

    class Meta:
        model = Transaction
        fields = ['transaction_type', 'source_warehouse', 'destination_warehouse', 'items']

    def validate(self, data):
        tx_type = data.get('transaction_type')
        source = data.get('source_warehouse')
        destination = data.get('destination_warehouse')

        # Validasi aturan logistik tipe transaksi
        if tx_type == 'transfer':
            if not source or not destination:
                raise serializers.ValidationError("Transaksi 'Transfer' wajib menentukan gudang asal dan tujuan.")
            if source == destination:
                raise serializers.ValidationError("Gudang asal dan tujuan tidak boleh sama pada transaksi transfer.")

        return data
    
class TransactionSerializer(serializers.ModelSerializer):
    detail_list = serializers.SerializerMethodField()

    class Meta:
        model = Transaction
        fields = [
            'id',
            'transaction_type',
            'transaction_date',
            'destination_warehouse',
            'source_warehouse',
            'completion_status',
            'detail_list'
        ]

    def get_detail_list(self, obj):
        details = TransactionDetail.objects.filter(
            transaction_id=obj.id
        )

        return TransactionDetailSerializer(
            details,
            many=True
        ).data
