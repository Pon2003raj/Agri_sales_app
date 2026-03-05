from django.urls import path
from . import views

urlpatterns = [
    path('', views.admin_login, name='admin_login'),
    path("dashboard/", views.admin_dashboard, name="admin_dashboard"),

    path('products/', views.manage_products, name='admin_products'),
    path('orders/', views.manage_orders, name='manage_orders'),
    path('users/', views.manage_users, name='manage_users'),

    path('logout/', views.admin_logout, name='admin_logout'),
    path('products/add/', views.add_product, name='add_product'),
    path('products/edit/<int:id>/', views.edit_product, name='edit_product'),
    path('products/delete/<int:id>/', views.delete_product, name='delete_product'),


    path('categories/', views.manage_categories, name='admin_categories'),
    path('categories/add/', views.add_category, name='add_category'),
     path("categories/delete/<int:id>/", views.delete_category, name="delete_category"),
     path("users/delete/<int:id>/", views.delete_user, name="delete_user"),
     path('order-history/', views.order_history, name='order_history'),
]