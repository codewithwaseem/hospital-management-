from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from decimal import Decimal

class Invoice(models.Model):
    """
    Invoice for patient billing
    """
    INVOICE_STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('sent', 'Sent'),
        ('partial', 'Partially Paid'),
        ('paid', 'Paid'),
        ('overdue', 'Overdue'),
        ('cancelled', 'Cancelled'),
    )
    
    PAYMENT_METHOD_CHOICES = (
        ('cash', 'Cash'),
        ('card', 'Credit/Debit Card'),
        ('bank_transfer', 'Bank Transfer'),
        ('cheque', 'Cheque'),
        ('insurance', 'Insurance'),
        ('online', 'Online Payment'),
    )
    
    # Basic Information
    invoice_number = models.CharField(_('invoice number'), max_length=50, unique=True)
    patient = models.ForeignKey('core.User', on_delete=models.CASCADE, related_name='invoices')
    
    # Appointment reference (if applicable)
    appointment = models.ForeignKey('appointments.Appointment', on_delete=models.SET_NULL, 
                                   null=True, blank=True, related_name='invoices')
    
    # Dates
    invoice_date = models.DateField(_('invoice date'), default=timezone.now)
    due_date = models.DateField(_('due date'))
    
    # Amounts
    subtotal = models.DecimalField(_('subtotal'), max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(_('tax amount'), max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(_('discount amount'), max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(_('total amount'), max_digits=12, decimal_places=2, default=0)
    amount_paid = models.DecimalField(_('amount paid'), max_digits=12, decimal_places=2, default=0)
    balance_due = models.DecimalField(_('balance due'), max_digits=12, decimal_places=2, default=0)
    
    # Payment Information
    payment_method = models.CharField(_('payment method'), max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True)
    payment_reference = models.CharField(_('payment reference'), max_length=100, blank=True)
    payment_date = models.DateTimeField(_('payment date'), null=True, blank=True)
    
    # Status
    status = models.CharField(_('status'), max_length=20, choices=INVOICE_STATUS_CHOICES, default='draft')
    
    # Insurance Information
    insurance_provider = models.CharField(_('insurance provider'), max_length=100, blank=True)
    insurance_claim_number = models.CharField(_('claim number'), max_length=100, blank=True)
    insurance_coverage = models.DecimalField(_('insurance coverage'), max_digits=12, decimal_places=2, default=0)
    
    # Notes
    notes = models.TextField(_('notes'), blank=True)
    terms_and_conditions = models.TextField(_('terms and conditions'), blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, related_name='created_invoices')
    
    class Meta:
        verbose_name = _('Invoice')
        verbose_name_plural = _('Invoices')
        ordering = ['-invoice_date', '-created_at']
    
    def __str__(self):
        return f"Invoice #{self.invoice_number} - {self.patient.get_full_name()} - {self.total_amount}"
    
    def save(self, *args, **kwargs):
        # Generate invoice number if not provided
        if not self.invoice_number:
            year = timezone.now().year
            month = timezone.now().month
            last_invoice = Invoice.objects.filter(
                invoice_number__startswith=f"INV-{year}-{month:02d}"
            ).order_by('invoice_number').last()
            
            if last_invoice:
                last_num = int(last_invoice.invoice_number.split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.invoice_number = f"INV-{year}-{month:02d}-{new_num:04d}"
        
        # Calculate totals
        self.balance_due = self.total_amount - self.amount_paid
        
        # Update status based on payment
        if self.amount_paid == 0:
            self.status = 'sent' if self.status != 'draft' else 'draft'
        elif self.amount_paid >= self.total_amount:
            self.status = 'paid'
            self.payment_date = timezone.now()
        elif self.amount_paid > 0:
            self.status = 'partial'
        
        # Check if overdue
        if self.status not in ['paid', 'cancelled'] and self.due_date < timezone.now().date():
            self.status = 'overdue'
        
        super().save(*args, **kwargs)
    
    @property
    def is_overdue(self):
        """Check if invoice is overdue"""
        return self.status == 'overdue'
    
    @property
    def payment_percentage(self):
        """Calculate payment percentage"""
        if self.total_amount > 0:
            return (self.amount_paid / self.total_amount) * 100
        return 0
    
    @property
    def days_overdue(self):
        """Calculate days overdue"""
        if self.is_overdue:
            return (timezone.now().date() - self.due_date).days
        return 0

class InvoiceItem(models.Model):
    """
    Line items for invoices
    """
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    
    # Item description
    description = models.CharField(_('description'), max_length=200)
    
    # Medical reference (optional)
    medicine = models.ForeignKey('inventory.Medicine', on_delete=models.SET_NULL, null=True, blank=True)
    service_type = models.CharField(_('service type'), max_length=100, blank=True)
    
    # Quantity and pricing
    quantity = models.DecimalField(_('quantity'), max_digits=10, decimal_places=2, default=1)
    unit_price = models.DecimalField(_('unit price'), max_digits=10, decimal_places=2, default=0)
    tax_rate = models.DecimalField(_('tax rate (%)'), max_digits=5, decimal_places=2, default=0)
    discount = models.DecimalField(_('discount'), max_digits=10, decimal_places=2, default=0)
    
    # Calculated fields
    item_total = models.DecimalField(_('item total'), max_digits=12, decimal_places=2, default=0)
    
    # Additional information
    notes = models.TextField(_('notes'), blank=True)
    
    class Meta:
        verbose_name = _('Invoice Item')
        verbose_name_plural = _('Invoice Items')
        ordering = ['id']
    
    def __str__(self):
        return f"{self.description} - {self.quantity} x {self.unit_price}"
    
    def save(self, *args, **kwargs):
        # Calculate item total
        subtotal = self.quantity * self.unit_price
        tax_amount = subtotal * (self.tax_rate / 100)
        self.item_total = subtotal + tax_amount - self.discount
        
        super().save(*args, **kwargs)
        
        # Update invoice totals
        self.update_invoice_totals()
    
    def update_invoice_totals(self):
        """Update parent invoice totals"""
        invoice = self.invoice
        
        # Calculate totals from all items
        subtotal = sum(item.quantity * item.unit_price for item in invoice.items.all())
        tax_amount = sum((item.quantity * item.unit_price) * (item.tax_rate / 100) for item in invoice.items.all())
        discount_amount = sum(item.discount for item in invoice.items.all())
        
        invoice.subtotal = subtotal
        invoice.tax_amount = tax_amount
        invoice.discount_amount = discount_amount
        invoice.total_amount = subtotal + tax_amount - discount_amount
        invoice.save()

class Payment(models.Model):
    """
    Payment records for invoices
    """
    PAYMENT_STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    )
    
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    payment_date = models.DateTimeField(_('payment date'), default=timezone.now)
    amount = models.DecimalField(_('amount'), max_digits=12, decimal_places=2)
    
    # Payment details
    payment_method = models.CharField(_('payment method'), max_length=20, choices=Invoice.PAYMENT_METHOD_CHOICES)
    payment_reference = models.CharField(_('payment reference'), max_length=100, blank=True)
    transaction_id = models.CharField(_('transaction ID'), max_length=100, blank=True)
    
    # Status
    status = models.CharField(_('status'), max_length=20, choices=PAYMENT_STATUS_CHOICES, default='completed')
    
    # Notes
    notes = models.TextField(_('notes'), blank=True)
    
    # Record keeping
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, related_name='recorded_payments')
    
    class Meta:
        verbose_name = _('Payment')
        verbose_name_plural = _('Payments')
        ordering = ['-payment_date']
    
    def __str__(self):
        return f"Payment #{self.id} - {self.amount} for Invoice #{self.invoice.invoice_number}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        # Update invoice payment status
        invoice = self.invoice
        
        if self.status == 'completed':
            # Add to invoice amount paid
            invoice.amount_paid += self.amount
            invoice.save()
        elif self.status == 'refunded':
            # Subtract from invoice amount paid
            invoice.amount_paid -= self.amount
            invoice.save()

class ServiceCharge(models.Model):
    """
    Standard service charges for various hospital services
    """
    SERVICE_TYPE_CHOICES = (
        ('consultation', 'Consultation'),
        ('procedure', 'Medical Procedure'),
        ('test', 'Diagnostic Test'),
        ('room', 'Room Charge'),
        ('medicine', 'Medicine'),
        ('equipment', 'Equipment Usage'),
        ('other', 'Other'),
    )
    
    name = models.CharField(_('service name'), max_length=200)
    service_type = models.CharField(_('service type'), max_length=20, choices=SERVICE_TYPE_CHOICES)
    code = models.CharField(_('service code'), max_length=50, unique=True)
    
    # Pricing
    standard_price = models.DecimalField(_('standard price'), max_digits=10, decimal_places=2)
    tax_rate = models.DecimalField(_('tax rate (%)'), max_digits=5, decimal_places=2, default=0)
    
    # Description
    description = models.TextField(_('description'), blank=True)
    
    # Status
    is_active = models.BooleanField(_('active'), default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Service Charge')
        verbose_name_plural = _('Service Charges')
        ordering = ['service_type', 'name']
    
    def __str__(self):
        return f"{self.name} - {self.standard_price}"