from django.urls import path
from . import views

urlpatterns = [
    path('', views.prelogin, name='prelogin'),  # Shows the pre-login screen
    path('login/', views.login_view, name='login'),  # Redirected to login if they click login button
    path('callback/', views.callback_view, name='callback'),  # Add this line
    path('register/', views.register_view, name='register'),  # Redirected to register if they click register button
    path('home/', views.home, name='home'),  # Existing home page shown after successful login
]