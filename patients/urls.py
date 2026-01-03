from django.urls import path
from . import views

urlpatterns = [
    # Patient views
    path('dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path('medical-history/', views.patient_medical_history, name='patient_medical_history'),
    path('prescriptions/', views.patient_prescriptions, name='patient_prescriptions'),
    path('reports/', views.patient_reports, name='patient_reports'),
    path('billing/', views.patient_billing, name='patient_billing'),
    
    # Admin/Doctor views
    path('list/', views.patient_list, name='patient_list'),
    path('<int:patient_id>/', views.patient_detail_admin, name='patient_detail_admin'),
]