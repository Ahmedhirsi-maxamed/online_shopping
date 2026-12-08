from django.contrib import admin
from django.urls import path
from myapp import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),

    path('add-to-cart/<int:product_id>/',
         views.add_to_cart, name='add_to_cart'),

    path('cart/', views.cart, name='cart'),
    path(
    'remove-from-cart/<int:product_id>/',
    views.remove_from_cart,
    name='remove_from_cart'),

    path('checkout/', views.checkout, name='checkout'),
    path(
    'order-success/',
    views.order_success,
    name='order_success'),
    path(
    'update-cart/<int:product_id>/',
    views.update_cart,
    name='update_cart'),
    path(
    'order-history/',
    views.order_history,
    name='order_history'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path(
    'dashboard/',
    views.customer_dashboard,
    name='dashboard'
),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)