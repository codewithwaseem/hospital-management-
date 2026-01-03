from django.urls import path
from . import views

urlpatterns = [
    # Appointment booking and management
    path('book/', views.book_appointment, name='book_appointment'),
    path('', views.appointments_list, name='appointments_list'),
    path('<int:appointment_id>/', views.appointment_detail, name='appointment_detail'),
    path('schedule/', views.doctor_schedule, name='doctor_schedule'),
    path('calendar/', views.appointment_calendar, name='appointment_calendar'),
    path('stats/', views.appointment_stats, name='appointment_stats'),
    
    # API endpoints
    path('api/appointments/', views.api_appointments, name='api_appointments'),
    path('api/<int:appointment_id>/update-status/', views.api_update_status, name='api_update_status'),
]