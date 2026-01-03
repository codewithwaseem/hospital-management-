from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import date, timedelta
from core.models import User, DoctorProfile, PatientProfile
from appointments.models import Appointment, TimeSlot
import json

@login_required
def doctor_dashboard(request):
    """Doctor's main dashboard"""
    if not request.user.is_doctor:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    doctor = request.user
    doctor_profile = get_object_or_404(DoctorProfile, user=doctor)
    
    # Today's appointments
    today = date.today()
    today_appointments = Appointment.objects.filter(
        doctor=doctor,
        appointment_date=today,
        status__in=['approved', 'pending']
    ).order_by('appointment_time')
    
    # Upcoming appointments (next 3 days)
    upcoming_date = today + timedelta(days=3)
    upcoming_appointments = Appointment.objects.filter(
        doctor=doctor,
        appointment_date__range=[today, upcoming_date],
        status='approved'
    ).exclude(appointment_date=today).order_by('appointment_date', 'appointment_time')[:5]
    
    # Appointment statistics
    total_appointments = Appointment.objects.filter(doctor=doctor).count()
    today_count = today_appointments.count()
    pending_count = Appointment.objects.filter(doctor=doctor, status='pending').count()
    completed_count = Appointment.objects.filter(doctor=doctor, status='completed').count()
    
    # Patient statistics
    unique_patients = Appointment.objects.filter(doctor=doctor).values('patient').distinct().count()
    
    # Recent patients
    recent_patients = User.objects.filter(
        patient_appointments__doctor=doctor
    ).distinct().order_by('-date_joined')[:5]
    
    context = {
        'doctor': doctor,
        'doctor_profile': doctor_profile,
        'today_appointments': today_appointments,
        'upcoming_appointments': upcoming_appointments,
        'total_appointments': total_appointments,
        'today_count': today_count,
        'pending_count': pending_count,
        'completed_count': completed_count,
        'unique_patients': unique_patients,
        'recent_patients': recent_patients,
        'title': 'Doctor Dashboard'
    }
    return render(request, 'doctors/dashboard.html', context)

@login_required
def doctor_schedule_management(request):
    """Doctor's schedule management"""
    if not request.user.is_doctor:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    doctor = request.user
    
    if request.method == 'POST':
        # Handle schedule updates
        day = request.POST.get('day')
        start_time = request.POST.get('start_time')
        end_time = request.POST.get('end_time')
        is_available = request.POST.get('is_available') == 'on'
        
        # Create or update time slot
        TimeSlot.objects.update_or_create(
            doctor=doctor,
            day_of_week=day,
            defaults={
                'start_time': start_time,
                'end_time': end_time,
                'is_available': is_available
            }
        )
        
        messages.success(request, 'Schedule updated successfully!')
        return redirect('doctor_schedule_management')
    
    # Get existing time slots
    time_slots = TimeSlot.objects.filter(doctor=doctor).order_by('day_of_week', 'start_time')
    
    context = {
        'doctor': doctor,
        'time_slots': time_slots,
        'title': 'Schedule Management'
    }
    return render(request, 'doctors/schedule_management.html', context)

@login_required
def doctor_patient_list(request):
    """List doctor's patients"""
    if not request.user.is_doctor:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    doctor = request.user
    
    # Get unique patients who have appointments with this doctor
    patient_ids = Appointment.objects.filter(doctor=doctor).values_list('patient', flat=True).distinct()
    patients = User.objects.filter(id__in=patient_ids).select_related('patient_profile')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        patients = patients.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    # Add appointment count for each patient
    patients_with_counts = []
    for patient in patients:
        appointment_count = Appointment.objects.filter(doctor=doctor, patient=patient).count()
        last_appointment = Appointment.objects.filter(doctor=doctor, patient=patient).order_by('-appointment_date').first()
        patients_with_counts.append({
            'patient': patient,
            'appointment_count': appointment_count,
            'last_appointment': last_appointment
        })
    
    context = {
        'doctor': doctor,
        'patients_with_counts': patients_with_counts,
        'search_query': search_query,
        'title': 'My Patients'
    }
    return render(request, 'doctors/patient_list.html', context)

