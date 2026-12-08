from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout
from django.contrib import messages
from django.db import transaction
from django.contrib.auth.decorators import login_required

from .models import Product, Category, Order, OrderItem


# HOME
def home(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    return render(request, 'home.html', {
        'products': products,
        'categories': categories,
    })


# ADD TO CART
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        cart = request.session.get('cart', {})
        product_id = str(product_id)

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            return redirect('home')

        if quantity < 1:
            return redirect('home')

        current_quantity = cart.get(product_id, 0)

        if current_quantity + quantity > product.stock:
            messages.error(request, 'Stock kuma filna!')
            return redirect('home')

        cart[product_id] = current_quantity + quantity
        request.session['cart'] = cart

    return redirect('home')


# CART
def cart(request):
    cart_data = request.session.get('cart', {})

    products = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=product_id)

        subtotal = product.price * quantity
        total += subtotal

        products.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    return render(request, 'cart.html', {
        'products': products,
        'total': total,
    })


# REMOVE FROM CART
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    product_id = str(product_id)

    cart.pop(product_id, None)

    request.session['cart'] = cart

    return redirect('cart')


# UPDATE CART
def update_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        cart = request.session.get('cart', {})
        product_id = str(product_id)

        try:
            quantity = int(request.POST.get('quantity', 1))
        except (ValueError, TypeError):
            return redirect('cart')

        if quantity <= 0:
            cart.pop(product_id, None)

        elif quantity <= product.stock:
            cart[product_id] = quantity

        else:
            messages.error(request, 'Stock kuma filna!')

        request.session['cart'] = cart

    return redirect('cart')


# CHECKOUT
def checkout(request):
    cart_data = request.session.get('cart', {})

    if not cart_data:
        return redirect('cart')

    total = 0
    products = []

    for product_id, quantity in cart_data.items():
        product = get_object_or_404(Product, id=product_id)

        products.append((product, quantity))
        total += product.price * quantity

    if request.method == 'POST':

        full_name = request.POST.get('full_name')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        if not full_name or not phone or not address:
            return render(request, 'checkout.html', {
                'total': total,
                'error': 'Fadlan buuxi dhammaan xogta.'
            })

        with transaction.atomic():

            locked_products = []

            for product, quantity in products:
                product = Product.objects.select_for_update().get(
                    id=product.id
                )

                if quantity > product.stock:
                    return render(request, 'checkout.html', {
                        'total': total,
                        'error': f'{product.name} stock kuma filna!'
                    })

                locked_products.append((product, quantity))

                order = Order.objects.create(
                   user=request.user if request.user.is_authenticated else None,
                   full_name=full_name,
                   phone=phone,
                   address=address,
                   total_price=total
            )

            for product, quantity in locked_products:

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )

                product.stock -= quantity
                product.save()

        request.session['cart'] = {}

        return redirect('order_success')

    return render(request, 'checkout.html', {
        'total': total
    })


# ORDER SUCCESS
def order_success(request):
    return render(request, 'order_success.html')


# REGISTER
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account-ka waa la sameeyay!')
            return redirect('home')
        else:
            messages.error(request, 'Fadlan sax xogta khaldan.')

    else:
        form = UserCreationForm()

    return render(request, 'register.html', {
        'form': form
    })


# LOGIN
def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')

        messages.error(request, 'Username ama password waa khalad.')

    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {
        'form': form
    })


# LOGOUT
def user_logout(request):
    logout(request)
    return redirect('home')

# ORDER HISTORY
@login_required
def order_history(request):
    orders = Order.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(request, 'order_history.html', {
        'orders': orders
    })

def customer_dashboard(request):

    phone = request.GET.get('phone', '').strip()

    orders = Order.objects.none()

    if phone:
        orders = Order.objects.filter(
            phone=phone
        ).order_by('-created_at')

    return render(request, 'dashboard.html', {
        'orders': orders,
        'phone': phone,
        'total_orders': orders.count(),
        'pending_orders': orders.filter(status='Pending').count(),
        'processing_orders': orders.filter(status='Processing').count(),
        'delivered_orders': orders.filter(status='Delivered').count(),
    })       