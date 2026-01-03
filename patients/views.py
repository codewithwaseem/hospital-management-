from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Sum, Q
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import date, timedelta
from core.models import User, PatientProfile
from appointments.models import Appointment
from billing.models import Invoice


@login_required
def patient_dashboard(request):
    """Patient's main dashboard"""
    if not request.user.is_patient:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    patient = request.user
    patient_profile = get_object_or_404(PatientProfile, user=patient)
    
    # Get upcoming appointments
    upcoming_appointments = Appointment.objects.filter(
        patient=patient,
        appointment_date__gte=date.today(),
        status__in=['approved', 'pending']
    ).order_by('appointment_date', 'appointment_time')[:5]
    
    # Get recent appointments
    recent_appointments = Appointment.objects.filter(
        patient=patient
    ).order_by('-created_at')[:5]
    
    # Get medical statistics
    total_appointments = Appointment.objects.filter(patient=patient).count()
    completed_appointments = Appointment.objects.filter(patient=patient, status='completed').count()
    pending_appointments = Appointment.objects.filter(patient=patient, status='pending').count()
    
    # Get pending bills
    pending_bills = Invoice.objects.filter(patient=patient, status='unpaid').count()
    
    context = {
        'patient': patient,
        'patient_profile': patient_profile,
        'upcoming_appointments': upcoming_appointments,
        'recent_appointments': recent_appointments,
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'pending_appointments': pending_appointments,
        'pending_bills': pending_bills,
        'title': 'Patient Dashboard'
    }
    return render(request, 'patients/dashboard.html', context)


@login_required
def patient_medical_history(request):
    """View patient's complete medical history"""
    if not request.user.is_patient:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    patient = request.user
    patient_profile = get_object_or_404(PatientProfile, user=patient)
    
    # Get all completed appointments with prescriptions
    medical_records = Appointment.objects.filter(
        patient=patient,
        status='completed'
    ).exclude(Q(prescription='') & Q(diagnosis='')).order_by('-appointment_date')
    
    context = {
        'patient': patient,
        'patient_profile': patient_profile,
        'medical_records': medical_records,
        'title': 'Medical History'
    }
    return render(request, 'patients/medical_history.html', context)


@login_required
def patient_prescriptions(request):
    """View patient's prescriptions"""
    if not request.user.is_patient:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    patient = request.user
    
    # Get appointments with prescriptions
    prescriptions = Appointment.objects.filter(
        patient=patient
    ).exclude(prescription='').order_by('-appointment_date')
    
    context = {
        'patient': patient,
        'prescriptions': prescriptions,
        'title': 'My Prescriptions'
    }
    return render(request, 'patients/prescriptions.html', context)


@login_required
def patient_reports(request):
    """View patient's medical reports"""
    if not request.user.is_patient:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    patient = request.user
    
    # Get appointment statistics for charts
    appointments_by_status = Appointment.objects.filter(patient=patient).values('status').annotate(
        count=Count('id')
    )
    
    # Monthly appointment trend
    monthly_trend = Appointment.objects.filter(
        patient=patient
    ).annotate(
        month=TruncMonth('appointment_date')
    ).values('month').annotate(
        count=Count('id')
    ).order_by('month')
    
    context = {
        'patient': patient,
        'appointments_by_status': list(appointments_by_status),
        'monthly_trend': list(monthly_trend),
        'title': 'Medical Reports'
    }
    return render(request, 'patients/reports.html', context)


@login_required
def patient_billing(request):
    """View patient's billing information"""
    if not request.user.is_patient:
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    patient = request.user
    
    # Get invoices
    invoices = Invoice.objects.filter(patient=patient).order_by('-created_at')
    
    # Billing summary
    total_billed = Invoice.objects.filter(patient=patient).aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_paid = Invoice.objects.filter(patient=patient, status='paid').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_due = total_billed - total_paid
    
    context = {
        'patient': patient,
        'invoices': invoices,
        'total_billed': total_billed,
        'total_paid': total_paid,
        'total_due': total_due,
        'title': 'Billing'
    }
    return render(request, 'patients/billing.html', context)


@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_doctor)
def patient_list(request):
    """List all patients (for admin/doctors)"""
    patients = User.objects.filter(user_type='patient', is_approved=True).select_related('patient_profile')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        patients = patients.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query) |
            Q(cnic__icontains=search_query)
        )
    
    context = {
        'patients': patients,
        'search_query': search_query,
        'title': 'Patient List'
    }
    return render(request, 'patients/patient_list.html', context)


@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_doctor)
def patient_detail_admin(request, patient_id):
    """View patient details (for admin/doctors)"""
    patient = get_object_or_404(User, id=patient_id, user_type='patient')
    patient_profile = get_object_or_404(PatientProfile, user=patient)
    
    # Get patient's appointments
    appointments = Appointment.objects.filter(patient=patient).order_by('-appointment_date')
    
    # Get medical statistics
    total_appointments = appointments.count()
    completed_appointments = appointments.filter(status='completed').count()
    
    context = {
        'patient': patient,
        'patient_profile': patient_profile,
        'appointments': appointments[:10],  # Last 10 appointments
        'total_appointments': total_appointments,
        'completed_appointments': completed_appointments,
        'title': f'Patient: {patient.get_full_name()}'
    }
    return render(request, 'patients/patient_detail_admin.html', context)
