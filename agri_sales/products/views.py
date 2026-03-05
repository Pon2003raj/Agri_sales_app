import razorpay
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

from orders.models import Order
from .models import Product


# ------------------ PRODUCT LIST ------------------

def product_list(request):
    query = request.GET.get('q')

    if query:
        products = Product.objects.filter(name__icontains=query)
    else:
        products = Product.objects.all()

    return render(request, 'products/product_list.html', {
        'products': products
    })


# ------------------ PRODUCT DETAIL ------------------

@login_required(login_url='login')
def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'products/product_detail.html', {
        'product': product
    })


# ------------------ BUY PRODUCT ------------------

@login_required(login_url='login')
def buy_product(request, id):
    product = get_object_or_404(Product, id=id)

    # Create Order in DB
    order = Order.objects.create(
        user=request.user,
        product=product,
        total_price=product.price,
        status="Pending"
    )

    # Razorpay Client
    client = razorpay.Client(
        auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET)
    )

    razorpay_order = client.order.create({
        "amount": int(product.price * 100),  # amount in paise
        "currency": "INR",
        "payment_capture": 1
    })

    # Save Razorpay order id
    order.razorpay_order_id = razorpay_order["id"]
    order.save()

    return render(request, 'products/payment.html', {
        'product': product,
        'order': order,
        'razorpay_key': settings.RAZORPAY_KEY_ID
    })


# ------------------ PAYMENT SUCCESS ------------------

@csrf_exempt
def payment_success(request):
    if request.method == "POST":

        razorpay_payment_id = request.POST.get("razorpay_payment_id")
        razorpay_order_id = request.POST.get("razorpay_order_id")

        order = Order.objects.get(razorpay_order_id=razorpay_order_id)

        order.razorpay_payment_id = razorpay_payment_id
        order.status = "Paid"
        order.save()

        return render(request, 'products/payment_success.html', {
            'order': order
        })

    return redirect('product_list')


# ------------------ MY ORDERS ------------------

@login_required(login_url='login')
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-id')

    return render(request, 'products/my_orders.html', {
        'orders': orders
    })