"""
URL configuration for myproj project.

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

import myapp.views
from myapp import views
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home),
    path('about',views.about),
    path('mainpage',views.mainpage),
    path('pro',views.program),
    path('register',views.register),
    path('shg-registration', views.register_shg, name='register_shg'),
    path('user_register', views.register_user, name='user_register'),
    path('shg-login', views.shg_login, name='shg_login'),
    path('shg-dashboard', views.shg_dashboard, name='shg_dashboard'),
    path('add-product', views.add_product, name='add_product'),
    path('logout', views.shg_logout, name='shg_logout'),
    path('api/process-voice/', views.process_voice_input, name='process_voice'),

]

# serve images in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)