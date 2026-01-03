from django.urls import path
from . import views

urlpatterns = [
    # Dashboard
    path('dashboard/', views.staff_dashboard, name='staff_dashboard'),
    
    # Staff Management (Admin only)
    path('list/', views.staff_list, name='staff_list'),
    path('add/', views.staff_add, name='staff_add'),
    path('<int:staff_id>/', views.staff_detail, name='staff_detail'),
    path('<int:staff_id>/edit/', views.staff_edit, name='staff_edit'),
    
    # Department Views
    path('reception/', views.reception_desk, name='reception_desk'),
    path('nursing/', views.nursing_station, name='nursing_station'),
    path('lab/', views.laboratory, name='laboratory'),
    path('pharmacy/', views.pharmacy, name='pharmacy'),
    
    # Reports
    path('reports/', views.staff_reports, name='staff_reports'),
    
    # Attendance
    path('attendance/', views.staff_attendance, name='staff_attendance'),
    
    # API endpoints
    path('api/staff-stats/', views.api_staff_stats, name='api_staff_stats'),
]