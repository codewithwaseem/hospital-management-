from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('dashboard/', views.inventory_dashboard, name='inventory_dashboard'),
    
    # Medicines
    path('medicines/', views.medicine_list, name='medicine_list'),
    path('medicines/add/', views.medicine_add, name='medicine_add'),
    path('medicines/<int:medicine_id>/', views.medicine_detail, name='medicine_detail'),
    path('medicines/<int:medicine_id>/edit/', views.medicine_edit, name='medicine_edit'),
    
    # Stock Transactions
    path('transactions/', views.stock_transaction, name='stock_transaction'),
    
    # Equipment
    path('equipment/', views.equipment_list, name='equipment_list'),
    path('equipment/<int:equipment_id>/', views.equipment_detail, name='equipment_detail'),
    
    # Suppliers
    path('suppliers/', views.supplier_list, name='supplier_list'),
    path('suppliers/add/', views.supplier_add, name='supplier_add'),
    
    # Reports
    path('reports/', views.reports, name='inventory_reports'),
    
    # API endpoints
    path('api/medicine-search/', views.api_medicine_search, name='api_medicine_search'),
    path('api/stock-levels/', views.api_stock_levels, name='api_stock_levels'),
]