from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from api.models import (
    Warehouse,
    Category,
    Supplier,
    Product,
    InventoryStock,
    Transaction,
    TransactionDetail,
    Notification,
    SystemErrorLog,
    AuditLog,
)
from decimal import Decimal
import random

User = get_user_model()


class Command(BaseCommand):
    help = "Seed SmartStockPro database with dummy data"

    def handle(self, *args, **kwargs):

        self.stdout.write(self.style.WARNING("Clearing old data..."))

        TransactionDetail.objects.all().delete()
        Transaction.objects.all().delete()
        InventoryStock.objects.all().delete()
        Notification.objects.all().delete()
        AuditLog.objects.all().delete()
        SystemErrorLog.objects.all().delete()
        Product.objects.all().delete()
        Supplier.objects.all().delete()
        Category.objects.all().delete()
        User.objects.all().delete()
        Warehouse.objects.all().delete()

        self.stdout.write(self.style.SUCCESS("Old data cleared."))

        # =========================================================
        # WAREHOUSES
        # =========================================================
        warehouses_data = [
            {
                "warehouse_name": "Gudang Utama Jakarta",
                "city": "Jakarta",
                "latitude": -6.20000000,
                "longitude": 106.81666600,
            },
            {
                "warehouse_name": "Gudang Regional Surabaya",
                "city": "Surabaya",
                "latitude": -7.25750000,
                "longitude": 112.75210000,
            },
            {
                "warehouse_name": "Gudang Hub Bandung",
                "city": "Bandung",
                "latitude": -6.91750000,
                "longitude": 107.61910000,
            },
            {
                "warehouse_name": "Gudang Transit Medan",
                "city": "Medan",
                "latitude": 3.59520000,
                "longitude": 98.67220000,
            },
            {
                "warehouse_name": "Gudang Logistik Makassar",
                "city": "Makassar",
                "latitude": -5.14770000,
                "longitude": 119.43270000,
            },
        ]

        warehouses = []
        for data in warehouses_data:
            warehouses.append(Warehouse.objects.create(**data))

        self.stdout.write(self.style.SUCCESS("Warehouses seeded."))

        # =========================================================
        # CATEGORIES
        # =========================================================
        categories_data = [
            "Elektronik",
            "Makanan",
            "Minuman",
            "Furniture",
            "Kesehatan",
        ]

        categories = []
        for name in categories_data:
            categories.append(Category.objects.create(category_name=name))

        self.stdout.write(self.style.SUCCESS("Categories seeded."))

        # =========================================================
        # SUPPLIERS
        # =========================================================
        suppliers_data = [
            ("PT Sumber Makmur", "081234567890"),
            ("CV Nusantara Jaya", "081298765432"),
            ("PT Teknologi Hebat", "082112223333"),
            ("PT Sejahtera Abadi", "085712345678"),
        ]

        suppliers = []
        for name, phone in suppliers_data:
            suppliers.append(
                Supplier.objects.create(
                    supplier_name=name,
                    contact_number=phone,
                )
            )

        self.stdout.write(self.style.SUCCESS("Suppliers seeded."))

        # =========================================================
        # PRODUCTS
        # =========================================================
        products_data = [
            ("SKU-001", "Laptop ASUS ROG"),
            ("SKU-002", "Mouse Logitech"),
            ("SKU-003", "Keyboard Mechanical"),
            ("SKU-004", "Air Mineral"),
            ("SKU-005", "Kursi Kantor"),
            ("SKU-006", "Vitamin C"),
            ("SKU-007", "Monitor Samsung"),
            ("SKU-008", "Snack Kentang"),
        ]

        products = []

        for sku, name in products_data:
            product = Product.objects.create(
                category=random.choice(categories),
                supplier=random.choice(suppliers),
                sku=sku,
                product_name=name,
                buy_price=Decimal(random.randint(50000, 5000000)),
                sell_price=Decimal(random.randint(60000, 6000000)),
                minimum_stock=random.randint(5, 30),
            )
            products.append(product)

        self.stdout.write(self.style.SUCCESS("Products seeded."))

        # =========================================================
        # USERS
        # =========================================================
        admin = User.objects.create_superuser(
            username="admin",
            email="admin@smartstockpro.com",
            password="password123",
            role=User.RoleChoices.ADMIN,
        )

        manager = User.objects.create_user(
            username="manager",
            email="manager@smartstockpro.com",
            password="password123",
            role=User.RoleChoices.MANAGER,
            warehouse_id=warehouses[0],
        )

        staff1 = User.objects.create_user(
            username="staffjakarta",
            email="staffjakarta@smartstockpro.com",
            password="password123",
            role=User.RoleChoices.STAFF,
            warehouse_id=warehouses[0],
        )

        staff2 = User.objects.create_user(
            username="staffbandung",
            email="staffbandung@smartstockpro.com",
            password="password123",
            role=User.RoleChoices.STAFF,
            warehouse_id=warehouses[2],
        )

        viewer = User.objects.create_user(
            username="viewer",
            email="viewer@smartstockpro.com",
            password="password123",
            role=User.RoleChoices.VIEWER,
        )

        users = [admin, manager, staff1, staff2, viewer]

        self.stdout.write(self.style.SUCCESS("Users seeded."))

        # =========================================================
        # INVENTORY STOCK
        # =========================================================
        for warehouse in warehouses:
            for product in products:
                InventoryStock.objects.create(
                    warehouse=warehouse,
                    product=product,
                    current_stock=random.randint(10, 200),
                )

        self.stdout.write(self.style.SUCCESS("Inventory stocks seeded."))

        # =========================================================
        # TRANSACTIONS
        # =========================================================
        transactions = []

        for i in range(10):

            transaction_type = random.choice(
                [
                    Transaction.TransactionType.IN,
                    Transaction.TransactionType.OUT,
                    Transaction.TransactionType.TRANSFER,
                ]
            )

            source = random.choice(warehouses)
            destination = random.choice(warehouses)

            transaction = Transaction.objects.create(
                user=random.choice(users),
                transaction_type=transaction_type,
                source_warehouse=source,
                destination_warehouse=destination,
                completion_status=random.choice([True, False]),
            )

            transactions.append(transaction)

            selected_products = random.sample(products, random.randint(1, 3))

            for product in selected_products:
                qty = random.randint(1, 20)

                TransactionDetail.objects.create(
                    transaction=transaction,
                    product=product,
                    count=qty,
                    singular_price=product.sell_price,
                    stock_leftover=random.randint(0, 100),
                )

        self.stdout.write(self.style.SUCCESS("Transactions seeded."))

        # =========================================================
        # NOTIFICATIONS
        # =========================================================
        for user in users:
            Notification.objects.create(
                user=user,
                title="Welcome to SmartStock Pro",
                message=f"Hello {user.username}, your account has been created successfully.",
                notification_type=Notification.NotificationType.SUCCESS,
            )

            Notification.objects.create(
                user=user,
                title="Low Stock Warning",
                message="Some products are reaching minimum stock.",
                notification_type=Notification.NotificationType.WARNING,
            )

        self.stdout.write(self.style.SUCCESS("Notifications seeded."))

        # =========================================================
        # AUDIT LOGS
        # =========================================================
        actions = [
            "Logged in",
            "Created Product",
            "Updated Inventory",
            "Transferred Stock",
            "Generated Report",
        ]

        for _ in range(20):
            AuditLog.objects.create(
                user=random.choice(users),
                action=random.choice(actions),
                ip_address="127.0.0.1",
            )

        self.stdout.write(self.style.SUCCESS("Audit logs seeded."))

        # =========================================================
        # SYSTEM ERROR LOGS
        # =========================================================
        SystemErrorLog.objects.create(
            severity=SystemErrorLog.SeverityChoices.INFO,
            message="System initialized successfully.",
        )

        SystemErrorLog.objects.create(
            severity=SystemErrorLog.SeverityChoices.WARNING,
            message="Redis connection unstable.",
        )

        SystemErrorLog.objects.create(
            severity=SystemErrorLog.SeverityChoices.CRITICAL,
            message="Database timeout detected.",
            stack_trace="Traceback example...",
        )

        self.stdout.write(self.style.SUCCESS("System error logs seeded."))

        self.stdout.write(
            self.style.SUCCESS("SmartStockPro database seeded successfully!")
        )