from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [
    path('prelogin', views.prelogin, name='prelogin'),  # Shows the pre-login screen
    path('', views.home, name='home'),  # Set home page as default
    path('login/', views.login_view, name='login'),
    path('callback/', views.callback_view, name='callback'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('previous_wrap/', views.previous_wrap, name='previous_wrap'),
    path('delete_account/', views.delete_account, name='delete_account'),
    path('contact/', views.contact, name='contact'),  
]

