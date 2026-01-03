from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count, Q, F, ExpressionWrapper, DecimalField
from django.http import JsonResponse
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal
import json

from .models import Medicine, MedicineTransaction, Equipment, Supplier, MedicineCategory
from .forms import MedicineForm, MedicineTransactionForm, EquipmentForm, SupplierForm

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def inventory_dashboard(request):
    """Inventory management dashboard"""
    # Medicine statistics
    total_medicines = Medicine.objects.count()
    low_stock_medicines = Medicine.objects.filter(quantity__lte=F('reorder_level')).count()
    expired_medicines = Medicine.objects.filter(expiry_date__lt=timezone.now().date()).count()
    
    # Calculate total inventory value
    inventory_value = Medicine.objects.aggregate(
        total_value=Sum(F('quantity') * F('unit_price'))
    )['total_value'] or Decimal('0')
    
    # Equipment statistics
    total_equipment = Equipment.objects.count()
    available_equipment = Equipment.objects.filter(status='available').count()
    maintenance_equipment = Equipment.objects.filter(status='maintenance').count()
    
    # Recent transactions
    recent_transactions = MedicineTransaction.objects.select_related('medicine', 'patient').order_by('-created_at')[:10]
    
    # Low stock alert
    low_stock_items = Medicine.objects.filter(quantity__lte=F('reorder_level')).order_by('quantity')[:5]
    
    # Expiring soon (within 30 days)
    thirty_days_later = timezone.now().date() + timedelta(days=30)
    expiring_soon = Medicine.objects.filter(
        expiry_date__range=[timezone.now().date(), thirty_days_later]
    ).order_by('expiry_date')[:5]
    
    context = {
        'total_medicines': total_medicines,
        'low_stock_medicines': low_stock_medicines,
        'expired_medicines': expired_medicines,
        'inventory_value': inventory_value,
        'total_equipment': total_equipment,
        'available_equipment': available_equipment,
        'maintenance_equipment': maintenance_equipment,
        'recent_transactions': recent_transactions,
        'low_stock_items': low_stock_items,
        'expiring_soon': expiring_soon,
        'title': 'Inventory Dashboard'
    }
    return render(request, 'inventory/dashboard.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def medicine_list(request):
    """List all medicines"""
    medicines = Medicine.objects.select_related('category').all()
    
    # Filtering
    category_filter = request.GET.get('category')
    if category_filter:
        medicines = medicines.filter(category_id=category_filter)
    
    stock_filter = request.GET.get('stock')
    if stock_filter == 'low':
        medicines = medicines.filter(quantity__lte=F('reorder_level'))
    elif stock_filter == 'expired':
        medicines = medicines.filter(expiry_date__lt=timezone.now().date())
    elif stock_filter == 'expiring':
        thirty_days_later = timezone.now().date() + timedelta(days=30)
        medicines = medicines.filter(expiry_date__range=[timezone.now().date(), thirty_days_later])
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        medicines = medicines.filter(
            Q(name__icontains=search_query) |
            Q(generic_name__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(batch_number__icontains=search_query)
        )
    
    # Get categories for filter dropdown
    categories = MedicineCategory.objects.all()
    
    context = {
        'medicines': medicines,
        'categories': categories,
        'search_query': search_query,
        'category_filter': category_filter,
        'stock_filter': stock_filter,
        'title': 'Medicine List'
    }
    return render(request, 'inventory/medicine_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def medicine_detail(request, medicine_id):
    """View medicine details and transactions"""
    medicine = get_object_or_404(Medicine, id=medicine_id)
    
    # Get recent transactions
    transactions = medicine.transactions.select_related('patient', 'doctor', 'appointment').order_by('-created_at')[:20]
    
    # Transaction statistics
    stock_in_total = medicine.transactions.filter(transaction_type='stock_in').aggregate(
        total=Sum('quantity')
    )['total'] or 0
    
    stock_out_total = medicine.transactions.filter(transaction_type='stock_out').aggregate(
        total=Sum('quantity')
    )['total'] or 0
    
    context = {
        'medicine': medicine,
        'transactions': transactions,
        'stock_in_total': stock_in_total,
        'stock_out_total': stock_out_total,
        'title': f'Medicine: {medicine.name}'
    }
    return render(request, 'inventory/medicine_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def medicine_add(request):
    """Add new medicine"""
    if request.method == 'POST':
        form = MedicineForm(request.POST)
        if form.is_valid():
            medicine = form.save(commit=False)
            medicine.created_by = request.user
            medicine.save()
            
            messages.success(request, f'Medicine "{medicine.name}" added successfully!')
            return redirect('medicine_detail', medicine_id=medicine.id)
    else:
        form = MedicineForm()
    
    context = {
        'form': form,
        'title': 'Add New Medicine'
    }
    return render(request, 'inventory/medicine_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def medicine_edit(request, medicine_id):
    """Edit existing medicine"""
    medicine = get_object_or_404(Medicine, id=medicine_id)
    
    if request.method == 'POST':
        form = MedicineForm(request.POST, instance=medicine)
        if form.is_valid():
            form.save()
            messages.success(request, f'Medicine "{medicine.name}" updated successfully!')
            return redirect('medicine_detail', medicine_id=medicine.id)
    else:
        form = MedicineForm(instance=medicine)
    
    context = {
        'form': form,
        'medicine': medicine,
        'title': f'Edit Medicine: {medicine.name}'
    }
    return render(request, 'inventory/medicine_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def stock_transaction(request):
    """Add stock transaction (in/out)"""
    if request.method == 'POST':
        form = MedicineTransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.created_by = request.user
            
            # Validate stock availability for stock out
            if transaction.transaction_type == 'stock_out':
                if transaction.medicine.quantity < abs(transaction.quantity):
                    messages.error(request, 'Insufficient stock available!')
                    return redirect('stock_transaction')
            
            transaction.save()
            
            messages.success(request, 
                f'Stock {transaction.get_transaction_type_display()} recorded successfully!'
            )
            return redirect('medicine_detail', medicine_id=transaction.medicine.id)
    else:
        form = MedicineTransactionForm()
    
    context = {
        'form': form,
        'title': 'Stock Transaction'
    }
    return render(request, 'inventory/stock_transaction.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def equipment_list(request):
    """List all equipment"""
    equipment_list = Equipment.objects.all()
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter:
        equipment_list = equipment_list.filter(status=status_filter)
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        equipment_list = equipment_list.filter(
            Q(name__icontains=search_query) |
            Q(equipment_id__icontains=search_query) |
            Q(manufacturer__icontains=search_query) |
            Q(model__icontains=search_query)
        )
    
    # Maintenance required
    maintenance_filter = request.GET.get('maintenance')
    if maintenance_filter == 'required':
        equipment_list = equipment_list.filter(
            Q(next_maintenance_date__lte=timezone.now().date()) |
            Q(status='maintenance')
        )
    
    context = {
        'equipment_list': equipment_list,
        'search_query': search_query,
        'status_filter': status_filter,
        'maintenance_filter': maintenance_filter,
        'title': 'Equipment List'
    }
    return render(request, 'inventory/equipment_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin or u.is_staff)
def equipment_detail(request, equipment_id):
    """View equipment details"""
    equipment = get_object_or_404(Equipment, id=equipment_id)
    
    context = {
        'equipment': equipment,
        'title': f'Equipment: {equipment.name}'
    }
    return render(request, 'inventory/equipment_detail.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def supplier_list(request):
    """List all suppliers"""
    suppliers = Supplier.objects.all()
    
    # Search
    search_query = request.GET.get('search', '')
    if search_query:
        suppliers = suppliers.filter(
            Q(name__icontains=search_query) |
            Q(contact_person__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(phone__icontains=search_query)
        )
    
    # Filter by type
    type_filter = request.GET.get('type')
    if type_filter == 'medicine':
        suppliers = suppliers.filter(supplies_medicines=True)
    elif type_filter == 'equipment':
        suppliers = suppliers.filter(supplies_equipment=True)
    
    context = {
        'suppliers': suppliers,
        'search_query': search_query,
        'type_filter': type_filter,
        'title': 'Supplier List'
    }
    return render(request, 'inventory/supplier_list.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def supplier_add(request):
    """Add new supplier"""
    if request.method == 'POST':
        form = SupplierForm(request.POST)
        if form.is_valid():
            supplier = form.save()
            messages.success(request, f'Supplier "{supplier.name}" added successfully!')
            return redirect('supplier_list')
    else:
        form = SupplierForm()
    
    context = {
        'form': form,
        'title': 'Add New Supplier'
    }
    return render(request, 'inventory/supplier_form.html', context)

@login_required
@user_passes_test(lambda u: u.is_superadmin)
def reports(request):
    """Inventory reports"""
    # Daily transactions report
    today = timezone.now().date()
    today_transactions = MedicineTransaction.objects.filter(
        created_at__date=today
    ).select_related('medicine')
    
    # Monthly summary
    from django.db.models.functions import TruncMonth
    monthly_summary = MedicineTransaction.objects.annotate(
        month=TruncMonth('created_at')
    ).values('month', 'transaction_type').annotate(
        total_quantity=Sum('quantity'),
        total_value=Sum('total_price')
    ).order_by('-month')
    
    # Low stock report
    low_stock_report = Medicine.objects.filter(
        quantity__lte=F('reorder_level')
    ).order_by('quantity')
    
    # Expiry report
    expiry_report = Medicine.objects.filter(
        expiry_date__isnull=False
    ).order_by('expiry_date')
    
    # Expiring soon (next 30 days)
    thirty_days_later = today + timedelta(days=30)
    expiring_soon = expiry_report.filter(expiry_date__range=[today, thirty_days_later])
    
    # Equipment maintenance report
    maintenance_report = Equipment.objects.filter(
        Q(status='maintenance') |
        Q(next_maintenance_date__lte=today + timedelta(days=7))
    ).order_by('next_maintenance_date')
    
    context = {
        'today_transactions': today_transactions,
        'monthly_summary': monthly_summary,
        'low_stock_report': low_stock_report,
        'expiry_report': expiry_report,
        'expiring_soon': expiring_soon,
        'maintenance_report': maintenance_report,
        'title': 'Inventory Reports'
    }
    return render(request, 'inventory/reports.html', context)

# API endpoints
@login_required
def api_medicine_search(request):
    """API endpoint for medicine search (autocomplete)"""
    query = request.GET.get('q', '')
    
    if query:
        medicines = Medicine.objects.filter(
            Q(name__icontains=query) |
            Q(generic_name__icontains=query) |
            Q(brand__icontains=query)
        ).filter(is_active=True, quantity__gt=0)[:10]
        
        results = []
        for medicine in medicines:
            results.append({
                'id': medicine.id,
                'name': medicine.name,
                'generic_name': medicine.generic_name,
                'brand': medicine.brand,
                'quantity': medicine.quantity,
                'unit': medicine.unit,
                'unit_price': str(medicine.unit_price),
                'selling_price': str(medicine.selling_price),
            })
    else:
        results = []
    
    return JsonResponse({'results': results})

@login_required
def api_stock_levels(request):
    """API endpoint for stock level data"""
    # Low stock items
    low_stock = Medicine.objects.filter(quantity__lte=F('reorder_level')).values(
        'name', 'quantity', 'reorder_level'
    )[:10]
    
    # Stock value by category
    from django.db.models import Sum
    category_value = Medicine.objects.values('category__name').annotate(
        total_value=Sum(F('quantity') * F('unit_price'))
    ).filter(category__isnull=False)
    
    # Monthly stock movements
    from django.db.models.functions import TruncMonth
    monthly_movements = MedicineTransaction.objects.annotate(
        month=TruncMonth('created_at')
    ).values('month').annotate(
        stock_in=Sum('quantity', filter=Q(transaction_type='stock_in')),
        stock_out=Sum('quantity', filter=Q(transaction_type='stock_out'))
    ).order_by('-month')[:6]
    
    return JsonResponse({
        'low_stock': list(low_stock),
        'category_value': list(category_value),
        'monthly_movements': list(monthly_movements),
    })