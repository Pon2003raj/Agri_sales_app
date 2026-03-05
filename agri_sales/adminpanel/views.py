from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum
from products.models import Product, Category
from orders.models import Order
# ---------------- ADMIN LOGIN ----------------
def admin_login(request):

    if request.user.is_authenticated and request.user.is_staff:
        return redirect('admin_dashboard')

    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            return redirect('admin_dashboard')
        else:
            messages.error(request, "Invalid Admin Credentials")

    return render(request, 'adminpanel/login.html')


# ---------------- DASHBOARD ----------------
from django.shortcuts import render
from django.db.models import Sum
from orders.models import Order
from products.models import Product
from django.contrib.auth.models import User


def admin_dashboard(request):

    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    total_users = User.objects.count()

    # ✅ IMPORTANT: Only Paid Orders Revenue
    revenue_data = Order.objects.filter(status="Paid").aggregate(
        total=Sum('total_price')
    )

    total_revenue = revenue_data['total'] or 0

    recent_orders = Order.objects.all().order_by('-created_at')[:5]

    return render(request, 'adminpanel/dashboard.html', {
        'total_products': total_products,
        'total_orders': total_orders,
        'total_users': total_users,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders
    })

    return render(request, 'adminpanel/dashboard.html', context)


# ---------------- PRODUCTS ----------------
def manage_products(request):
    products = Product.objects.all().order_by('-id')
    return render(request, 'adminpanel/manage_products.html', {'products': products})


from products.models import Product, Category

def add_product(request):

    categories = Category.objects.all()   # 🔥 ADD THIS LINE

    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        description = request.POST.get("description")
        category_id = request.POST.get("category")
        image = request.FILES.get("image")

        category = Category.objects.get(id=category_id)

        Product.objects.create(
            name=name,
            price=price,
            description=description,
            category=category,
            image=image
        )

        return redirect("admin_products")

    return render(request, "adminpanel/add_product.html", {
        "categories": categories   # now defined ✅
    })

def edit_product(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == "POST":
        product.name = request.POST['name']
        product.price = request.POST['price']
        product.description = request.POST.get('description')

        if request.FILES.get('image'):
            product.image = request.FILES['image']

        product.save()
        return redirect('admin_products')

    return render(request, 'adminpanel/edit_product.html', {'product': product})


def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    return redirect('admin_products')


# ---------------- CATEGORIES ----------------
def manage_categories(request):
    categories = Category.objects.all()
    return render(request, "adminpanel/manage_categories.html", {"categories": categories})


def add_category(request):
    if request.method == "POST":
        name = request.POST.get("name")
        Category.objects.create(name=name)
        return redirect('admin_categories')

    return render(request, "adminpanel/add_category.html")


def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    category.delete()
    return redirect("admin_categories")


# ---------------- USERS ----------------
def manage_users(request):
    users = User.objects.all().order_by('-id')
    return render(request, 'adminpanel/manage_users.html', {'users': users})


def delete_user(request, id):
    user = get_object_or_404(User, id=id)

    # Superuser delete ஆகக்கூடாது
    if not user.is_superuser:
        user.delete()

    return redirect("admin_users")


# ---------------- LOGOUT ----------------
def admin_logout(request):
    logout(request)
    return redirect('admin_login')

def manage_orders(request):
    from .models import Order
    orders = Order.objects.all().order_by('-id')
    return render(request, 'adminpanel/manage_orders.html', {'orders': orders})
@login_required
def order_history(request):

    if not request.user.is_staff:
        return redirect('admin_login')

    orders = Order.objects.select_related('user', 'product').order_by('-id')

    total_orders = orders.count()
    total_revenue = orders.aggregate(total=Sum('total_price'))['total'] or 0

    context = {
        'orders': orders,
        'total_orders': total_orders,
        'total_revenue': total_revenue
    }

    return render(request, 'adminpanel/order_history.html', context)