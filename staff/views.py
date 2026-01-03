from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import date, timedelta
import json

from core.models import User
from staff.models import StaffProfile
from appointments.models import Appointment
from billing.models import Invoice

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def staff_dashboard(request):
    """Staff dashboard (receptionists, nurses, etc.)"""
    user = request.user
    
    if user.is_superadmin:
        # Admin can see everything
        today_appointments = Appointment.objects.filter(
            appointment_date=date.today()
        ).order_by('appointment_time')
        
        pending_appointments = Appointment.objects.filter(
            status='pending'
        ).count()
        
        today_payments = Invoice.objects.filter(
            payment_date__date=date.today()
        ).aggregate(total=Sum('amount_paid'))['total'] or 0
        
    elif hasattr(user, 'staff_profile'):
        # Staff-specific view based on role
        staff_profile = user.staff_profile
        
        if staff_profile.role == 'receptionist':
            # Receptionists see today's appointments and pending approvals
            today_appointments = Appointment.objects.filter(
                appointment_date=date.today()
            ).order_by('appointment_time')
            
            pending_appointments = Appointment.objects.filter(
                status='pending'
            ).count()
            
            today_payments = Invoice.objects.filter(
                payment_date__date=date.today()
            ).aggregate(total=Sum('amount_paid'))['total'] or 0
            
        elif staff_profile.role == 'nurse':
            # Nurses see today's patient schedule and vital stats
            today_appointments = Appointment.objects.filter(
                appointment_date=date.today(),
                status='approved'
            ).order_by('appointment_time')
            
            pending_appointments = 0  # Nurses don't handle approvals
            today_payments = 0
            
        else:
            # Other staff see basic info
            today_appointments = Appointment.objects.none()
            pending_appointments = 0
            today_payments = 0
    
    else:
        today_appointments = Appointment.objects.none()
        pending_appointments = 0
        today_payments = 0
    
    # Quick stats
    total_patients_today = Appointment.objects.filter(
        appointment_date=date.today()
    ).values('patient').distinct().count()
    
    upcoming_appointments = Appointment.objects.filter(
        appointment_date__gt=date.today(),
        status='approved'
    ).order_by('appointment_date')[:5]
    
    # Staff notifications
    if hasattr(user, 'staff_profile'):
        notifications = [
            {'type': 'info', 'message': f'Welcome, {user.get_full_name()}! Your shift: {user.staff_profile.shift_timing}'},
        ]
    else:
        notifications = []
    
    context = {
        'today_appointments': today_appointments,
        'pending_appointments': pending_appointments,
        'today_payments': today_payments,
        'total_patients_today': total_patients_today,
        'upcoming_appointments': upcoming_appointments,
        'notifications': notifications,
        'title': 'Staff Dashboard'
    }
    return render(request, 'staff/dashboard.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def staff_list(request):
    """List all staff members (admin only)"""
    staff_members = User.objects.filter(user_type='patient').filter(staff_profile__isnull=False).select_related('staff_profile')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        staff_members = staff_members.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(staff_profile__employee_id__icontains=search_query) |
            Q(staff_profile__role__icontains=search_query)
        )
    
    # Filter by role
    role_filter = request.GET.get('role')
    if role_filter:
        staff_members = staff_members.filter(staff_profile__role=role_filter)
    
    # Filter by department
    dept_filter = request.GET.get('department')
    if dept_filter:
        staff_members = staff_members.filter(staff_profile__department__icontains=dept_filter)
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter == 'active':
        staff_members = staff_members.filter(staff_profile__is_active=True)
    elif status_filter == 'inactive':
        staff_members = staff_members.filter(staff_profile__is_active=False)
    
    context = {
        'staff_members': staff_members,
        'search_query': search_query,
        'role_filter': role_filter,
        'dept_filter': dept_filter,
        'status_filter': status_filter,
        'title': 'Staff Management'
    }
    return render(request, 'staff/staff_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def staff_detail(request, staff_id):
    """View staff details (admin only)"""
    staff_user = get_object_or_404(User, id=staff_id)
    staff_profile = get_object_or_404(StaffProfile, user=staff_user)
    
    # Get staff statistics based on role
    if staff_profile.role == 'receptionist':
        # Receptionist statistics
        appointments_handled = Appointment.objects.filter(
            approved_by=staff_user
        ).count()
        
        invoices_processed = Invoice.objects.filter(
            created_by=staff_user
        ).count()
        
        recent_activity = []
        
    elif staff_profile.role == 'nurse':
        # Nurse statistics
        appointments_assisted = Appointment.objects.filter(
            notes__icontains=staff_user.get_full_name()
        ).count()
        
        recent_activity = []
        
    else:
        appointments_handled = 0
        invoices_processed = 0
        recent_activity = []
    
    context = {
        'staff_user': staff_user,
        'staff_profile': staff_profile,
        'appointments_handled': appointments_handled,
        'invoices_processed': invoices_processed,
        'recent_activity': recent_activity,
        'title': f'Staff: {staff_user.get_full_name()}'
    }
    return render(request, 'staff/staff_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def staff_add(request):
    """Add new staff member (admin only)"""
    if request.method == 'POST':
        # Create user first
        from core.forms import CustomUserCreationForm
        user_form = CustomUserCreationForm(request.POST)
        
        if user_form.is_valid():
            user = user_form.save(commit=False)
            user.user_type = 'patient'  # Staff are registered as patients
            user.is_approved = True  # Auto-approve staff
            user.save()
            
            # Create staff profile
            staff_profile = StaffProfile(
                user=user,
                role=request.POST.get('role'),
                department=request.POST.get('department'),
                employee_id=request.POST.get('employee_id'),
                joining_date=request.POST.get('joining_date'),
                shift_timing=request.POST.get('shift_timing'),
                qualifications=request.POST.get('qualifications'),
                experience_years=request.POST.get('experience_years', 0),
            )
            
            # Handle salary if provided
            salary = request.POST.get('salary')
            if salary:
                staff_profile.salary = salary
            
            staff_profile.save()
            
            messages.success(request, f'Staff member {user.get_full_name()} added successfully!')
            return redirect('staff_list')
    else:
        from core.forms import CustomUserCreationForm
        user_form = CustomUserCreationForm()
    
    context = {
        'user_form': user_form,
        'title': 'Add New Staff Member'
    }
    return render(request, 'staff/staff_add.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def staff_edit(request, staff_id):
    """Edit staff member (admin only)"""
    staff_user = get_object_or_404(User, id=staff_id)
    staff_profile = get_object_or_404(StaffProfile, user=staff_user)
    
    if request.method == 'POST':
        # Update user
        staff_user.first_name = request.POST.get('first_name')
        staff_user.last_name = request.POST.get('last_name')
        staff_user.email = request.POST.get('email')
        staff_user.phone = request.POST.get('phone')
        staff_user.save()
        
        # Update staff profile
        staff_profile.role = request.POST.get('role')
        staff_profile.department = request.POST.get('department')
        staff_profile.employee_id = request.POST.get('employee_id')
        staff_profile.joining_date = request.POST.get('joining_date')
        staff_profile.shift_timing = request.POST.get('shift_timing')
        staff_profile.qualifications = request.POST.get('qualifications')
        staff_profile.experience_years = request.POST.get('experience_years', 0)
        staff_profile.is_active = request.POST.get('is_active') == 'on'
        
        # Handle salary
        salary = request.POST.get('salary')
        if salary:
            staff_profile.salary = salary
        
        staff_profile.save()
        
        messages.success(request, f'Staff member {staff_user.get_full_name()} updated successfully!')
        return redirect('staff_detail', staff_id=staff_id)
    
    context = {
        'staff_user': staff_user,
        'staff_profile': staff_profile,
        'title': f'Edit Staff: {staff_user.get_full_name()}'
    }
    return render(request, 'staff/staff_edit.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def reception_desk(request):
    """Reception desk view for managing daily operations"""
    today = date.today()
    
    # Today's appointments
    today_appointments = Appointment.objects.filter(
        appointment_date=today
    ).select_related('patient', 'doctor').order_by('appointment_time')
    
    # New registrations today
    new_registrations = User.objects.filter(
        date_joined__date=today,
        user_type='patient'
    ).count()
    
    # Today's payments
    today_payments = Invoice.objects.filter(
        payment_date__date=today,
        status='paid'
    ).aggregate(total=Sum('amount_paid'))['total'] or 0
    
    # Walk-in patients (appointments created today)
    walk_in_patients = Appointment.objects.filter(
        created_at__date=today,
        appointment_date=today
    ).count()
    
    # Pending approvals
    pending_approvals = Appointment.objects.filter(
        status='pending'
    ).count()
    
    context = {
        'today_appointments': today_appointments,
        'new_registrations': new_registrations,
        'today_payments': today_payments,
        'walk_in_patients': walk_in_patients,
        'pending_approvals': pending_approvals,
        'today': today,
        'title': 'Reception Desk'
    }
    return render(request, 'staff/reception_desk.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or (hasattr(u, 'staff_profile') and u.staff_profile.role == 'nurse'))
def nursing_station(request):
    """Nursing station view for patient care management"""
    today = date.today()
    
    # Today's appointments
    today_appointments = Appointment.objects.filter(
        appointment_date=today,
        status='approved'
    ).select_related('patient', 'doctor').order_by('appointment_time')
    
    # Patients waiting
    waiting_patients = Appointment.objects.filter(
        appointment_date=today,
        status='approved'
    ).exclude(
        Q(notes__icontains='completed') | Q(notes__icontains='discharged')
    ).count()
    
    # Vital signs to record
    appointments_without_vitals = Appointment.objects.filter(
        appointment_date=today,
        status='approved'
    ).exclude(
        notes__icontains='vitals'
    )[:5]
    
    # Medication administration
    from inventory.models import MedicineTransaction
    today_medications = MedicineTransaction.objects.filter(
        created_at__date=today,
        transaction_type='stock_out'
    ).select_related('medicine', 'patient')[:10]
    
    context = {
        'today_appointments': today_appointments,
        'waiting_patients': waiting_patients,
        'appointments_without_vitals': appointments_without_vitals,
        'today_medications': today_medications,
        'title': 'Nursing Station'
    }
    return render(request, 'staff/nursing_station.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or (hasattr(u, 'staff_profile') and u.staff_profile.role == 'lab_technician'))
def laboratory(request):
    """Laboratory view for test management"""
    today = date.today()
    
    # Lab tests requested today
    from appointments.models import Appointment
    lab_tests = Appointment.objects.filter(
        appointment_date=today,
        notes__icontains='lab test'
    ).select_related('patient', 'doctor')[:10]
    
    # Test results pending
    pending_tests = lab_tests.filter(
        notes__icontains='pending'
    ).count()
    
    # Completed tests
    completed_tests = lab_tests.filter(
        notes__icontains='completed'
    ).count()
    
    context = {
        'lab_tests': lab_tests,
        'pending_tests': pending_tests,
        'completed_tests': completed_tests,
        'title': 'Laboratory'
    }
    return render(request, 'staff/laboratory.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or (hasattr(u, 'staff_profile') and u.staff_profile.role == 'pharmacist'))
def pharmacy(request):
    """Pharmacy view for medication management"""
    from inventory.models import Medicine, MedicineTransaction
    
    # Low stock medications
    low_stock_medicines = Medicine.objects.filter(
        quantity__lte=F('reorder_level')
    ).order_by('quantity')[:10]
    
    # Today's prescriptions
    today = date.today()
    today_prescriptions = MedicineTransaction.objects.filter(
        created_at__date=today,
        transaction_type='stock_out'
    ).select_related('medicine', 'patient', 'doctor')[:10]
    
    # Expiring medicines (next 30 days)
    thirty_days_later = today + timedelta(days=30)
    expiring_medicines = Medicine.objects.filter(
        expiry_date__range=[today, thirty_days_later]
    ).order_by('expiry_date')[:5]
    
    # Popular medicines
    popular_medicines = MedicineTransaction.objects.filter(
        transaction_type='stock_out'
    ).values('medicine__name').annotate(
        total_quantity=Sum('quantity')
    ).order_by('-total_quantity')[:5]
    
    context = {
        'low_stock_medicines': low_stock_medicines,
        'today_prescriptions': today_prescriptions,
        'expiring_medicines': expiring_medicines,
        'popular_medicines': popular_medicines,
        'title': 'Pharmacy'
    }
    return render(request, 'staff/pharmacy.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def staff_reports(request):
    """Staff performance reports (admin only)"""
    # Date range
    date_from = request.GET.get('date_from', (date.today() - timedelta(days=30)).isoformat())
    date_to = request.GET.get('date_to', date.today().isoformat())
    
    # Staff performance metrics
    staff_performance = []
    
    # Receptionists
    receptionists = StaffProfile.objects.filter(role='receptionist', is_active=True)
    for staff in receptionists:
        appointments = Appointment.objects.filter(
            approved_by=staff.user,
            approved_at__date__range=[date_from, date_to]
        )
        
        invoices = Invoice.objects.filter(
            created_by=staff.user,
            created_at__date__range=[date_from, date_to]
        )
        
        staff_performance.append({
            'staff': staff,
            'appointments_handled': appointments.count(),
            'invoices_created': invoices.count(),
            'revenue_generated': invoices.aggregate(total=Sum('total_amount'))['total'] or 0,
        })
    
    # Nurses
    nurses = StaffProfile.objects.filter(role='nurse', is_active=True)
    for staff in nurses:
        # Count appointments where nurse assisted
        appointments = Appointment.objects.filter(
            notes__icontains=staff.user.get_full_name(),
            appointment_date__range=[date_from, date_to]
        )
        
        staff_performance.append({
            'staff': staff,
            'patients_assisted': appointments.count(),
            'appointments': appointments,
        })
    
    # Overall statistics
    total_staff = StaffProfile.objects.filter(is_active=True).count()
    active_staff = StaffProfile.objects.filter(is_active=True).count()
    
    # Department-wise staff count
    department_stats = StaffProfile.objects.filter(is_active=True).values('department').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Role-wise staff count
    role_stats = StaffProfile.objects.filter(is_active=True).values('role').annotate(
        count=Count('id')
    ).order_by('-count')
    
    context = {
        'date_from': date_from,
        'date_to': date_to,
        'staff_performance': staff_performance,
        'total_staff': total_staff,
        'active_staff': active_staff,
        'department_stats': department_stats,
        'role_stats': role_stats,
        'title': 'Staff Reports'
    }
    return render(request, 'staff/staff_reports.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def staff_attendance(request):
    """Staff attendance tracking"""
    today = date.today()
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'check_in':
            # Record check-in
            request.session['checked_in'] = True
            request.session['check_in_time'] = timezone.now().isoformat()
            messages.success(request, 'Checked in successfully!')
            
        elif action == 'check_out':
            # Record check-out
            request.session['checked_in'] = False
            messages.success(request, 'Checked out successfully!')
    
    # Check if user is checked in
    checked_in = request.session.get('checked_in', False)
    check_in_time = request.session.get('check_in_time')
    
    if check_in_time:
        check_in_time = timezone.datetime.fromisoformat(check_in_time)
    
    context = {
        'checked_in': checked_in,
        'check_in_time': check_in_time,
        'today': today,
        'title': 'Attendance'
    }
    return render(request, 'staff/attendance.html', context)

# API endpoints
@login_required
def api_staff_stats(request):
    """API endpoint for staff statistics"""
    user = request.user
    
    if user.is_superadmin:
        # Overall staff statistics
        total_staff = StaffProfile.objects.count()
        active_staff = StaffProfile.objects.filter(is_active=True).count()
        
        # Department distribution
        department_dist = StaffProfile.objects.values('department').annotate(
            count=Count('id')
        ).filter(department__isnull=False)
        
        # Role distribution
        role_dist = StaffProfile.objects.values('role').annotate(
            count=Count('id')
        )
        
        return JsonResponse({
            'total_staff': total_staff,
            'active_staff': active_staff,
            'department_dist': list(department_dist),
            'role_dist': list(role_dist),
        })
    
    elif hasattr(user, 'staff_profile'):
        # Staff-specific statistics
        staff_profile = user.staff_profile
        
        if staff_profile.role == 'receptionist':
            # Receptionist stats
            today_appointments = Appointment.objects.filter(
                appointment_date=date.today()
            ).count()
            
            pending_approvals = Appointment.objects.filter(
                status='pending'
            ).count()
            
            today_payments = Invoice.objects.filter(
                payment_date__date=date.today()
            ).aggregate(total=Sum('amount_paid'))['total'] or 0
            
            return JsonResponse({
                'today_appointments': today_appointments,
                'pending_approvals': pending_approvals,
                'today_payments': float(today_payments),
                'role': staff_profile.role,
            })
        
        elif staff_profile.role == 'nurse':
            # Nurse stats
            today_patients = Appointment.objects.filter(
                appointment_date=date.today(),
                status='approved'
            ).count()
            
            waiting_patients = Appointment.objects.filter(
                appointment_date=date.today(),
                status='approved'
            ).exclude(
                Q(notes__icontains='completed') | Q(notes__icontains='discharged')
            ).count()
            
            return JsonResponse({
                'today_patients': today_patients,
                'waiting_patients': waiting_patients,
                'role': staff_profile.role,
            })
    
    return JsonResponse({'error': 'Unauthorized'}, status=403)