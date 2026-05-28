from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
  path("usermng/login", views.LoginView.as_view(), name="login"),
  path("usermng/refresh", TokenRefreshView.as_view(), name="refresh"),
  
  path("warehouse/itemlist", views.WarehouseItemListView.as_view(), name="warehouse item list"),
  path("warehouse/list", views.WarehouseListView.as_view(), name="warehouse list"),
  
  path("category/list", views.CategoryListView.as_view(), name="category list"),
  
  path("product/list", views.ProductListView.as_view(), name="product list"),
  
  path("transaction/create", views.CreateInventoryTransactionView.as_view(), name="create transaction"),
  path("transaction/list", views.TransactionListView.as_view(), name="transaction list"),
]
