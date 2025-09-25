from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import authenticate,login as auth_login,logout as auth_logout
from .models import *
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
import stripe
import os
from django.core.paginator import Paginator
from decouple import config
from django.db.models.signals import post_save
from django.contrib.auth.models import User
from django.dispatch import receiver

import requests  



# Create your views here.

def home(request):
    return render(request,'home.html')
    
def register(request):
    if request.method=='POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        role = request.POST.get('role')
        User = MyUser.objects.create_user(username=username,password=password,role=role)
        print(request.method)
        return redirect('home')
    print(request.method)
    return render(request,'register.html')

def admin_dashboard(request):
    return render(request,'admin_dashboard.html')
    

def customer_dashboard(request):
    products = Product.objects.all()
    paginator = Paginator(products, 8)  # Show 8 products per page

    page_number = request.GET.get('page')  # Get the page number from the query string
    products = paginator.get_page(page_number) 
    return render(request,'customer_dashboard.html',{'products': products })


def login(request):
    if request.method=="POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        print(username)
        user = authenticate(request,username=username,password=password)
        print(user)
        if user is not None:
            auth_login(request,user)
            if user.role == "admin":
                return redirect("admin_dashboard")
            elif user.role == "dealer":
                return redirect("dealer_dashboard")
            else:
                return redirect("customer_dashboard")

            return redirect('home')

    return render(request,'login.html')

def logout(request):
    auth_logout(request)
    return redirect('login')

def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product,defaults={'quantity': 1})
    if not created:
        cart_item.quantity += 1
    cart_item.save()
    return redirect('customer_dashboard')

def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    print("HI")

    if request.method == "POST":
        action = request.POST.get("action")
        print("action")
        quantity = request.POST.get("quantity")
        print(quantity)
        
        if action == "increase":
            print("increase")
            print(item.quantity)
            item.quantity += 1
            item.product.stock -= 1
            item.save()
        elif action == "decrease":
            item.quantity -= 1
            item.product.stock += 1
            item.save()
        elif action == "remove":
            item.delete()
        return redirect('cart')
        if item.quantity <= 0:
            item.delete()
        else:
            item.save()
            print(item.product.stock)
            
    return redirect('cart')

def cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = CartItem.objects.filter(cart=cart)
    total = sum(item.total_price() for item in cart_items)
    return render(request, 'cart.html', {'cart_items': cart_items, 'total': total})

def place_order(request):
    cart = Cart.objects.get(user=request.user)
    order = Order.objects.create(user=request.user)

    
    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )
        total = sum(item.total_price() for item in cart.items.all())

    order.total_price = total
    order.save()
    cart.items.all().delete()  # empty the cart

    return redirect("order", order_id=order.id)


def order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    order_items = order.items.all()   # use related_name
    subtotal = sum(item.total_price() for item in order_items)
    return render(request, "order.html", {
        "order": order,
        "order_items": order_items,
        "subtotal": subtotal
    })

stripe.api_key = config("STRIPE_SECRET_KEY")
def payment_checkout(request):
    cart = get_object_or_404(Cart, user=request.user)
    grand_total = sum(item.total_price() for item in cart.items.all())  # total in ₹

    # Stripe needs amount in paise
    amount_in_paise = int(round(grand_total * 100))

    

    # Create Checkout Session
    session = stripe.checkout.Session.create(
        payment_method_types=['card'],
        line_items=[{
            'price_data': {
                'currency': 'inr',
                'unit_amount': amount_in_paise,
                'product_data': {
                    'name': 'Order Payment',
                },
            },
            'quantity': 1,
        }],
        mode='payment',
        metadata={
            "user_id": request.user.id,
        },
        success_url=request.build_absolute_uri('/place_order/'),
        cancel_url=request.build_absolute_uri('/cancel/'),
    )

    return redirect(session.url)

def prev_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-id').prefetch_related("items__product")
    print(orders)
    return render(request, "prev_orders.html", {"orders": orders},)

@login_required
def profile(request):
    profile_obj, created = Profile.objects.get_or_create(user=request.user)
    context = {
        'profile': profile_obj
    }
    return render(request, 'profile.html', context)

@login_required
def edit_profile(request):
    profile_obj, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # Update profile fields
        profile_obj.email = request.POST.get('email')
        profile_obj.phone = request.POST.get('phone')
        profile_obj.address = request.POST.get('address')
        
        # Handle profile picture upload
        if 'profile_pic' in request.FILES:
            profile_obj.profile_pic = request.FILES['profile_pic']
            
        profile_obj.save()
        
        return redirect('profile')
        
    return render(request, 'edit_profile.html', {'profile': profile_obj})

@login_required
def dealer_dashboard(request):
    return render(request, 'dealer_dashboard.html')

@login_required
def view_products(request):
    products = Product.objects.filter(dealer=request.user)
    return render(request, 'view_products.html', {'products': products})

@login_required
def add_products(request):
    if request.method == "POST":
        name = request.POST.get('name')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        product_image = request.FILES.get('product_image')

        Product.objects.create(
            name=name,
            price=price,
            stock=stock,
            product_image=product_image,
            dealer=request.user
        )
        return redirect('view_products')

    return render(request, 'add_products.html')

@login_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, dealer=request.user)

    if request.method == "POST":
        product.name = request.POST.get('name')
        product.price = request.POST.get('price')
        product.stock = request.POST.get('stock')
        if 'product_image' in request.FILES:
            product.product_image = request.FILES['product_image']
        product.save()
        return redirect('view_products')

    return render(request, 'edit_product.html', {'product': product})

@login_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, dealer=request.user)
    if request.method == "POST":
        product.delete()
        return redirect('view_products')
    return render(request, 'confirm_delete.html', {'product': product})

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()


