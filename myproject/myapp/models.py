from django.db import models
from django.contrib.auth.models import AbstractUser


class MyUser(AbstractUser):
    role = models.CharField(max_length=20, choices=[('admin', 'Admin'), ('dealer', 'Dealer'), ('user', 'User')])
    
class Profile(models.Model):
    user = models.OneToOneField(MyUser, on_delete=models.CASCADE)
    profile_pic = models.ImageField(
        upload_to='profile_pics/', 
        null=True, 
        blank=True,
        default='profile_pics/default.png'
    )
    email = models.EmailField(null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    phone = models.CharField(max_length=15, null=True, blank=True)
    

class Product(models.Model):
    product_image = models.ImageField(upload_to='product_image/', null=True, blank=True)
    name = models.CharField(unique=True,max_length=100,null=True)
    price = models.DecimalField(null=True,max_digits=10, decimal_places=2)
    stock = models.IntegerField(null=True)
    dealer = models.ForeignKey(MyUser, on_delete=models.CASCADE, related_name="products",null=True)


class Cart(models.Model):
    user = models.OneToOneField(MyUser, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    
class CartItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)  
     
    def total_price(self):
        return self.quantity * self.product.price


class Order(models.Model):
    user = models.ForeignKey(MyUser, on_delete=models.CASCADE)
    total_price = models.DecimalField(null=True,max_digits=10, decimal_places=2)
    
class OrderItem(models.Model):
    order = models.ForeignKey("Order", on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    def total_price(self):
        return self.price * self.quantity
