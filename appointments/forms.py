from django import forms
from django.utils import timezone
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Div, Field
from .models import Appointment

class AppointmentForm(forms.ModelForm):
    """Form for booking appointments"""
    appointment_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'min': timezone.now().date().isoformat()
        })
    )
    
    appointment_time = forms.TimeField(
        widget=forms.TimeInput(attrs={
            'class': 'form-control',
            'type': 'time'
        })
    )
    
    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'appointment_time', 'appointment_type', 'reason']
        widgets = {
            'doctor': forms.Select(attrs={'class': 'form-control'}),
            'appointment_type': forms.Select(attrs={'class': 'form-control'}),
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe your symptoms...'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filter doctors to only show approved doctors
        from core.models import User
        if self.user and self.user.is_patient:
            self.fields['doctor'].queryset = User.objects.filter(
                user_type='doctor', 
                is_approved=True,
                doctor_profile__is_available=True
            )
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_class = 'form-horizontal'
        self.helper.label_class = 'col-md-3'
        self.helper.field_class = 'col-md-9'
        
        self.helper.layout = Layout(
            'doctor',
            Row(
                Column('appointment_date', css_class='col-md-6'),
                Column('appointment_time', css_class='col-md-6'),
            ),
            'appointment_type',
            'reason',
            Div(
                Submit('submit', 'Book Appointment', css_class='btn btn-primary btn-lg w-100'),
                css_class='mt-4'
            )
        )

class AppointmentUpdateForm(forms.ModelForm):
    """Form for updating appointment status (used by doctors/admins)"""
    class Meta:
        model = Appointment
        fields = ['status', 'diagnosis', 'prescription', 'notes', 'followup_date', 'followup_notes']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'prescription': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'followup_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'followup_notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            'status',
            Field('diagnosis'),
            Field('prescription'),
            Field('notes'),
            'followup_date',
            'followup_notes',
            Div(
                Submit('submit', 'Update Appointment', css_class='btn btn-primary'),
                css_class='mt-3'
            )
        )