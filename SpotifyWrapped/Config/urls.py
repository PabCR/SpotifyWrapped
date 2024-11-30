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
import SpotifyWrapped.wrapped.views as wrapped_views
import SpotifyWrapped.Config.views as config_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('contact/', config_views.contact_developers, name='contact'),
    path('', config_views.home, name='home'),
    path('logout/', wrapped_views.logout_view, name='logout'),
    path('previous_wrap/', wrapped_views.previous_wrap, name='previous_wrap'),
    path('delete_account/', wrapped_views.delete_account, name='delete_account'),
    path('prelogin', wrapped_views.prelogin, name='prelogin'),  # Shows the pre-login screen
    path('', wrapped_views.home, name='home'),  # Set home page as default
    path('login/', wrapped_views.login_view, name='login'),
    path('callback/', wrapped_views.callback_view, name='callback'),
    path('logout/', wrapped_views.logout_view, name='logout'),
    path('profile/', wrapped_views.profile, name='profile'),
]
