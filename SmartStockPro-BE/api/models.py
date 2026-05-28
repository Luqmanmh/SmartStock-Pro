from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


class User(AbstractUser):
    class RoleChoices(models.TextChoices):
        ADMIN = "Admin", "Admin"
        MANAGER = "Manager", "Manager"
        STAFF = "Staff", "Staff"
        VIEWER = "Viewer", "Viewer"

    role = models.CharField(
        max_length=20, choices=RoleChoices.choices, default=RoleChoices.STAFF
    )
    created_at = models.DateTimeField(auto_now_add=True)
    warehouse_id = models.ForeignKey('Warehouse', on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.username


class AuditLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="audit_logs"
    )
    action = models.CharField(max_length=255)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.action}"


class Warehouse(models.Model):
    warehouse_name = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    latitude = models.DecimalField(
        max_digits=10, decimal_places=8, null=True, blank=True
    )
    longitude = models.DecimalField(
        max_digits=11, decimal_places=8, null=True, blank=True
    )

    def __str__(self):
        return self.warehouse_name


class Category(models.Model):
    category_name = models.CharField(max_length=255)

    def __str__(self):
        return self.category_name


class Supplier(models.Model):
    supplier_name = models.CharField(max_length=255)
    contact_number = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return self.supplier_name


class Product(models.Model):
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="products"
    )
    supplier = models.ForeignKey(
        Supplier, on_delete=models.CASCADE, related_name="products"
    )
    sku = models.CharField(max_length=100, unique=True)
    product_name = models.CharField(max_length=255)
    buy_price = models.DecimalField(max_digits=12, decimal_places=2)
    sell_price = models.DecimalField(max_digits=12, decimal_places=2)
    minimum_stock = models.IntegerField(default=0)
    image_path = models.ImageField(upload_to="products/", null=True, blank=True)

    def __str__(self):
        return self.product_name


class InventoryStock(models.Model):
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    current_stock = models.IntegerField(default=0)

    class Meta:
        unique_together = ("warehouse", "product")
        verbose_name = "Inventory Stock"
        verbose_name_plural = "Inventory Stocks"

    def __str__(self):
        return f"{self.warehouse} - {self.product}"


class Transaction(models.Model):
    class TransactionType(models.TextChoices):
        IN = "in", "In"
        OUT = "out", "Out"
        TRANSFER = "transfer", "Transfer"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="transactions"
    )
    transaction_number = models.CharField(max_length=100, unique=True, null=True, blank=True)
    transaction_type = models.CharField(max_length=20, choices=TransactionType.choices)
    source_warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="source_transactions",
    )
    destination_warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="destination_transactions",
    )
    transaction_date = models.DateTimeField(auto_now_add=True)
    completion_status = models.BooleanField(default=False)

    def __str__(self):
        return f"Transaction #{self.id}"


class TransactionDetail(models.Model):
    transaction = models.ForeignKey(
        Transaction, on_delete=models.CASCADE, related_name="details"
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    count = models.IntegerField()
    singular_price = models.DecimalField(max_digits=12, decimal_places=2)
    stock_leftover = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.transaction.id} - {self.product.product_name}"


class SystemErrorLog(models.Model):
    class SeverityChoices(models.TextChoices):
        INFO = "Info", "Info"
        WARNING = "Warning", "Warning"
        CRITICAL = "Critical", "Critical"

    severity = models.CharField(max_length=20, choices=SeverityChoices.choices)
    message = models.TextField()
    stack_trace = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.severity} - {self.created_at}"


class Notification(models.Model):
  class NotificationType(models.TextChoices):
    INFO = "info", "Info"
    WARNING = "warning", "Warning"
    SUCCESS = "success", "Success"
    ERROR = "error", "Error"

  user = models.ForeignKey(
    settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
  )
  title = models.CharField(max_length=255)
  message = models.TextField()
  notification_type = models.CharField(
    max_length=20, choices=NotificationType.choices, default=NotificationType.INFO
  )
  is_read = models.BooleanField(default=False)
  created_at = models.DateTimeField(auto_now_add=True)

  class Meta:
      ordering = ["-created_at"]

  def __str__(self):
      return self.title
