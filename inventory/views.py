from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q,Sum,F
from django.shortcuts import get_object_or_404,redirect,render
from .forms import CategoryForm,ProductForm,StockTransactionForm
from .models import Category,Product,StockTransaction
@login_required
def dashboard(request):
    products=Product.objects.all(); low=products.filter(status='ACTIVE',quantity__lte=F('reorder_level'))
    return render(request,'inventory/dashboard.html',{'product_count':products.count(),'category_count':Category.objects.count(),'low_stock_count':low.count(),'total_units':products.aggregate(x=Sum('quantity'))['x'] or 0,'inventory_value':sum((p.stock_value for p in products),0),'low_stock':low[:10],'recent_transactions':StockTransaction.objects.select_related('product','performed_by')[:10]})
@login_required
def product_list(request):
    q=request.GET.get('q',''); qs=Product.objects.select_related('category')
    if q: qs=qs.filter(Q(name__icontains=q)|Q(sku__icontains=q)|Q(supplier__icontains=q))
    return render(request,'inventory/product_list.html',{'products':qs,'q':q})
@login_required
def product_create(request):
    f=ProductForm(request.POST or None)
    if f.is_valid(): p=f.save(); messages.success(request,f'Product saved. Automatic SKU: {p.sku}'); return redirect('product_list')
    return render(request,'inventory/form.html',{'form':f,'title':'Add Product','back_url':'product_list'})
@login_required
def product_update(request,pk):
    p=get_object_or_404(Product,pk=pk); f=ProductForm(request.POST or None,instance=p)
    if f.is_valid(): f.save(); messages.success(request,'Product updated.'); return redirect('product_list')
    return render(request,'inventory/form.html',{'form':f,'title':'Edit Product','back_url':'product_list'})
@login_required
def product_delete(request,pk):
    p=get_object_or_404(Product,pk=pk)
    if request.method=='POST': p.delete(); messages.success(request,'Product deleted.'); return redirect('product_list')
    return render(request,'inventory/confirm_delete.html',{'object':p,'type':'product'})
@login_required
def category_list(request): return render(request,'inventory/category_list.html',{'categories':Category.objects.all()})
@login_required
def category_create(request):
    f=CategoryForm(request.POST or None)
    if f.is_valid(): f.save(); messages.success(request,'Category added.'); return redirect('category_list')
    return render(request,'inventory/form.html',{'form':f,'title':'Add Category','back_url':'category_list'})
@login_required
def category_update(request,pk):
    c=get_object_or_404(Category,pk=pk); f=CategoryForm(request.POST or None,instance=c)
    if f.is_valid(): f.save(); messages.success(request,'Category updated.'); return redirect('category_list')
    return render(request,'inventory/form.html',{'form':f,'title':'Edit Category','back_url':'category_list'})
@login_required
def category_delete(request,pk):
    c=get_object_or_404(Category,pk=pk)
    if request.method=='POST':
        try: c.delete(); messages.success(request,'Category deleted.')
        except: messages.error(request,'Category is in use by a product.')
        return redirect('category_list')
    return render(request,'inventory/confirm_delete.html',{'object':c,'type':'category'})
@login_required
def transaction_list(request): return render(request,'inventory/transaction_list.html',{'transactions':StockTransaction.objects.select_related('product','performed_by')})
@login_required
def transaction_create(request):
    f=StockTransactionForm(request.POST or None)
    if f.is_valid():
        with transaction.atomic():
            tx=f.save(commit=False); p=Product.objects.select_for_update().get(pk=tx.product_id); prev=p.quantity
            new=prev+tx.quantity if tx.transaction_type=='IN' else prev-tx.quantity if tx.transaction_type=='OUT' else tx.quantity
            if new<0: f.add_error('quantity','Stock cannot be negative.'); return render(request,'inventory/form.html',{'form':f,'title':'Record Stock Transaction','back_url':'transaction_list'})
            p.quantity=new; p.save(); tx.previous_quantity=prev; tx.new_quantity=new; tx.performed_by=request.user; tx.save()
        if p.is_low_stock: messages.warning(request,f'LOW STOCK: {p.name} has {p.quantity} left (reorder level {p.reorder_level}).')
        else: messages.success(request,f'Updated automatically: {p.name} {prev} → {new}.')
        return redirect('transaction_list')
    return render(request,'inventory/form.html',{'form':f,'title':'Record Stock Transaction','back_url':'transaction_list'})