@login_required
def doctor_prescriptions(request):
    """View and manage prescriptions"""
    if not request.user.is_doctor:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    doctor = request.user
    
    # Get appointments with prescriptions
    appointments = Appointment.objects.filter(
        doctor=doctor
    ).exclude(prescription='').order_by('-appointment_date')
    
    context = {
        'doctor': doctor,
        'appointments': appointments,
        'title': 'Prescriptions'
    }
    return render(request, 'doctors/prescriptions.html', context)

@login_required
def doctor_reports(request):
    """Doctor's reports and analytics"""
    if not request.user.is_doctor:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    doctor = request.user
    
    # Appointment statistics
    appointments = Appointment.objects.filter(doctor=doctor)
    
    # Monthly statistics
    from django.db.models.functions import TruncMonth
    monthly_stats = appointments.annotate(
        month=TruncMonth('appointment_date')
    ).values('month').annotate(
        total=Count('id'),
        completed=Count('id', filter=Q(status='completed')),
        revenue=Sum('doctor__doctor_profile__consultation_fee', filter=Q(status='completed'))
    ).order_by('month')
    
    # Status distribution
    status_distribution = appointments.values('status').annotate(
        count=Count('id')
    ).order_by('status')
    
    # Top patients by appointments
    top_patients = appointments.values(
        'patient__first_name', 'patient__last_name', 'patient__id'
    ).annotate(
        appointment_count=Count('id'),
        last_visit=Max('appointment_date')
    ).order_by('-appointment_count')[:5]
    
    context = {
        'doctor': doctor,
        'monthly_stats': list(monthly_stats),
        'status_distribution': list(status_distribution),
        'top_patients': list(top_patients),
        'title': 'Reports & Analytics'
    }
    return render(request, 'doctors/reports.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def doctor_list(request):
    """List all doctors (for admin)"""
    doctors = User.objects.filter(user_type='doctor', is_approved=True).select_related('doctor_profile')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        doctors = doctors.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(doctor_profile__specialization__icontains=search_query) |
            Q(doctor_profile__department__icontains=search_query)
        )
    
    context = {
        'doctors': doctors,
        'search_query': search_query,
        'title': 'Doctor List'
    }
    return render(request, 'doctors/doctor_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def doctor_detail_admin(request, doctor_id):
    """View doctor details (for admin)"""
    doctor = get_object_or_404(User, id=doctor_id, user_type='doctor')
    doctor_profile = get_object_or_404(DoctorProfile, user=doctor)
    
    # Get doctor's appointments
    appointments = Appointment.objects.filter(doctor=doctor).order_by('-appointment_date')
    
    # Get statistics
    total_appointments = appointments.count()
    completed_appointments = appointments.filter(status='completed').count()
    pending_appointments = appointments.filter(status='pending').count()
    total_earnings = appointments.filter(
        status='completed'
    ).aggregate(
        total=Sum('doctor__doctor_profile__consultation_fee')
    )['total'] or 0
    
    # Get time slots
    time_slots = TimeSlot.objects.filter(doctor=doctor)
    
    context = {
        'doctor': doctor,
        'doctor_profile': doctor_profile,
        'appointments': appointments[:10],  # Last 10 appointments
        'time_slots': time_slots,
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'pending_appointments': pending_appointments,
        'total_earnings': total_earnings,
        'title': f'Doctor: {doctor.get_full_name()}'
    }
    return render(request, 'doctors/doctor_detail_admin.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def doctor_availability(request):
    """Manage doctor availability (for admin)"""
    doctors = User.objects.filter(user_type='doctor', is_approved=True).select_related('doctor_profile')
    
    if request.method == 'POST':
        doctor_id = request.POST.get('doctor_id')
        is_available = request.POST.get('is_available') == 'on'
        
        doctor = get_object_or_404(User, id=doctor_id, user_type='doctor')
        doctor_profile = get_object_or_404(DoctorProfile, user=doctor)
        doctor_profile.is_available = is_available
        doctor_profile.save()
        
        messages.success(request, f'Availability updated for Dr. {doctor.get_full_name()}')
        return redirect('doctor_availability')
    
    context = {
        'doctors': doctors,
        'title': 'Doctor Availability'
    }
    return render(request, 'doctors/availability.html', context)