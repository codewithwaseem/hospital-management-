from django.urls import path
from . import views

urlpatterns = [
    # Doctor views
    path('dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('schedule/', views.doctor_schedule_management, name='doctor_schedule_management'),
    path('patients/', views.doctor_patient_list, name='doctor_patient_list'),
    path('prescriptions/', views.doctor_prescriptions, name='doctor_prescriptions'),
    path('reports/', views.doctor_reports, name='doctor_reports'),
    
    # Admin views
    path('list/', views.doctor_list, name='doctor_list'),
    path('<int:doctor_id>/', views.doctor_detail_admin, name='doctor_detail_admin'),
    path('availability/', views.doctor_availability, name='doctor_availability'),
]