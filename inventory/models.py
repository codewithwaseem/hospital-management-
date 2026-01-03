from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from decimal import Decimal

class MedicineCategory(models.Model):
    """Medicine categories for organization"""
    name = models.CharField(_('category name'), max_length=100, unique=True)
    description = models.TextField(_('description'), blank=True)
    
    class Meta:
        verbose_name = _('Medicine Category')
        verbose_name_plural = _('Medicine Categories')
    
    def __str__(self):
        return self.name

class Medicine(models.Model):
    """
    Medicine inventory management
    """
    MEDICINE_TYPE_CHOICES = (
        ('tablet', 'Tablet'),
        ('capsule', 'Capsule'),
        ('syrup', 'Syrup'),
        ('injection', 'Injection'),
        ('ointment', 'Ointment'),
        ('drops', 'Drops'),
        ('inhaler', 'Inhaler'),
        ('other', 'Other'),
    )
    
    # Basic Information
    name = models.CharField(_('medicine name'), max_length=200)
    generic_name = models.CharField(_('generic name'), max_length=200, blank=True)
    brand = models.CharField(_('brand'), max_length=100, blank=True)
    medicine_type = models.CharField(_('medicine type'), max_length=20, choices=MEDICINE_TYPE_CHOICES, default='tablet')
    category = models.ForeignKey(MedicineCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='medicines')
    
    # Inventory Details
    quantity = models.PositiveIntegerField(_('quantity'), default=0)
    reorder_level = models.PositiveIntegerField(_('reorder level'), default=10)
    unit = models.CharField(_('unit'), max_length=50, help_text="e.g., mg, ml, pieces")
    batch_number = models.CharField(_('batch number'), max_length=100, blank=True)
    
    # Pricing
    unit_price = models.DecimalField(_('unit price'), max_digits=10, decimal_places=2, default=0)
    selling_price = models.DecimalField(_('selling price'), max_digits=10, decimal_places=2, default=0)
    
    # Medical Information
    dosage = models.CharField(_('dosage'), max_length=100, blank=True)
    side_effects = models.TextField(_('side effects'), blank=True)
    contraindications = models.TextField(_('contraindications'), blank=True)
    storage_instructions = models.TextField(_('storage instructions'), blank=True)
    
    # Expiry Information
    manufacturing_date = models.DateField(_('manufacturing date'), null=True, blank=True)
    expiry_date = models.DateField(_('expiry date'), null=True, blank=True)
    
    # Supplier Information
    supplier_name = models.CharField(_('supplier name'), max_length=200, blank=True)
    supplier_contact = models.CharField(_('supplier contact'), max_length=100, blank=True)
    
    # Status
    is_active = models.BooleanField(_('active'), default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Medicine')
        verbose_name_plural = _('Medicines')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.brand}) - {self.quantity} {self.unit} available"
    
    @property
    def is_low_stock(self):
        """Check if medicine is low on stock"""
        return self.quantity <= self.reorder_level
    
    @property
    def is_expired(self):
        """Check if medicine is expired"""
        if self.expiry_date:
            return self.expiry_date < timezone.now().date()
        return False
    
    @property
    def total_value(self):
        """Calculate total inventory value"""
        return self.quantity * self.unit_price
    
    @property
    def expiry_status(self):
        """Get expiry status"""
        if not self.expiry_date:
            return 'unknown'
        
        days_to_expiry = (self.expiry_date - timezone.now().date()).days
        
        if days_to_expiry < 0:
            return 'expired'
        elif days_to_expiry <= 30:
            return 'expiring_soon'
        elif days_to_expiry <= 90:
            return 'expiring_in_3_months'
        else:
            return 'valid'

