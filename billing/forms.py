from django import forms
from django.utils import timezone
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Submit, Row, Column, Div, Field
from .models import Invoice, InvoiceItem, Payment, ServiceCharge

class InvoiceForm(forms.ModelForm):
    due_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'min': timezone.now().date().isoformat()
        })
    )
    
    class Meta:
        model = Invoice
        fields = [
            'patient', 'appointment', 'invoice_date', 'due_date',
            'insurance_provider', 'insurance_claim_number', 'insurance_coverage',
            'notes', 'terms_and_conditions'
        ]
        widgets = {
            'invoice_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'terms_and_conditions': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Filter patients to only approved patients
        from core.models import User
        self.fields['patient'].queryset = User.objects.filter(
            user_type='patient', 
            is_approved=True
        )
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('patient', css_class='col-md-6'),
                Column('appointment', css_class='col-md-6'),
            ),
            Row(
                Column('invoice_date', css_class='col-md-6'),
                Column('due_date', css_class='col-md-6'),
            ),
            Row(
                Column('insurance_provider', css_class='col-md-4'),
                Column('insurance_claim_number', css_class='col-md-4'),
                Column('insurance_coverage', css_class='col-md-4'),
            ),
            'notes',
            'terms_and_conditions',
            Div(
                Submit('submit', 'Save Invoice', css_class='btn btn-primary btn-lg'),
                css_class='mt-4'
            )
        )

class InvoiceItemForm(forms.ModelForm):
    class Meta:
        model = InvoiceItem
        fields = [
            'description', 'medicine', 'service_type',
            'quantity', 'unit_price', 'tax_rate', 'discount',
            'notes'
        ]
        widgets = {
            'description': forms.TextInput(attrs={'class': 'form-control'}),
            'service_type': forms.TextInput(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Make medicine field optional
        self.fields['medicine'].required = False
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('description', css_class='col-md-8'),
                Column('service_type', css_class='col-md-4'),
            ),
            Row(
                Column('medicine', css_class='col-md-6'),
                Column('quantity', css_class='col-md-3'),
                Column('unit_price', css_class='col-md-3'),
            ),
            Row(
                Column('tax_rate', css_class='col-md-6'),
                Column('discount', css_class='col-md-6'),
            ),
            'notes',
            Div(
                Submit('submit', 'Add Item', css_class='btn btn-primary'),
                css_class='mt-3'
            )
        )

class PaymentForm(forms.ModelForm):
    payment_date = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={
            'type': 'datetime-local',
            'class': 'form-control'
        }),
        initial=timezone.now
    )
    
    class Meta:
        model = Payment
        fields = [
            'payment_date', 'amount', 'payment_method',
            'payment_reference', 'transaction_id',
            'status', 'notes'
        ]
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('payment_date', css_class='col-md-6'),
                Column('amount', css_class='col-md-6'),
            ),
            Row(
                Column('payment_method', css_class='col-md-6'),
                Column('status', css_class='col-md-6'),
            ),
            Row(
                Column('payment_reference', css_class='col-md-6'),
                Column('transaction_id', css_class='col-md-6'),
            ),
            'notes',
            Div(
                Submit('submit', 'Record Payment', css_class='btn btn-primary btn-lg'),
                css_class='mt-4'
            )
        )

class ServiceChargeForm(forms.ModelForm):
    class Meta:
        model = ServiceCharge
        fields = [
            'name', 'service_type', 'code',
            'standard_price', 'tax_rate',
            'description', 'is_active'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column('name', css_class='col-md-6'),
                Column('code', css_class='col-md-6'),
            ),
            Row(
                Column('service_type', css_class='col-md-6'),
                Column('standard_price', css_class='col-md-6'),
            ),
            Row(
                Column('tax_rate', css_class='col-md-6'),
                Column('is_active', css_class='col-md-6'),
            ),
            'description',
            Div(
                Submit('submit', 'Save Service Charge', css_class='btn btn-primary btn-lg'),
                css_class='mt-4'
            )
        )