from django.contrib import admin
from .models import Product   # ✅ correct

admin.site.register(Product)
