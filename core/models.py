from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

# Custom User Manager
class CustomUserManager(BaseUserManager):
    """Custom manager for creating different types of users"""
    
    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password
        """
        if not email:
            raise ValueError(_('The Email must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a SuperUser with the given email and password
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('user_type', 'superadmin')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        
        return self.create_user(email, password, **extra_fields)

# Custom User Model
class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User Model with three types: superadmin, doctor, patient
    """
    USER_TYPE_CHOICES = (
        ('superadmin', 'Super Admin'),
        ('doctor', 'Doctor'),
        ('patient', 'Patient'),
    )
    
    email = models.EmailField(_('email address'), unique=True)
    first_name = models.CharField(_('first name'), max_length=30)
    last_name = models.CharField(_('last name'), max_length=30)
    cnic = models.CharField(_('CNIC'), max_length=15, unique=True, null=True, blank=True)
    phone = models.CharField(_('phone number'), max_length=15)
    
    # User Type
    user_type = models.CharField(_('user type'), max_length=20, choices=USER_TYPE_CHOICES, default='patient')
    
    # Status fields
    is_approved = models.BooleanField(_('approved'), default=False)
    is_active = models.BooleanField(_('active'), default=True)
    is_staff = models.BooleanField(_('staff status'), default=False)
    
    # Timestamps
    date_joined = models.DateTimeField(_('date joined'), default=timezone.now)
    last_login = models.DateTimeField(_('last login'), auto_now=True)
    
    # Address (Pakistan specific)
    address = models.TextField(_('address'), blank=True)
    city = models.CharField(_('city'), max_length=50, default='Karachi')
    province = models.CharField(_('province'), max_length=50, choices=[
        ('sindh', 'Sindh'),
        ('punjab', 'Punjab'),
        ('kpk', 'Khyber Pakhtunkhwa'),
        ('balochistan', 'Balochistan'),
        ('gilgit', 'Gilgit-Baltistan'),
        ('ajk', 'Azad Jammu & Kashmir')
    ], default='sindh')
    
    objects = CustomUserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'phone']
    
    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_user_type_display()})"
    
    def get_full_name(self):
        """
        Returns the first_name plus the last_name
        """
        return f"{self.first_name} {self.last_name}"
    
    def get_short_name(self):
        """
        Returns the short name for the user
        """
        return self.first_name
    
    def approve_user(self):
        """Approve the user"""
        self.is_approved = True
        self.save()
    
    @property
    def is_doctor(self):
        """Check if user is doctor"""
        return self.user_type == 'doctor'
    
    @property
    def is_patient(self):
        """Check if user is patient"""
        return self.user_type == 'patient'
    
    @property
    def is_superadmin(self):
        """Check if user is superadmin"""
        return self.user_type == 'superadmin'

# Doctor Profile Model
class DoctorProfile(models.Model):
    """
    Extended profile for Doctors with medical specific information
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile')
    
    # Professional Information
    specialization = models.CharField(_('specialization'), max_length=100)
    qualification = models.CharField(_('qualification'), max_length=200)
    license_number = models.CharField(_('PMDC license number'), max_length=50, unique=True)
    experience_years = models.PositiveIntegerField(_('years of experience'), default=0)
    
    # Hospital Information
    department = models.CharField(_('department'), max_length=100)
    consultation_fee = models.DecimalField(_('consultation fee'), max_digits=10, decimal_places=2, default=0)
    available_time = models.CharField(_('available time'), max_length=200, help_text="e.g., 9 AM - 5 PM")
    
    # Status
    is_available = models.BooleanField(_('available'), default=True)
    
    # Additional Info
    bio = models.TextField(_('bio'), blank=True)
    profile_picture = models.ImageField(_('profile picture'), upload_to='doctors/', null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Doctor Profile')
        verbose_name_plural = _('Doctor Profiles')
    
    def __str__(self):
        return f"Dr. {self.user.get_full_name()} - {self.specialization}"

# Patient Profile Model
class PatientProfile(models.Model):
    """
    Extended profile for Patients
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient_profile')
    
    # Personal Information
    date_of_birth = models.DateField(_('date of birth'))
    GENDER_CHOICES = (
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    )
    gender = models.CharField(_('gender'), max_length=10, choices=GENDER_CHOICES)
    blood_group = models.CharField(_('blood group'), max_length=5, choices=[
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ])
    
    # Emergency Contact
    emergency_contact_name = models.CharField(_('emergency contact name'), max_length=100)
    emergency_contact_phone = models.CharField(_('emergency contact phone'), max_length=15)
    emergency_contact_relation = models.CharField(_('relation'), max_length=50)
    
    # Medical Information
    allergies = models.TextField(_('allergies'), blank=True)
    current_medications = models.TextField(_('current medications'), blank=True)
    medical_history = models.TextField(_('medical history'), blank=True)
    
    # Insurance Information
    insurance_provider = models.CharField(_('insurance provider'), max_length=100, blank=True)
    insurance_policy_number = models.CharField(_('policy number'), max_length=50, blank=True)
    
    # Additional
    profile_picture = models.ImageField(_('profile picture'), upload_to='patients/', null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Patient Profile')
        verbose_name_plural = _('Patient Profiles')
    
    def __str__(self):
        return f"{self.user.get_full_name()} - Patient"
    
    @property
    def age(self):
        """Calculate age from date of birth"""
        today = timezone.now().date()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )

# Staff Profile Model (for non-doctor staff)

# Staff profile moved to staff app