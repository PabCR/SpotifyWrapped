"""
URL configuration for SpotifyWrapped project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('contact/', views.contact_developers, name='contact'),
    path('', views.home, name='home'),
    path('logout/', views.logout_view, name='logout'),
    path('delete_account/', views.delete_account, name='delete_account'),
    path('prelogin', views.prelogin, name='prelogin'),  # Shows the pre-login screen
    path('', views.home, name='home'),  # Set home page as default
    path('login/', views.login_view, name='login'),
    path('callback/', views.callback_view, name='callback'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('wrapped_page/', views.wrapped_page, name='wrapped_page'),
    path('save-wrapped/', views.save_wrapped, name='save_wrapped'),
    path('previous_wrap/', views.previous_wrap, name='previous_wrap'),
    path('delete_wrapped/<int:wrapped_id>/', views.delete_wrapped, name='delete_wrapped'),
    path('migrate/', views.run_migrations, name='migrate'),
]
