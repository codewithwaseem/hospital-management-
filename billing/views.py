from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal
import json

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from io import BytesIO

from .models import Invoice, InvoiceItem, Payment, ServiceCharge
from .forms import InvoiceForm, InvoiceItemForm, PaymentForm, ServiceChargeForm

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def billing_dashboard(request):
    """Billing dashboard"""
    # Today's statistics
    today = date.today()
    
    today_invoices = Invoice.objects.filter(invoice_date=today)
    today_total = today_invoices.aggregate(total=Sum('total_amount'))['total'] or 0
    today_paid = today_invoices.filter(status='paid').aggregate(total=Sum('amount_paid'))['total'] or 0
    
    # Overall statistics
    total_invoices = Invoice.objects.count()
    total_revenue = Invoice.objects.aggregate(total=Sum('total_amount'))['total'] or 0
    total_paid = Invoice.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_due = total_revenue - total_paid
    
    # Invoice status distribution
    status_distribution = Invoice.objects.values('status').annotate(
        count=Count('id'),
        amount=Sum('total_amount')
    ).order_by('status')
    
    # Recent invoices
    recent_invoices = Invoice.objects.select_related('patient').order_by('-created_at')[:10]
    
    # Overdue invoices
    overdue_invoices = Invoice.objects.filter(
        status='overdue'
    ).select_related('patient').order_by('due_date')[:5]
    
    # Monthly revenue trend (last 6 months)
    from django.db.models.functions import TruncMonth
    six_months_ago = timezone.now() - timedelta(days=180)
    monthly_revenue = Invoice.objects.filter(
        created_at__gte=six_months_ago
    ).annotate(
        month=TruncMonth('invoice_date')
    ).values('month').annotate(
        revenue=Sum('total_amount'),
        paid=Sum('amount_paid')
    ).order_by('month')
    
    context = {
        'today_total': today_total,
        'today_paid': today_paid,
        'total_invoices': total_invoices,
        'total_revenue': total_revenue,
        'total_paid': total_paid,
        'total_due': total_due,
        'status_distribution': status_distribution,
        'recent_invoices': recent_invoices,
        'overdue_invoices': overdue_invoices,
        'monthly_revenue': monthly_revenue,
        'title': 'Billing Dashboard'
    }
    return render(request, 'billing/dashboard.html', context)

@login_required
def invoice_list(request):
    """List invoices based on user role"""
    user = request.user
    
    if user.is_superadmin or user.is_staff:
        invoices = Invoice.objects.select_related('patient').all()
    elif user.is_patient:
        invoices = Invoice.objects.filter(patient=user).select_related('patient')
    elif user.is_doctor:
        # Doctors can see invoices for their patients
        patient_ids = user.doctor_appointments.values_list('patient', flat=True).distinct()
        invoices = Invoice.objects.filter(patient_id__in=patient_ids).select_related('patient')
    else:
        invoices = Invoice.objects.none()
    
    # Filters
    status_filter = request.GET.get('status')
    if status_filter:
        invoices = invoices.filter(status=status_filter)
    
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    if date_from:
        invoices = invoices.filter(invoice_date__gte=date_from)
    if date_to:
        invoices = invoices.filter(invoice_date__lte=date_to)
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        invoices = invoices.filter(
            Q(invoice_number__icontains=search_query) |
            Q(patient__first_name__icontains=search_query) |
            Q(patient__last_name__icontains=search_query) |
            Q(patient__email__icontains=search_query)
        )
    
    context = {
        'invoices': invoices,
        'status_filter': status_filter,
        'date_from': date_from,
        'date_to': date_to,
        'search_query': search_query,
        'title': 'Invoices'
    }
    return render(request, 'billing/invoice_list.html', context)

