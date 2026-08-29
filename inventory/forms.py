from django import forms
from .models import Category,Product,StockTransaction
class CategoryForm(forms.ModelForm):
    class Meta: model=Category; fields=['name','description']
class ProductForm(forms.ModelForm):
    class Meta: model=Product; fields=['name','category','quantity','reorder_level','unit_price','supplier','status']
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs); self.fields['quantity'].help_text='Initial quantity. Future changes should use Stock Transactions.'
class StockTransactionForm(forms.ModelForm):
    class Meta: model=StockTransaction; fields=['product','transaction_type','quantity','notes']
    def clean(self):
        d=super().clean(); p=d.get('product'); typ=d.get('transaction_type'); q=d.get('quantity')
        if p and typ=='OUT' and q and q>p.quantity: raise forms.ValidationError(f'Insufficient stock. Available: {p.quantity}.')
        return d
