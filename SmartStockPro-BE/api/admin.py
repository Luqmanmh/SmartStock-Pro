from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import *

admin.site.register(AuditLog)
admin.site.register(Warehouse)
admin.site.register(Category)
admin.site.register(Supplier)
admin.site.register(Product)
admin.site.register(InventoryStock)
admin.site.register(Transaction)
admin.site.register(TransactionDetail)
admin.site.register(SystemErrorLog)
admin.site.register(User, UserAdmin)