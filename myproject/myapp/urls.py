from django.urls import path
from .views import *
urlpatterns = [
    path('',home,name='home'),
    path('register/',register,name='register'),
    path('login/',login,name='login'),
    path('logout/',logout,name='logout'),
    path('admin_dashboard/',admin_dashboard,name='admin_dashboard'),
    path('customer/',customer_dashboard,name='customer_dashboard'),
    path('cart/',cart,name='cart'),
    path('add-to-cart/<int:product_id>/', add_to_cart, name='add_to_cart'),
    path('update-cart/<int:item_id>/', update_cart, name='update_cart'),
    path('place_order/', place_order, name='place_order'),
    path('order/<int:order_id>/', order, name='order'),
    path('payment_checkout/', payment_checkout, name='payment_checkout'),
    path('prev_orders/', prev_orders, name='prev_orders'),
    path('profile/', profile, name='profile'),
    path('edit_profile/', edit_profile, name='edit_profile'),
    path('dealer_dashboard/', dealer_dashboard, name='dealer_dashboard'),
    path('view_products/', view_products, name="view_products"),
    path('add_products/', add_products, name="add_products"),
    path('edit_product/<int:product_id>/', edit_product, name="edit_product"),
    path('delete_product/<int:product_id>/', delete_product, name="delete_product")

]