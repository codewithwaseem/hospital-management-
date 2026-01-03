from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('dashboard/', views.billing_dashboard, name='billing_dashboard'),
    
    # Invoices
    path('invoices/', views.invoice_list, name='invoice_list'),
    path('invoices/create/', views.invoice_create, name='invoice_create'),
    path('invoices/<int:invoice_id>/', views.invoice_detail, name='invoice_detail'),
    path('invoices/<int:invoice_id>/edit/', views.invoice_edit, name='invoice_edit'),
    path('invoices/<int:invoice_id>/pdf/', views.invoice_pdf, name='invoice_pdf'),
    
    # Invoice Items
    path('invoices/<int:invoice_id>/add-item/', views.invoice_add_item, name='invoice_add_item'),
    
    # Payments
    path('invoices/<int:invoice_id>/record-payment/', views.invoice_record_payment, name='invoice_record_payment'),
    
    # Service Charges
    path('services/', views.service_charges, name='service_charges'),
    path('services/add/', views.service_charge_add, name='service_charge_add'),
    
    # Reports
    path('reports/', views.reports, name='billing_reports'),
    
    # API endpoints
    path('api/invoice-stats/', views.api_invoice_stats, name='api_invoice_stats'),
    path('api/service-search/', views.api_service_search, name='api_service_search'),
]