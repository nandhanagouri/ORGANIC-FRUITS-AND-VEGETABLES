"""
URL configuration for grocessary project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from home import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),
    path('product_list/', views.product_list, name='product_list'),
    path('add_to_cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('increase/<int:product_id>/', views.increase_qty, name='increase_qty'),
    path('decrease/<int:product_id>/', views.decrease_qty, name='decrease_qty'),
    path('checkout/', views.checkout, name='checkout'),
    path('place_order/', views.place_order, name='place_order'),
    path('orders/', views.orders, name='orders'),
    path('cart/', views.cart, name='cart'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('farmer_dashboard/', views.farmer_dashboard, name='farmer_dashboard'),
    path('farmer/add_product/', views.add_product, name='add_product'),
    path('add_review/<int:product_id>/', views.add_review, name='add_review'),
    path('payment/<int:order_id>/', views.payment, name='payment'),
    path('farmer/edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('farmer/delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('api/products/', views.api_products),
    path('api/products/<int:id>/', views.api_product_detail),
    path('api/login/', views.api_login),
    path('api/secure/', views.api_secure),
    path('api/logout/', views.user_logout),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)