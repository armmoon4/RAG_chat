from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('signup/', views.SignupAPI.as_view(), name='signup'),
    path('login/', views.LoginAPI.as_view(), name='login'),
    path('profile/', views.UserProfileAPI.as_view(), name='user_profile'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]
