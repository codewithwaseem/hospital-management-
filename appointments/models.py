from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from core.models import User, DoctorProfile, PatientProfile

class Appointment(models.Model):
    """
    Appointment model for managing patient-doctor appointments
    """
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )
    
    APPOINTMENT_TYPE_CHOICES = (
        ('checkup', 'General Checkup'),
        ('followup', 'Follow-up'),
        ('emergency', 'Emergency'),
        ('consultation', 'Consultation'),
        ('surgery', 'Surgery'),
        ('other', 'Other'),
    )
    
    # Basic Information
    patient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='patient_appointments')
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='doctor_appointments')
    
    # Appointment Details
    appointment_date = models.DateField(_('appointment date'))
    appointment_time = models.TimeField(_('appointment time'))
    appointment_type = models.CharField(_('appointment type'), max_length=20, choices=APPOINTMENT_TYPE_CHOICES, default='consultation')
    reason = models.TextField(_('reason for appointment'), help_text="Describe your symptoms or reason for visit")
    
    # Status and Approval
    status = models.CharField(_('status'), max_length=20, choices=STATUS_CHOICES, default='pending')
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_appointments')
    approved_at = models.DateTimeField(_('approved at'), null=True, blank=True)
    
    # Consultation Details (filled after appointment)
    diagnosis = models.TextField(_('diagnosis'), blank=True)
    prescription = models.TextField(_('prescription'), blank=True)
    notes = models.TextField(_('doctor notes'), blank=True)
    
    # Follow-up Information
    followup_date = models.DateField(_('follow-up date'), null=True, blank=True)
    followup_notes = models.TextField(_('follow-up notes'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Appointment')
        verbose_name_plural = _('Appointments')
        ordering = ['-appointment_date', 'appointment_time']
    
    def __str__(self):
        return f"Appointment #{self.id}: {self.patient.get_full_name()} with Dr. {self.doctor.get_full_name()}"
    
    def save(self, *args, **kwargs):
        # Auto-approve if doctor approves their own appointments
        if self.status == 'approved' and not self.approved_at:
            self.approved_at = timezone.now()
        super().save(*args, **kwargs)
    
    @property
    def is_upcoming(self):
        """Check if appointment is in the future"""
        appointment_datetime = timezone.make_aware(
            timezone.datetime.combine(self.appointment_date, self.appointment_time)
        )
        return appointment_datetime > timezone.now()
    
    @property
    def is_past(self):
        """Check if appointment is in the past"""
        return not self.is_upcoming
    
    @property
    def formatted_datetime(self):
        """Return formatted date and time"""
        return f"{self.appointment_date.strftime('%d %b, %Y')} at {self.appointment_time.strftime('%I:%M %p')}"

class TimeSlot(models.Model):
    """
    Doctor's available time slots
    """
    doctor = models.ForeignKey(User, on_delete=models.CASCADE, related_name='time_slots')
    day_of_week = models.IntegerField(_('day of week'), choices=[
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    ])
    start_time = models.TimeField(_('start time'))
    end_time = models.TimeField(_('end time'))
    is_available = models.BooleanField(_('available'), default=True)
    
    class Meta:
        verbose_name = _('Time Slot')
        verbose_name_plural = _('Time Slots')
        unique_together = ['doctor', 'day_of_week', 'start_time']
    
    def __str__(self):
        return f"{self.doctor.get_full_name()} - {self.get_day_of_week_display()} {self.start_time} to {self.end_time}"

class AppointmentReminder(models.Model):
    """
    Reminders for appointments
    """
    appointment = models.OneToOneField(Appointment, on_delete=models.CASCADE, related_name='reminder')
    reminder_sent = models.BooleanField(_('reminder sent'), default=False)
    reminder_time = models.DateTimeField(_('reminder time'))
    sent_at = models.DateTimeField(_('sent at'), null=True, blank=True)
    
    class Meta:
        verbose_name = _('Appointment Reminder')
        verbose_name_plural = _('Appointment Reminders')
    
    def __str__(self):
        return f"Reminder for Appointment #{self.appointment.id}"