from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name=models.CharField(max_length=100,unique=True)
    description=models.TextField(blank=True)
    class Meta: ordering=['name']; verbose_name_plural='Categories'
    def __str__(self): return self.name

class Product(models.Model):
    STATUS_CHOICES=[('ACTIVE','Active'),('INACTIVE','Inactive')]
    name=models.CharField(max_length=150)
    sku=models.CharField(max_length=50,unique=True,blank=True)
    category=models.ForeignKey(Category,on_delete=models.PROTECT,related_name='products')
    quantity=models.PositiveIntegerField(default=0)
    reorder_level=models.PositiveIntegerField(default=5)
    unit_price=models.DecimalField(max_digits=10,decimal_places=2)
    supplier=models.CharField(max_length=150,blank=True)
    status=models.CharField(max_length=10,choices=STATUS_CHOICES,default='ACTIVE')
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    @property
    def stock_value(self): return self.quantity*self.unit_price
    @property
    def is_low_stock(self): return self.status=='ACTIVE' and self.quantity<=self.reorder_level
    def save(self,*args,**kwargs):
        if not self.sku:
            base=''.join(c for c in self.name.upper() if c.isalnum())[:8] or 'ITEM'
            n=1
            while Product.objects.filter(sku=f'{base}-{n:03d}').exclude(pk=self.pk).exists(): n+=1
            self.sku=f'{base}-{n:03d}'
        super().save(*args,**kwargs)
    def __str__(self): return f'{self.name} ({self.sku})'

class StockTransaction(models.Model):
    TYPE_CHOICES=[('IN','Stock In'),('OUT','Stock Out'),('ADJUSTMENT','Adjustment')]
    product=models.ForeignKey(Product,on_delete=models.CASCADE,related_name='transactions')
    transaction_type=models.CharField(max_length=12,choices=TYPE_CHOICES)
    quantity=models.PositiveIntegerField()
    previous_quantity=models.PositiveIntegerField(default=0)
    new_quantity=models.PositiveIntegerField(default=0)
    notes=models.CharField(max_length=255,blank=True)
    performed_by=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=['-created_at']
    def __str__(self): return f'{self.product.name} - {self.transaction_type} - {self.quantity}'
