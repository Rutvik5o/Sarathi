from django.contrib import admin
from django.urls import path
from myapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # --- ADMIN PANEL ---
    path('admin/', admin.site.urls),

    # --- STATIC PAGES ---
    path('', views.home, name='home'),
    path('index.html', views.home),
    path('about', views.about, name='about'),
    path('contact', views.contact, name='contact'),
    path('blog', views.blog, name='blog'),
    path('main', views.mainpage, name='main'),
    path('program', views.program, name='program'),

    # --- REGISTRATION ---
    path('user_register', views.register_user, name='user_register'),
    path('register', views.register_shg, name='register_shg'),

    # --- LOGIN / LOGOUT ---
    path('shg_login', views.shg_login, name='shg_login'),
    path('user_login', views.user_login, name='user_login'),
    path('logoutshg', views.shg_logout, name='logoutshg'),

    # --- SHG DASHBOARD FEATURES ---
    path('shg_dashboard', views.shg_dashboard, name='shg_dashboard'),
    path('add_product', views.add_product, name='add_product'),
    path('my-products/', views.my_products, name='shg_listed_prod'),  # For the 7th Card
    path('delete-product/<int:id>/', views.delete_product, name='delete_product'),

    # --- MARKETPLACE & SHOPPING (User Side) ---
    path('marketplace', views.marketplace, name='marketplace'),
    path('product/<int:id>', views.single_product, name='single_product'),

    # --- CART ACTIONS ---
    path('insertintocart', views.insert_into_cart, name='insert_into_cart'),
    path('showcart', views.show_cart, name='show_cart'),
    path('increase/<int:id>', views.increase_cart, name='increase_cart'),
    path('decrease/<int:id>', views.decrease_cart, name='decrease_cart'),
    path('deletecartitem', views.delete_cart_item, name='delete_cart_item'),

    # --- AI API ---
    path('api/process-voice/', views.process_voice_input, name='process_voice_input'),
    path('place-order', views.place_order, name='place_order'),
    path('payment-success', views.payment_success, name='payment_success'),
    # In urls.py
    path('my-orders', views.my_orders, name='my_orders'),
    path('marketing-tool', views.marketing_list, name='marketing_list'),
    path('generate-marketing', views.generate_marketing_api, name='generate_marketing_api'),

    path('shg-orders', views.shg_orders, name='shg_orders'),
    path('train',views.showtrain,name='training'),
    path('my-earnings', views.shg_earnings, name='shg_earnings'),
    path('sahay', views.sahay_chat_page, name='sahay_chat_page'),
    path('api/sahay-message', views.sahay_chat_api, name='sahay_chat_api'),
    path('shg-collaboration/', views.shg_collaboration, name='shg_collaboration'),

    # 1. Artisan Side: Submit Form
    path('showcase-craft', views.submit_showcase, name='submit_showcase'),

    # 2. Artisan Side: Check Status (Footer Link)
    path('my-requests', views.user_requests_status, name='user_requests_status'),

    # 3. Artisan Side: Accept SHG Request
    path('accept-request/<int:req_id>/', views.accept_request, name='accept_request'),

    # 4. SHG Side: Find Members (Dashboard Menu)
    path('find-members', views.find_members, name='find_members'),

    # 5. SHG Side: Send Request
    path('send-request/<int:artisan_id>/', views.send_connect_request, name='send_connect_request'),
]


# Media URL Setup (For Images)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)