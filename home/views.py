from django.shortcuts import render, redirect, get_object_or_404
from .models import Product, Order, OrderItem, Review, Farmer, Payment
from django.db.models import Avg
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from .forms import ProductForm

# API
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authtoken.models import Token
from .serializer import ProductSerializer


# 🏠 HOME
def home(request):
    return render(request, 'home.html')


# 🛍️ PRODUCT LIST + SEARCH
def product_list(request):
    query = request.GET.get('q')

    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()

    return render(request, 'product_list.html', {'products': products})


# 🛒 CART
def cart(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for key, value in cart.items():
        item_total = value['price'] * value['quantity']
        total += item_total

        items.append({
            'id': key,
            'name': value['name'],
            'price': value['price'],
            'quantity': value['quantity'],
            'image': value['image'],
            'item_total': item_total
        })

    return render(request, 'cart.html', {'items': items, 'total': total})


# ➕ ADD TO CART
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': 1,
            'image': product.image.url if product.image else None
        }

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')



def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart')



def increase_qty(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1

    request.session['cart'] = cart
    return redirect('cart')



def decrease_qty(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] -= 1

        if cart[str(product_id)]['quantity'] <= 0:
            del cart[str(product_id)]

    request.session['cart'] = cart
    return redirect('cart')



def checkout(request):
    cart = request.session.get('cart', {})
    items = []
    total = 0

    for value in cart.values():
        item_total = value['price'] * value['quantity']
        total += item_total

        items.append({
            'name': value['name'],
            'price': value['price'],
            'quantity': value['quantity'],
            'item_total': item_total
        })

    return render(request, 'checkout.html', {'items': items, 'total': total})



def place_order(request):
    if not request.user.is_authenticated:
        return redirect('login')

    cart = request.session.get('cart', {})
    if not cart:
        return redirect('cart')

    total = 0
    order = Order.objects.create(user=request.user)

    for key, value in cart.items():
        item_total = value['price'] * value['quantity']
        total += item_total

        OrderItem.objects.create(
            order=order,
            product_id=int(key),
            product_name=value['name'],
            price=value['price'],
            quantity=value['quantity']
        )

    order.total_amount = total
    order.save()

    request.session['cart'] = {}
    return redirect('payment', order_id=order.id)



def orders(request):
    if not request.user.is_authenticated:
        return redirect('login')

    user_orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders.html', {'orders': user_orders})



def register(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        confirm = request.POST.get('confirm_password')

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(username=username, password=password)

       
        Farmer.objects.create(user=user)

        
        Token.objects.create(user=user)

        messages.success(request, "Account created successfully")
        return redirect('login')

    return render(request, 'register.html')



def user_login(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            Farmer.objects.get_or_create(user=user)

            return redirect('farmer_dashboard')
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')

    return render(request, 'login.html')



@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    items = []
    for item in OrderItem.objects.filter(order=order):
        items.append({
            'product_name': item.product_name,
            'quantity': item.quantity,
            'price': item.price,
            'total': item.price * item.quantity,
            'image': item.product.image.url if item.product and item.product.image else None,
        })

    return render(request, 'order_detail.html', {'order': order, 'items': items})



def product_detail(request, product_id):
    product = get_object_or_404(
        Product.objects.annotate(avg_rating=Avg('review__rating')),
        id=product_id
    )

    reviews = Review.objects.filter(product=product)

    if request.method == "POST" and request.user.is_authenticated:
        Review.objects.create(
            user=request.user,
            product=product,
            rating=request.POST.get('rating'),
            comment=request.POST.get('comment')
        )
        return redirect('product_detail', product_id=product.id)

    return render(request, 'product_detail.html', {
        'product': product,
        'reviews': reviews
    })



@login_required
def farmer_dashboard(request):
    farmer, _ = Farmer.objects.get_or_create(user=request.user)

    products = Product.objects.filter(farmer=farmer)

    context = {
        'farmer': farmer,
        'products': products,
        'total_products': products.count(),
        'avg_rating': Review.objects.filter(product__farmer=farmer).aggregate(Avg('rating'))['rating__avg'],
        'total_reviews': Review.objects.filter(product__farmer=farmer).count(),
        'total_orders': OrderItem.objects.filter(product__farmer=farmer).count(),
    }

    return render(request, 'farmer_dashboard.html', context)


@login_required
def add_product(request):
    farmer, _ = Farmer.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.farmer = farmer
            product.save()
            return redirect('farmer_dashboard')
    else:
        form = ProductForm()

    return render(request, 'add_product.html', {'form': form})



@login_required
def edit_product(request, product_id):
    farmer, _ = Farmer.objects.get_or_create(user=request.user)

    product = get_object_or_404(Product, id=product_id, farmer=farmer)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('farmer_dashboard')
    else:
        form = ProductForm(instance=product)

    return render(request, 'edit_product.html', {'form': form})



@login_required
def delete_product(request, product_id):
    farmer, _ = Farmer.objects.get_or_create(user=request.user)
    product = get_object_or_404(Product, id=product_id, farmer=farmer)
    product.delete()
    return redirect('farmer_dashboard')



@login_required
def add_review(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        Review.objects.create(
            user=request.user,
            product=product,
            rating=request.POST.get('rating'),
            comment=request.POST.get('comment')
        )

    return redirect('product_detail', product_id=product.id)



@login_required
def payment(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if request.method == "POST":
        Payment.objects.create(
            order=order,
            payment_method=request.POST.get('payment_method'),
            payment_status='Completed'
        )

        order.payment_status = 'Completed'
        order.save()

        return redirect('orders')

    return render(request, 'payment.html', {'order': order})


# ================= API =================

@api_view(['GET'])
def api_products(request):
    products = Product.objects.all()
    return Response(ProductSerializer(products, many=True).data)


@api_view(['GET'])
def api_product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return Response(ProductSerializer(product).data)


@api_view(['POST'])
def api_login(request):
    user = authenticate(
        username=request.data.get('username'),
        password=request.data.get('password')
    )

    if user:
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key})

    return Response({'error': 'Invalid credentials'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def api_secure(request):
    return Response({
        "message": f"Hello {request.user.username}"
    })

@api_view(['POST'])
def user_logout(request):
    logout(request)
    return Response({"message": "Logged out successfully"})