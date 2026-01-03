from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models import User

class StaffProfile(models.Model):
    """Extended profile for Staff members"""
    
    ROLE_CHOICES = (
        ('receptionist', 'Receptionist'),
        ('nurse', 'Nurse'),
        ('pharmacist', 'Pharmacist'),
        ('lab_technician', 'Lab Technician'),
        ('cleaner', 'Cleaner'),
        ('security', 'Security'),
        ('administrator', 'Administrator'),
        ('other', 'Other'),
    )
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    
    # Professional Information
    employee_id = models.CharField(_('employee ID'), max_length=50, unique=True)
    role = models.CharField(_('role'), max_length=50, choices=ROLE_CHOICES)
    department = models.CharField(_('department'), max_length=100)
    
    # Salary Information
    salary = models.DecimalField(_('monthly salary'), max_digits=10, decimal_places=2, default=0)
    salary_paid_date = models.DateField(_('salary paid date'), null=True, blank=True)
    
    # Employment Details
    joining_date = models.DateField(_('joining date'))
    qualifications = models.TextField(_('qualifications'), blank=True)
    
    # Status
    is_active = models.BooleanField(_('active'), default=True)
    
    # Additional
    profile_picture = models.ImageField(_('profile picture'), upload_to='staff/', null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Staff Profile')
        verbose_name_plural = _('Staff Profiles')
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.get_role_display()}"

