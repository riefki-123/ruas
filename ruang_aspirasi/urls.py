from django.contrib import admin
# Import 'include'
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Arahkan semua request ke '' (root) ke aplikasi aspirasi
    path('', include('aspirasi.urls')), 
    # Tambahkan path untuk autentikasi bawaan Django (untuk login/logout)
    path('', include('django.contrib.auth.urls')),
]