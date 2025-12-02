from django.shortcuts import render, get_object_or_404, redirect
from .models import Supplier, SupplierEvaluation, Product
from django.db.models import Avg, Count
from django.http import HttpResponseBadRequest
from django import forms
# removed login_required so dashboard is public

class SupplierEvaluationForm(forms.ModelForm):
    class Meta:
        model = SupplierEvaluation
        fields = ['rating', 'notes']
        widgets = {
            'rating': forms.NumberInput(attrs={'step': '0.1', 'min': '0.0', 'max': '5.0', 'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control', 'placeholder': 'Add evaluation notes...'}),
        }


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        # add contact_person and address fields
        fields = ['name', 'contact', 'contact_person', 'address']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Supplier name', 'required': True}),
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contact (email/phone)'}),
            'contact_person': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contact person (optional)'}),
            'address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control', 'placeholder': 'Address (optional)'}),
        }

# demo landing view removed — unused in current URL configuration

def supplier_list(request):
    # ensure a few demo suppliers exist for first use
    if Supplier.objects.count() == 0:
        Supplier.objects.bulk_create([
            Supplier(name='Acme Supplies Ltd'),
            Supplier(name='Global Parts Co'),
            Supplier(name='Prime Distributors'),
        ])

    suppliers = Supplier.objects.all().order_by('name')

    # If form is posted, decide whether it's a supplier create or an evaluation
    supplier_form = SupplierForm()
    eval_form = SupplierEvaluationForm()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create_supplier':
            supplier_form = SupplierForm(request.POST)
            if supplier_form.is_valid():
                supplier_form.save()
                return redirect('supplier-list')
        elif action == 'evaluate':
            sid = request.POST.get('supplier_id')
            supplier = get_object_or_404(Supplier, pk=sid)
            eval_form = SupplierEvaluationForm(request.POST)
            if eval_form.is_valid():
                evaluation = eval_form.save(commit=False)
                evaluation.supplier = supplier
                evaluation.save()
                return redirect('supplier-list')
        else:
            return HttpResponseBadRequest('Unknown action')

    context = {
        'suppliers': suppliers,
        'form': eval_form,
        'supplier_form': supplier_form,
    }
    return render(request, 'supplier_evaluation.html', context)

def supplier_detail(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    evaluations = supplier.evaluations.order_by('-created_at')
    return render(request, 'supplier_detail.html', {'supplier': supplier, 'evaluations': evaluations})


def supplier_edit(request, pk):
    supplier = get_object_or_404(Supplier, pk=pk)
    if request.method == 'POST':
        form = SupplierForm(request.POST, instance=supplier)
        if form.is_valid():
            form.save()
            return redirect('supplier-list')
    else:
        form = SupplierForm(instance=supplier)

    return render(request, 'supplier_edit.html', {'form': form, 'supplier': supplier})


def supplier_delete(request, pk):
    # Use POST (e.g., a small confirmation form or JS) to delete
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')

    supplier = get_object_or_404(Supplier, pk=pk)
    supplier.delete()
    return redirect('supplier-list')
 


def stockm_dashboard(request):
    """Render the stock monitoring dashboard (placeholders for now)."""
    # support simple product creation via POST: action=create_product
    class _ProductForm(forms.ModelForm):
        class Meta:
            model = Product
            fields = ['name', 'current_stock', 'reorder_level']

    product_form = _ProductForm()

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'create_product':
            product_form = _ProductForm(request.POST)
            if product_form.is_valid():
                product_form.save()
                return redirect('stockm-dashboard')
        else:
            return HttpResponseBadRequest('Unknown action')

    products = Product.objects.all().order_by('name')

    # low-stock suggested products: current_stock <= 20% of reorder_level
    low_stock_threshold = 0.2
    low_stock_products = [p for p in products if p.is_low_stock(low_stock_threshold)]

    context = {
        # surface current low-stock items as alerts so templates can use either name
        'alerts': low_stock_products,
        'low_stock_products': low_stock_products,
        'products': products,
        'product_form': product_form,
        'threshold_percent': int(low_stock_threshold * 100),
    }
    return render(request, 'stockm_dashboard.html', context)


def notifications(request):
    """Show recent supplier evaluation notifications.

    Each notification is a plain message like: "Acme Supplies Ltd got a 4.5/5.0".
    """
    # support optional filter: ?filter=unread|read|all (default all)
    f = request.GET.get('filter', 'all')
    if f == 'unread':
        recent_qs = SupplierEvaluation.objects.filter(read=False).select_related('supplier').order_by('-created_at')
    elif f == 'read':
        recent_qs = SupplierEvaluation.objects.filter(read=True).select_related('supplier').order_by('-created_at')
    else:
        # default 'all' — show unread items first, then newest
        recent_qs = SupplierEvaluation.objects.select_related('supplier').order_by('read', '-created_at')

    recent = list(recent_qs[:200])

    notifications = [
        {
            'id': ev.pk,
            'supplier_id': ev.supplier.pk,
            'supplier_name': ev.supplier.name,
            'rating': ev.rating,
            'notes': ev.notes,
            'created_at': ev.created_at,
            'read': getattr(ev, 'read', False),
        }
        for ev in recent
    ]

    return render(request, 'notifications.html', {'notifications': notifications})


def mark_notification_read(request, pk):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')
    ev = get_object_or_404(SupplierEvaluation, pk=pk)
    ev.read = True
    ev.save()
    # preserve filter param if present
    return redirect(request.META.get('HTTP_REFERER', '/notifications/'))


def mark_notification_unread(request, pk):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')
    ev = get_object_or_404(SupplierEvaluation, pk=pk)
    ev.read = False
    ev.save()
    return redirect(request.META.get('HTTP_REFERER', '/notifications/'))


def mark_all_notifications_read(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')
    SupplierEvaluation.objects.filter(read=False).update(read=True)
    return redirect(request.META.get('HTTP_REFERER', '/notifications/'))


def procurements(request):
    """Show simple supplier performance metrics for procurement reporting.

    For each supplier we compute average rating (1 decimal) and evaluation count.
    """
    suppliers = Supplier.objects.all().annotate(
        evaluation_count=Count('evaluations'),
        average_rating=Avg('evaluations__rating')
    ).order_by('-average_rating')

    # format average as 1 decimal or show None -> 'N/A'
    results = []
    for s in suppliers:
        avg = s.average_rating
        results.append({
            'id': s.pk,
            'name': s.name,
            'contact': s.contact,
            'contact_person': s.contact_person,
            'address': s.address,
            'average_rating': round(float(avg), 1) if avg is not None else None,
            'evaluation_count': s.evaluation_count,
        })

    return render(request, 'procurements.html', {'suppliers': results})


