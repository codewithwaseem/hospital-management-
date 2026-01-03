from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Count, Sum, Q
from .models import User, DoctorProfile, PatientProfile
from .forms import CustomUserCreationForm, CustomAuthenticationForm, DoctorProfileForm, PatientProfileForm
from datetime import date, timedelta
import uuid
from django.conf import settings
from django.http import HttpResponseForbidden

# Check functions for user types
def is_superadmin(user):
    return user.is_authenticated and user.is_superadmin

def is_doctor(user):
    return user.is_authenticated and user.is_doctor

def is_patient(user):
    return user.is_authenticated and user.is_patient

# Home Page
def home(request):
    """Home page for non-authenticated users"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    context = {
        'hide_navbar': True,
        'hide_footer': True
    }
    return render(request, 'core/home.html', context)

# Registration View
def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            # Send approval notification (in production, use email)
            messages.info(request, 
                'Your account has been created successfully! '
                'It is pending approval from the superadmin. '
                'You will be notified once approved.'
            )
            
            # Auto login after registration (optional)
            # login(request, user)
            # return redirect('complete_profile')
            
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'core/register.html', {'form': form})

# Login View
def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(email=email, password=password)
            
            if user is not None:
                if user.is_approved:
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.get_full_name()}!')
                    
                    # Redirect based on user type
                    next_url = request.GET.get('next', 'dashboard')
                    return redirect(next_url)
                else:
                    messages.warning(request, 
                        'Your account is pending approval. '
                        'Please contact the administrator.'
                    )
            else:
                messages.error(request, 'Invalid email or password.')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'core/login.html', {'form': form})

# Logout View
@login_required
def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

# Main Dashboard
@login_required
def dashboard(request):
    """Main dashboard view - shows different dashboards based on user type"""
    
    if request.user.is_superadmin:
        return superadmin_dashboard(request)
    elif request.user.is_doctor:
        return doctor_dashboard(request)
    elif request.user.is_patient:
        return patient_dashboard(request)
    else:
        return render(request, 'core/dashboard.html')

# Superadmin Dashboard
@login_required
@user_passes_test(is_superadmin)
def superadmin_dashboard(request):
    """Superadmin dashboard with admin functionalities"""
    
    # Get statistics
    total_patients = User.objects.filter(user_type='patient').count()
    total_doctors = User.objects.filter(user_type='doctor').count()
    total_staff = User.objects.filter(user_type='patient').count()  # Update with actual staff count
    
    # Pending approvals
    pending_approvals = User.objects.filter(is_approved=False).count()
    
    # Recent activities
    recent_users = User.objects.order_by('-date_joined')[:5]
    
    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_staff': total_staff,
        'pending_approvals': pending_approvals,
        'recent_users': recent_users,
        'dashboard_title': 'Super Admin Dashboard',
    }
    return render(request, 'core/dashboards/superadmin_dashboard.html', context)

# Doctor Dashboard
@login_required
@user_passes_test(is_doctor)
def doctor_dashboard(request):
    """Doctor dashboard with doctor-specific functionalities"""
    # Auto-create DoctorProfile if it doesn't exist with safe defaults
    doctor_profile, created = DoctorProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'specialization': 'General',
            'qualification': 'MBBS',
            'license_number': f"TEMP-{request.user.id}-{uuid.uuid4().hex[:8]}",
            'experience_years': 0,
            'department': 'General',
            'available_time': '9 AM - 5 PM',
        }
    )
    if created:
        messages.info(request, 'Please complete your doctor profile information.')
    
    # Get doctor's appointments statistics
    today = date.today()
    
    # Today's appointments count
    today_appointments = 0  # Update with actual appointments count
    
    # Pending appointments
    pending_appointments = 0  # Update with actual appointments count
    
    context = {
        'doctor_profile': doctor_profile,
        'today_appointments': today_appointments,
        'pending_appointments': pending_appointments,
        'dashboard_title': 'Doctor Dashboard',
    }
    return render(request, 'core/dashboards/doctor_dashboard.html', context)

# Patient Dashboard
@login_required
@user_passes_test(is_patient)
def patient_dashboard(request):
    """Patient dashboard with patient-specific functionalities"""
    
    # Auto-create PatientProfile if it doesn't exist with safe defaults
    patient_profile, created = PatientProfile.objects.get_or_create(
        user=request.user,
        defaults={
            'date_of_birth': date(2000, 1, 1),
            'gender': 'other',
            'blood_group': 'O+',
            'emergency_contact_name': 'To be updated',
            'emergency_contact_phone': '0000000000',
            'emergency_contact_relation': 'To be updated',
        }
    )
    if created:
        messages.info(request, 'Please complete your patient profile information.')
    
    # Get patient's appointments
    upcoming_appointments = []  # Update with actual appointments
    
    # Get medical history
    medical_history = []  # Update with actual medical history
    
    context = {
        'patient_profile': patient_profile,
        'upcoming_appointments': upcoming_appointments,
        'medical_history': medical_history,
        'dashboard_title': 'Patient Dashboard',
    }
    return render(request, 'core/dashboards/patient_dashboard.html', context)

# Profile View
@login_required
def profile_view(request):
    """User profile view"""
    user = request.user
    
    if user.is_doctor:
        # Auto-create DoctorProfile if it doesn't exist with safe defaults
        profile, created = DoctorProfile.objects.get_or_create(
            user=user,
            defaults={
                'specialization': 'General',
                'qualification': 'MBBS',
                'license_number': f"TEMP-{user.id}-{uuid.uuid4().hex[:8]}",
                'experience_years': 0,
                'department': 'General',
                'available_time': '9 AM - 5 PM',
            }
        )
        if created:
            messages.info(request, 'Please complete your doctor profile information.')
        profile_form = DoctorProfileForm(instance=profile)
        template = 'core/profiles/doctor_profile.html'
    elif user.is_patient:
        # Auto-create PatientProfile if it doesn't exist with safe defaults
        profile, created = PatientProfile.objects.get_or_create(
            user=user,
            defaults={
                'date_of_birth': date(2000, 1, 1),
                'gender': 'other',
                'blood_group': 'O+',
                'emergency_contact_name': 'To be updated',
                'emergency_contact_phone': '0000000000',
                'emergency_contact_relation': 'To be updated',
            }
        )
        if created:
            messages.info(request, 'Please complete your patient profile information.')
        profile_form = PatientProfileForm(instance=profile)
        template = 'core/profiles/patient_profile.html'
    else:
        # Superadmin or other users
        return render(request, 'core/profiles/basic_profile.html', {'user': user})
    
    if request.method == 'POST':
        if user.is_doctor:
            form = DoctorProfileForm(request.POST, request.FILES, instance=profile)
        else:
            form = PatientProfileForm(request.POST, request.FILES, instance=profile)
        
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
    
    context = {
        'user': user,
        'profile': profile,
        'profile_form': profile_form,
    }
    
    return render(request, template, context)

# Admin Dashboard Management (Superadmin only)
@login_required
@user_passes_test(is_superadmin)
def admin_dashboard(request):
    """Admin main dashboard with all management options"""
    
    pending_users = User.objects.filter(is_approved=False)
    pending_doctors = User.objects.filter(user_type='doctor', is_approved=False)
    pending_patients = User.objects.filter(user_type='patient', is_approved=False)
    
    context = {
        'total_users': User.objects.filter(is_active=True).count(),
        'total_approved_users': User.objects.filter(is_approved=True, is_active=True).count(),
        'pending_approvals': pending_users.count(),
        'pending_doctors': pending_doctors.count(),
        'pending_patients': pending_patients.count(),
        'total_doctors': User.objects.filter(user_type='doctor', is_approved=True).count(),
        'total_patients': User.objects.filter(user_type='patient', is_approved=True).count(),
        'total_staff': User.objects.filter(user_type='staff', is_approved=True).count(),
        'recent_registrations': User.objects.order_by('-date_joined')[:10],
    }
    return render(request, 'core/admin/admin_dashboard.html', context)

# User Approval Management (Superadmin only)
@login_required
@user_passes_test(is_superadmin)
def user_approval(request):
    """Manage user approvals"""
    
    pending_users = User.objects.filter(is_approved=False).order_by('-date_joined')
    
    if request.method == 'POST':
        user_id = request.POST.get('user_id')
        action = request.POST.get('action')
        
        try:
            user = User.objects.get(id=user_id)
            
            if action == 'approve':
                user.is_approved = True
                user.save()
                messages.success(request, f'{user.get_full_name()} ({user.get_user_type_display()}) has been approved successfully!')
            elif action == 'reject':
                # In production, you might want to delete or mark as rejected
                user_name = user.get_full_name()
                user.delete()
                messages.success(request, f'{user_name} has been rejected.')
        
        except User.DoesNotExist:
            messages.error(request, 'User not found.')
        
        return redirect('user_approval')
    
    context = {
        'pending_users': pending_users,
        'pending_count': pending_users.count(),
    }
    return render(request, 'core/admin/user_approval.html', context)


# Debug-only approval action (GET) to help when CSRF/cookie issues occur locally
# This is intentionally restricted to DEBUG mode and requires superadmin login
@login_required
@user_passes_test(is_superadmin)
def admin_approval_action(request):
    """Approve or reject a user using GET (debug only). Only allowed when DEBUG=True."""
    if not settings.DEBUG:
        return HttpResponseForbidden('This endpoint is disabled in production.')

    user_id = request.GET.get('user_id')
    action = request.GET.get('action')

    if not user_id or not action:
        messages.error(request, 'Missing parameters.')
        return redirect('user_approval')

    try:
        user = User.objects.get(id=user_id)
        if action == 'approve':
            user.is_approved = True
            user.save()
            messages.success(request, f'{user.get_full_name()} has been approved (debug GET).')
        elif action == 'reject':
            name = user.get_full_name()
            user.delete()
            messages.success(request, f'{name} has been rejected (debug GET).')
        else:
            messages.error(request, 'Unknown action.')
    except User.DoesNotExist:
        messages.error(request, 'User not found.')

    return redirect('user_approval')

# Doctor Management (Superadmin only)
@login_required
@user_passes_test(is_superadmin)
def manage_doctors(request):
    """Manage doctors - view, edit, delete"""
    
    doctors = User.objects.filter(user_type='doctor').order_by('-date_joined')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        doctor_id = request.POST.get('doctor_id')
        
        try:
            doctor = User.objects.get(id=doctor_id, user_type='doctor')
            
            if action == 'deactivate':
                doctor.is_active = False
                doctor.save()
                messages.success(request, f'{doctor.get_full_name()} has been deactivated.')
            elif action == 'activate':
                doctor.is_active = True
                doctor.save()
                messages.success(request, f'{doctor.get_full_name()} has been activated.')
            elif action == 'delete':
                name = doctor.get_full_name()
                doctor.delete()
                messages.success(request, f'{name} has been deleted.')
        
        except User.DoesNotExist:
            messages.error(request, 'Doctor not found.')
        
        return redirect('manage_doctors')
    
    context = {
        'doctors': doctors,
        'total_doctors': doctors.count(),
        'active_doctors': doctors.filter(is_active=True).count(),
    }
    return render(request, 'core/admin/manage_doctors.html', context)

# Patient Management (Superadmin only)
@login_required
@user_passes_test(is_superadmin)
def manage_patients(request):
    """Manage patients - view, edit, delete"""
    
    patients = User.objects.filter(user_type='patient').order_by('-date_joined')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        patient_id = request.POST.get('patient_id')
        
        try:
            patient = User.objects.get(id=patient_id, user_type='patient')
            
            if action == 'deactivate':
                patient.is_active = False
                patient.save()
                messages.success(request, f'{patient.get_full_name()} has been deactivated.')
            elif action == 'activate':
                patient.is_active = True
                patient.save()
                messages.success(request, f'{patient.get_full_name()} has been activated.')
            elif action == 'delete':
                name = patient.get_full_name()
                patient.delete()
                messages.success(request, f'{name} has been deleted.')
        
        except User.DoesNotExist:
            messages.error(request, 'Patient not found.')
        
        return redirect('manage_patients')
    
    context = {
        'patients': patients,
        'total_patients': patients.count(),
        'active_patients': patients.filter(is_active=True).count(),
    }
    return render(request, 'core/admin/manage_patients.html', context)

# Staff Management (Superadmin only)
@login_required
@user_passes_test(is_superadmin)
def manage_staff(request):
    """Manage staff members - view, edit, delete"""
    
    staff_members = User.objects.filter(user_type='staff').order_by('-date_joined')
    
    if request.method == 'POST':
        action = request.POST.get('action')
        staff_id = request.POST.get('staff_id')
        
        try:
            staff = User.objects.get(id=staff_id, user_type='staff')
            
            if action == 'deactivate':
                staff.is_active = False
                staff.save()
                messages.success(request, f'{staff.get_full_name()} has been deactivated.')
            elif action == 'activate':
                staff.is_active = True
                staff.save()
                messages.success(request, f'{staff.get_full_name()} has been activated.')
            elif action == 'delete':
                name = staff.get_full_name()
                staff.delete()
                messages.success(request, f'{name} has been deleted.')
        
        except User.DoesNotExist:
            messages.error(request, 'Staff member not found.')
        
        return redirect('manage_staff')
    
    context = {
        'staff_members': staff_members,
        'total_staff': staff_members.count(),
        'active_staff': staff_members.filter(is_active=True).count(),
    }
    return render(request, 'core/admin/manage_staff.html', context)

# Dashboard statistics API
@login_required
def dashboard_stats(request):
    """API endpoint for dashboard statistics"""
    
    if request.user.is_superadmin:
        stats = {
            'patients': User.objects.filter(user_type='patient', is_approved=True).count(),
            'doctors': User.objects.filter(user_type='doctor', is_approved=True).count(),
            'pending': User.objects.filter(is_approved=False).count(),
            'revenue': 0,  # Update with actual revenue calculation
        }
    elif request.user.is_doctor:
        stats = {
            'appointments_today': 0,
            'pending_appointments': 0,
            'patients_treated': 0,
            'earnings': 0,
        }
    else:
        stats = {
            'upcoming_appointments': 0,
            'past_appointments': 0,
            'prescriptions': 0,
            'bills': 0,
        }
    
    return JsonResponse(stats)