class MedicineTransaction(models.Model):
    """
    Medicine inventory transactions (stock in/out)
    """
    TRANSACTION_TYPE_CHOICES = (
        ('stock_in', 'Stock In'),
        ('stock_out', 'Stock Out'),
        ('return', 'Return'),
        ('adjustment', 'Adjustment'),
    )
    
    medicine = models.ForeignKey(Medicine, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(_('transaction type'), max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    quantity = models.IntegerField(_('quantity'))
    
    # Reference information
    reference_number = models.CharField(_('reference number'), max_length=100, blank=True)
    invoice_number = models.CharField(_('invoice number'), max_length=100, blank=True)
    
    # Related entities
    patient = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='medicine_transactions')
    doctor = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='prescribed_medicines')
    appointment = models.ForeignKey('appointments.Appointment', on_delete=models.SET_NULL, null=True, blank=True, related_name='medicine_transactions')
    
    # Notes
    notes = models.TextField(_('notes'), blank=True)
    
    # Pricing (for stock out transactions)
    unit_price = models.DecimalField(_('unit price'), max_digits=10, decimal_places=2, null=True, blank=True)
    total_price = models.DecimalField(_('total price'), max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, related_name='created_transactions')
    
    class Meta:
        verbose_name = _('Medicine Transaction')
        verbose_name_plural = _('Medicine Transactions')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.medicine.name} ({self.quantity})"
    
    def save(self, *args, **kwargs):
        # Calculate total price if unit price is provided
        if self.unit_price and not self.total_price:
            self.total_price = self.unit_price * abs(self.quantity)
        
        # Update medicine quantity based on transaction type
        if self.pk is None:  # New transaction
            if self.transaction_type in ['stock_in', 'return']:
                self.medicine.quantity += self.quantity
            elif self.transaction_type in ['stock_out', 'adjustment']:
                self.medicine.quantity -= abs(self.quantity)
            self.medicine.save()
        
        super().save(*args, **kwargs)

class Equipment(models.Model):
    """
    Medical equipment inventory
    """
    EQUIPMENT_STATUS_CHOICES = (
        ('available', 'Available'),
        ('in_use', 'In Use'),
        ('maintenance', 'Under Maintenance'),
        ('damaged', 'Damaged'),
        ('disposed', 'Disposed'),
    )
    
    # Basic Information
    name = models.CharField(_('equipment name'), max_length=200)
    equipment_id = models.CharField(_('equipment ID'), max_length=100, unique=True)
    category = models.CharField(_('category'), max_length=100)
    manufacturer = models.CharField(_('manufacturer'), max_length=200, blank=True)
    model = models.CharField(_('model'), max_length=100, blank=True)
    
    # Specifications
    specifications = models.TextField(_('specifications'), blank=True)
    warranty_period = models.CharField(_('warranty period'), max_length=100, blank=True)
    
    # Purchase Information
    purchase_date = models.DateField(_('purchase date'), null=True, blank=True)
    purchase_price = models.DecimalField(_('purchase price'), max_digits=12, decimal_places=2, null=True, blank=True)
    supplier = models.CharField(_('supplier'), max_length=200, blank=True)
    
    # Current Status
    status = models.CharField(_('status'), max_length=20, choices=EQUIPMENT_STATUS_CHOICES, default='available')
    current_location = models.CharField(_('current location'), max_length=200, blank=True)
    assigned_to = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_equipment')
    
    # Maintenance Information
    last_maintenance_date = models.DateField(_('last maintenance date'), null=True, blank=True)
    next_maintenance_date = models.DateField(_('next maintenance date'), null=True, blank=True)
    maintenance_notes = models.TextField(_('maintenance notes'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Equipment')
        verbose_name_plural = _('Equipment')
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.equipment_id}) - {self.get_status_display()}"
    
    @property
    def requires_maintenance(self):
        """Check if equipment requires maintenance"""
        if self.next_maintenance_date:
            return self.next_maintenance_date <= timezone.now().date()
        return False
    
    @property
    def age_in_years(self):
        """Calculate equipment age in years"""
        if self.purchase_date:
            delta = timezone.now().date() - self.purchase_date
            return delta.days // 365
        return None

class Supplier(models.Model):
    """
    Medicine and equipment suppliers
    """
    name = models.CharField(_('supplier name'), max_length=200)
    contact_person = models.CharField(_('contact person'), max_length=100, blank=True)
    email = models.EmailField(_('email'), blank=True)
    phone = models.CharField(_('phone'), max_length=20)
    address = models.TextField(_('address'), blank=True)
    
    # Business Information
    tax_number = models.CharField(_('tax number'), max_length=100, blank=True)
    payment_terms = models.CharField(_('payment terms'), max_length=200, blank=True)
    
    # Products supplied
    supplies_medicines = models.BooleanField(_('supplies medicines'), default=True)
    supplies_equipment = models.BooleanField(_('supplies equipment'), default=False)
    
    # Status
    is_active = models.BooleanField(_('active'), default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = _('Supplier')
        verbose_name_plural = _('Suppliers')
    
    def __str__(self):
        return self.name