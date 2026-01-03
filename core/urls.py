from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Profile
    path('profile/', views.profile_view, name='profile'),
    
    # Admin Dashboard
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/approval/', views.user_approval, name='user_approval'),
    path('admin/approval/action/', views.admin_approval_action, name='admin_approval_action'),
    path('admin/manage-doctors/', views.manage_doctors, name='manage_doctors'),
    path('admin/manage-patients/', views.manage_patients, name='manage_patients'),
    path('admin/manage-staff/', views.manage_staff, name='manage_staff'),
    
    # API endpoints
    path('api/dashboard-stats/', views.dashboard_stats, name='dashboard_stats'),
]