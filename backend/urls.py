"""
URL configuration for backend project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Authentication endpoints
    path('api/auth/', include('apps.authentication.urls')),
    
    # Chat endpoints
    path('api/', include('apps.chat.urls')),
]
