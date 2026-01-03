from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q, Count
from django.utils import timezone
from datetime import date, timedelta
from .models import Appointment
from .forms import AppointmentForm, AppointmentUpdateForm
from core.models import User

@login_required
def book_appointment(request):
    """View for patients to book appointments"""
    if not request.user.is_patient:
        messages.error(request, 'Only patients can book appointments.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AppointmentForm(request.POST, user=request.user)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = request.user
            appointment.save()
            
            messages.success(request, 
                'Appointment booked successfully! '
                'Waiting for doctor approval.'
            )
            return redirect('appointments_list')
    else:
        form = AppointmentForm(user=request.user)
    
    # Get available doctors
    doctors = User.objects.filter(
        user_type='doctor', 
        is_approved=True,
        doctor_profile__is_available=True
    ).select_related('doctor_profile')
    
    context = {
        'form': form,
        'doctors': doctors,
        'title': 'Book Appointment'
    }
    return render(request, 'appointments/book_appointment.html', context)

@login_required
def appointments_list(request):
    """List appointments based on user type"""
    user = request.user
    
    if user.is_superadmin:
        appointments = Appointment.objects.all().order_by('-created_at')
    elif user.is_doctor:
        appointments = Appointment.objects.filter(doctor=user).order_by('-created_at')
    elif user.is_patient:
        appointments = Appointment.objects.filter(patient=user).order_by('-created_at')
    else:
        appointments = Appointment.objects.none()
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        appointments = appointments.filter(status=status_filter)
    
    # Date filter
    date_filter = request.GET.get('date')
    if date_filter:
        appointments = appointments.filter(appointment_date=date_filter)
    
    context = {
        'appointments': appointments,
        'status_choices': Appointment.STATUS_CHOICES,
        'title': 'My Appointments'
    }
    return render(request, 'appointments/appointments_list.html', context)

@login_required
def appointment_detail(request, appointment_id):
    """View appointment details"""
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    # Check if user has permission to view this appointment
    user = request.user
    if not (user.is_superadmin or appointment.patient == user or appointment.doctor == user):
        messages.error(request, 'You do not have permission to view this appointment.')
        return redirect('appointments_list')
    
    if request.method == 'POST' and (user.is_superadmin or appointment.doctor == user):
        form = AppointmentUpdateForm(request.POST, instance=appointment)
        if form.is_valid():
            appointment = form.save()
            if appointment.status == 'approved' and not appointment.approved_by:
                appointment.approved_by = user
                appointment.approved_at = timezone.now()
                appointment.save()
            
            messages.success(request, 'Appointment updated successfully!')
            return redirect('appointment_detail', appointment_id=appointment.id)
    else:
        form = AppointmentUpdateForm(instance=appointment)
    
    context = {
        'appointment': appointment,
        'form': form,
        'can_edit': user.is_superadmin or appointment.doctor == user,
        'title': f'Appointment #{appointment.id}'
    }
    return render(request, 'appointments/appointment_detail.html', context)

@login_required
def doctor_schedule(request):
    """Doctor's schedule view"""
    if not request.user.is_doctor:
        messages.error(request, 'Only doctors can view schedules.')
        return redirect('dashboard')
    
    today = date.today()
    start_of_week = today - timedelta(days=today.weekday())
    
    # Get appointments for the next 7 days
    appointments = Appointment.objects.filter(
        doctor=request.user,
        appointment_date__range=[start_of_week, start_of_week + timedelta(days=7)]
    ).order_by('appointment_date', 'appointment_time')
    
    # Group appointments by date
    schedule = {}
    for appointment in appointments:
        date_str = appointment.appointment_date.strftime('%Y-%m-%d')
        if date_str not in schedule:
            schedule[date_str] = []
        schedule[date_str].append(appointment)
    
    context = {
        'schedule': schedule,
        'start_of_week': start_of_week,
        'title': 'My Schedule'
    }
    return render(request, 'appointments/doctor_schedule.html', context)

@login_required
def appointment_calendar(request):
    """Calendar view for appointments"""
    user = request.user
    
    if user.is_superadmin:
        appointments = Appointment.objects.all()
    elif user.is_doctor:
        appointments = Appointment.objects.filter(doctor=user)
    elif user.is_patient:
        appointments = Appointment.objects.filter(patient=user)
    else:
        appointments = Appointment.objects.none()
    
    # Format for FullCalendar
    calendar_events = []
    for appointment in appointments:
        event = {
            'id': appointment.id,
            'title': f"{appointment.patient.first_name} - {appointment.get_appointment_type_display()}",
            'start': f"{appointment.appointment_date}T{appointment.appointment_time}",
            'className': f"appointment-{appointment.status}",
            'extendedProps': {
                'status': appointment.status,
                'type': appointment.appointment_type,
                'patient': appointment.patient.get_full_name(),
            }
        }
        calendar_events.append(event)
    
    context = {
        'calendar_events': calendar_events,
        'title': 'Appointment Calendar'
    }
    return render(request, 'appointments/calendar.html', context)

@login_required
def appointment_stats(request):
    """Appointment statistics"""
    user = request.user
    
    if user.is_superadmin:
        # Overall statistics
        total_appointments = Appointment.objects.count()
        pending_appointments = Appointment.objects.filter(status='pending').count()
        approved_appointments = Appointment.objects.filter(status='approved').count()
        completed_appointments = Appointment.objects.filter(status='completed').count()
        
        # Monthly statistics
        from django.db.models.functions import TruncMonth
        from django.db.models import Count
        
        monthly_stats = Appointment.objects.annotate(
            month=TruncMonth('appointment_date')
        ).values('month').annotate(
            total=Count('id'),
            completed=Count('id', filter=Q(status='completed'))
        ).order_by('month')
        
    elif user.is_doctor:
        # Doctor-specific statistics
        appointments = Appointment.objects.filter(doctor=user)
        total_appointments = appointments.count()
        pending_appointments = appointments.filter(status='pending').count()
        approved_appointments = appointments.filter(status='approved').count()
        completed_appointments = appointments.filter(status='completed').count()
        monthly_stats = []
    
    else:
        total_appointments = pending_appointments = approved_appointments = completed_appointments = 0
        monthly_stats = []
    
    context = {
        'total_appointments': total_appointments,
        'pending_appointments': pending_appointments,
        'approved_appointments': approved_appointments,
        'completed_appointments': completed_appointments,
        'monthly_stats': monthly_stats,
        'title': 'Appointment Statistics'
    }
    return render(request, 'appointments/stats.html', context)

# API endpoints
@login_required
def api_appointments(request):
    """API endpoint for appointments data"""
    user = request.user
    
    if user.is_superadmin:
        appointments = Appointment.objects.all()
    elif user.is_doctor:
        appointments = Appointment.objects.filter(doctor=user)
    elif user.is_patient:
        appointments = Appointment.objects.filter(patient=user)
    else:
        appointments = Appointment.objects.none()
    
    data = []
    for appointment in appointments:
        data.append({
            'id': appointment.id,
            'patient': appointment.patient.get_full_name(),
            'doctor': appointment.doctor.get_full_name(),
            'date': appointment.appointment_date.strftime('%Y-%m-%d'),
            'time': appointment.appointment_time.strftime('%H:%M'),
            'type': appointment.get_appointment_type_display(),
            'status': appointment.status,
            'status_display': appointment.get_status_display(),
        })
    
    return JsonResponse({'appointments': data})

@login_required
def api_update_status(request, appointment_id):
    """API endpoint to update appointment status"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    appointment = get_object_or_404(Appointment, id=appointment_id)
    
    # Check permissions
    if not (request.user.is_superadmin or appointment.doctor == request.user):
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    new_status = request.POST.get('status')
    if new_status in dict(Appointment.STATUS_CHOICES):
        appointment.status = new_status
        
        if new_status == 'approved' and not appointment.approved_by:
            appointment.approved_by = request.user
            appointment.approved_at = timezone.now()
        
        appointment.save()
        
        return JsonResponse({
            'success': True,
            'message': f'Appointment status updated to {appointment.get_status_display()}',
            'status': appointment.status,
            'status_display': appointment.get_status_display()
        })
    
    return JsonResponse({'error': 'Invalid status'}, status=400)