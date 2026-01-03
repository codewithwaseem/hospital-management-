from django import forms
from .models import Medicine, MedicineTransaction, Equipment, Supplier, MedicineCategory


class MedicineForm(forms.ModelForm):
    """Form for adding/editing medicines"""
    class Meta:
        model = Medicine
        fields = ['name', 'generic_name', 'brand', 'medicine_type', 'category', 'quantity', 'unit', 'reorder_level', 'unit_price', 'selling_price', 'dosage', 'expiry_date', 'batch_number']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Medicine Name'}),
            'generic_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Generic Name'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Brand'}),
            'medicine_type': forms.Select(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Quantity'}),
            'unit': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., mg, ml, pieces'}),
            'reorder_level': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Reorder Level'}),
            'unit_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Unit Price', 'step': '0.01'}),
            'selling_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Selling Price', 'step': '0.01'}),
            'dosage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dosage'}),
            'expiry_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'batch_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Batch Number'}),
        }


class MedicineTransactionForm(forms.ModelForm):
    """Form for recording medicine transactions"""
    class Meta:
        model = MedicineTransaction
        fields = ['medicine', 'quantity', 'transaction_type', 'reference_number', 'notes']
        widgets = {
            'medicine': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Quantity'}),
            'transaction_type': forms.Select(attrs={'class': 'form-control'}),
            'reference_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Reference Number'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes'}),
        }


class EquipmentForm(forms.ModelForm):
    """Form for adding/editing equipment"""
    class Meta:
        model = Equipment
        fields = ['name', 'equipment_id', 'category', 'manufacturer', 'model', 'purchase_date', 'purchase_price', 'status', 'current_location', 'last_maintenance_date', 'next_maintenance_date']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Equipment Name'}),
            'equipment_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Equipment ID'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Category'}),
            'manufacturer': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Manufacturer'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Model'}),
            'purchase_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'purchase_price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Purchase Price', 'step': '0.01'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'current_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Location'}),
            'last_maintenance_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'next_maintenance_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class SupplierForm(forms.ModelForm):
    """Form for adding/editing suppliers"""
    class Meta:
        model = Supplier
        fields = ['name', 'contact_person', 'email', 'phone', 'address', 'tax_number', 'payment_terms', 'supplies_medicines', 'supplies_equipment']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Supplier Name'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contact Person'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Address'}),
            'tax_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Tax Number'}),
            'payment_terms': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Payment Terms'}),
            'supplies_medicines': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'supplies_equipment': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
