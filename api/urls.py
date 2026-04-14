from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    RegisterView, login_view, get_token_view, CategoryViewSet, ProductViewSet,
    OrderViewSet, ReviewViewSet, NotificationViewSet,
    cart_view, user_profile, create_order, create_review,
    admin_stats, update_order_status
)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'notifications', NotificationViewSet, basename='notification')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', login_view, name='login'),
    path('token/', get_token_view, name='get_token'),
    path('cart/', cart_view, name='cart'),
    path('profile/', user_profile, name='profile'),
    path('orders/create/', create_order, name='create_order'),
    path('reviews/create/', create_review, name='create_review'),
    path('admin/stats/', admin_stats, name='admin_stats'),
    path('admin/orders/<str:order_id>/status/', update_order_status, name='update_order_status'),
    path('', include(router.urls)),
]