@login_required
def invoice_detail(request, invoice_id):
    """View invoice details"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    # Check permissions
    user = request.user
    if not (user.is_superadmin or user.is_staff or invoice.patient == user):
        messages.error(request, 'You do not have permission to view this invoice.')
        return redirect('invoice_list')
    
    # Get invoice items
    items = invoice.items.select_related('medicine').all()
    
    # Get payments
    payments = invoice.payments.all()
    
    context = {
        'invoice': invoice,
        'items': items,
        'payments': payments,
        'can_edit': user.is_superadmin or user.is_staff,
        'title': f'Invoice #{invoice.invoice_number}'
    }
    return render(request, 'billing/invoice_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def invoice_create(request):
    """Create new invoice"""
    if request.method == 'POST':
        form = InvoiceForm(request.POST)
        if form.is_valid():
            invoice = form.save(commit=False)
            invoice.created_by = request.user
            invoice.save()
            
            messages.success(request, f'Invoice #{invoice.invoice_number} created successfully!')
            return redirect('invoice_detail', invoice_id=invoice.id)
    else:
        form = InvoiceForm()
    
    context = {
        'form': form,
        'title': 'Create New Invoice'
    }
    return render(request, 'billing/invoice_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def invoice_edit(request, invoice_id):
    """Edit existing invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if request.method == 'POST':
        form = InvoiceForm(request.POST, instance=invoice)
        if form.is_valid():
            form.save()
            messages.success(request, f'Invoice #{invoice.invoice_number} updated successfully!')
            return redirect('invoice_detail', invoice_id=invoice.id)
    else:
        form = InvoiceForm(instance=invoice)
    
    context = {
        'form': form,
        'invoice': invoice,
        'title': f'Edit Invoice #{invoice.invoice_number}'
    }
    return render(request, 'billing/invoice_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def invoice_add_item(request, invoice_id):
    """Add item to invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if request.method == 'POST':
        form = InvoiceItemForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.invoice = invoice
            item.save()
            
            messages.success(request, 'Item added to invoice successfully!')
            return redirect('invoice_detail', invoice_id=invoice.id)
    else:
        form = InvoiceItemForm()
    
    context = {
        'form': form,
        'invoice': invoice,
        'title': f'Add Item to Invoice #{invoice.invoice_number}'
    }
    return render(request, 'billing/invoice_item_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def invoice_record_payment(request, invoice_id):
    """Record payment for invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    if request.method == 'POST':
        form = PaymentForm(request.POST)
        if form.is_valid():
            payment = form.save(commit=False)
            payment.invoice = invoice
            payment.created_by = request.user
            payment.save()
            
            messages.success(request, f'Payment of {payment.amount} recorded successfully!')
            return redirect('invoice_detail', invoice_id=invoice.id)
    else:
        form = PaymentForm()
    
    context = {
        'form': form,
        'invoice': invoice,
        'title': f'Record Payment for Invoice #{invoice.invoice_number}'
    }
    return render(request, 'billing/payment_form.html', context)

@login_required
def invoice_pdf(request, invoice_id):
    """Generate PDF for invoice"""
    invoice = get_object_or_404(Invoice, id=invoice_id)
    
    # Check permissions
    user = request.user
    if not (user.is_superadmin or user.is_staff or invoice.patient == user):
        messages.error(request, 'You do not have permission to view this invoice.')
        return redirect('invoice_list')
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=1  # Center aligned
    )
    
    # Content
    content = []
    
    # Hospital Header
    content.append(Paragraph("Sehat Clinic Hospital", title_style))
    content.append(Paragraph("Karachi, Pakistan", styles['Normal']))
    content.append(Paragraph("Phone: (021) 3456-7890 | Email: info@sehatclinic.com", styles['Normal']))
    content.append(Spacer(1, 20))
    
    # Invoice Title
    content.append(Paragraph(f"INVOICE #{invoice.invoice_number}", styles['Heading2']))
    content.append(Spacer(1, 10))
    
    # Invoice Details
    invoice_details = [
        ['Invoice Date:', invoice.invoice_date.strftime('%d %b, %Y')],
        ['Due Date:', invoice.due_date.strftime('%d %b, %Y')],
        ['Status:', invoice.get_status_display()],
        ['Payment Method:', invoice.get_payment_method_display() if invoice.payment_method else 'N/A'],
    ]
    
    invoice_table = Table(invoice_details, colWidths=[2*inch, 3*inch])
    invoice_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    content.append(invoice_table)
    content.append(Spacer(1, 20))
    
    # Patient Information
    content.append(Paragraph("Bill To:", styles['Heading3']))
    patient_details = [
        ['Patient:', invoice.patient.get_full_name()],
        ['Email:', invoice.patient.email],
        ['Phone:', invoice.patient.phone],
    ]
    
    patient_table = Table(patient_details, colWidths=[1*inch, 4*inch])
    patient_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    content.append(patient_table)
    content.append(Spacer(1, 30))
    
    # Invoice Items
    content.append(Paragraph("Invoice Items:", styles['Heading3']))
    
    items_data = [['Description', 'Quantity', 'Unit Price', 'Tax', 'Discount', 'Total']]
    
    for item in invoice.items.all():
        items_data.append([
            item.description,
            str(item.quantity),
            f"PKR {item.unit_price:.2f}",
            f"{item.tax_rate}%",
            f"PKR {item.discount:.2f}",
            f"PKR {item.item_total:.2f}"
        ])
    
    items_table = Table(items_data, colWidths=[2.5*inch, 0.7*inch, 1*inch, 0.5*inch, 1*inch, 1*inch])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    content.append(items_table)
    content.append(Spacer(1, 30))
    
    # Invoice Summary
    summary_data = [
        ['Subtotal:', f"PKR {invoice.subtotal:.2f}"],
        ['Tax:', f"PKR {invoice.tax_amount:.2f}"],
        ['Discount:', f"PKR {invoice.discount_amount:.2f}"],
        ['Total Amount:', f"PKR {invoice.total_amount:.2f}"],
        ['Amount Paid:', f"PKR {invoice.amount_paid:.2f}"],
        ['Balance Due:', f"PKR {invoice.balance_due:.2f}"],
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 3), (1, 3), 'Helvetica-Bold'),
        ('FONTNAME', (0, 5), (1, 5), 'Helvetica-Bold'),
        ('LINEABOVE', (0, 3), (1, 3), 1, colors.black),
        ('LINEABOVE', (0, 5), (1, 5), 2, colors.black),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))
    
    content.append(summary_table)
    content.append(Spacer(1, 30))
    
    # Notes
    if invoice.notes:
        content.append(Paragraph("Notes:", styles['Heading3']))
        content.append(Paragraph(invoice.notes, styles['Normal']))
        content.append(Spacer(1, 20))
    
    # Terms and Conditions
    if invoice.terms_and_conditions:
        content.append(Paragraph("Terms and Conditions:", styles['Heading3']))
        content.append(Paragraph(invoice.terms_and_conditions, styles['Normal']))
    
    # Build PDF
    doc.build(content)
    
    # Get PDF value
    pdf = buffer.getvalue()
    buffer.close()
    
    # Create HTTP response
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{invoice.invoice_number}.pdf"'
    response.write(pdf)
    
    return response

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def service_charges(request):
    """Manage service charges"""
    services = ServiceCharge.objects.all()
    
    # Filter by type
    type_filter = request.GET.get('type')
    if type_filter:
        services = services.filter(service_type=type_filter)
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        services = services.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    context = {
        'services': services,
        'type_filter': type_filter,
        'search_query': search_query,
        'title': 'Service Charges'
    }
    return render(request, 'billing/service_charges.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def service_charge_add(request):
    """Add new service charge"""
    if request.method == 'POST':
        form = ServiceChargeForm(request.POST)
        if form.is_valid():
            service = form.save()
            messages.success(request, f'Service charge "{service.name}" added successfully!')
            return redirect('service_charges')
    else:
        form = ServiceChargeForm()
    
    context = {
        'form': form,
        'title': 'Add Service Charge'
    }
    return render(request, 'billing/service_charge_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def reports(request):
    """Billing reports"""
    # Date range
    date_from = request.GET.get('date_from', (date.today() - timedelta(days=30)).isoformat())
    date_to = request.GET.get('date_to', date.today().isoformat())
    
    # Filter invoices by date range
    invoices = Invoice.objects.filter(
        invoice_date__range=[date_from, date_to]
    )
    
    # Summary statistics
    summary = invoices.aggregate(
        total_invoices=Count('id'),
        total_amount=Sum('total_amount'),
        total_paid=Sum('amount_paid'),
        total_due=Sum('balance_due'),
        avg_invoice=Avg('total_amount')
    )
    
    # Status breakdown
    status_breakdown = invoices.values('status').annotate(
        count=Count('id'),
        amount=Sum('total_amount')
    ).order_by('status')
    
    # Payment method breakdown
    payment_breakdown = invoices.exclude(payment_method='').values('payment_method').annotate(
        count=Count('id'),
        amount=Sum('total_amount')
    ).order_by('payment_method')
    
    # Daily revenue
    daily_revenue = invoices.values('invoice_date').annotate(
        revenue=Sum('total_amount'),
        paid=Sum('amount_paid')
    ).order_by('invoice_date')
    
    # Top patients by spending
    top_patients = invoices.values(
        'patient__first_name', 'patient__last_name', 'patient__id'
    ).annotate(
        total_spent=Sum('total_amount'),
        invoice_count=Count('id')
    ).order_by('-total_spent')[:10]
    
    context = {
        'date_from': date_from,
        'date_to': date_to,
        'summary': summary,
        'status_breakdown': status_breakdown,
        'payment_breakdown': payment_breakdown,
        'daily_revenue': daily_revenue,
        'top_patients': top_patients,
        'title': 'Billing Reports'
    }
    return render(request, 'billing/reports.html', context)

# API endpoints
@login_required
def api_invoice_stats(request):
    """API endpoint for invoice statistics"""
    user = request.user
    
    if user.is_superadmin or user.is_staff:
        # Overall statistics
        total_invoices = Invoice.objects.count()
        total_revenue = Invoice.objects.aggregate(total=Sum('total_amount'))['total'] or 0
        total_paid = Invoice.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
        total_due = total_revenue - total_paid
        
        # Today's statistics
        today = date.today()
        today_invoices = Invoice.objects.filter(invoice_date=today)
        today_total = today_invoices.aggregate(total=Sum('total_amount'))['total'] or 0
        today_paid = today_invoices.filter(status='paid').aggregate(total=Sum('amount_paid'))['total'] or 0
        
        # Overdue invoices
        overdue_count = Invoice.objects.filter(status='overdue').count()
        overdue_amount = Invoice.objects.filter(status='overdue').aggregate(total=Sum('balance_due'))['total'] or 0
        
    elif user.is_patient:
        # Patient-specific statistics
        invoices = Invoice.objects.filter(patient=user)
        total_invoices = invoices.count()
        total_revenue = invoices.aggregate(total=Sum('total_amount'))['total'] or 0
        total_paid = invoices.aggregate(total=Sum('amount_paid'))['total'] or 0
        total_due = total_revenue - total_paid
        
        today_total = 0
        today_paid = 0
        overdue_count = invoices.filter(status='overdue').count()
        overdue_amount = invoices.filter(status='overdue').aggregate(total=Sum('balance_due'))['total'] or 0
    
    else:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    return JsonResponse({
        'total_invoices': total_invoices,
        'total_revenue': float(total_revenue),
        'total_paid': float(total_paid),
        'total_due': float(total_due),
        'today_total': float(today_total),
        'today_paid': float(today_paid),
        'overdue_count': overdue_count,
        'overdue_amount': float(overdue_amount),
    })

@login_required
def api_service_search(request):
    """API endpoint for service search"""
    query = request.GET.get('q', '')
    
    if query:
        services = ServiceCharge.objects.filter(
            Q(name__icontains=query) |
            Q(code__icontains=query) |
            Q(description__icontains=query)
        ).filter(is_active=True)[:10]
        
        results = []
        for service in services:
            results.append({
                'id': service.id,
                'name': service.name,
                'code': service.code,
                'type': service.get_service_type_display(),
                'price': str(service.standard_price),
                'tax_rate': str(service.tax_rate),
                'description': service.description,
            })
    else:
        results = []
    
    return JsonResponse({'results': results})