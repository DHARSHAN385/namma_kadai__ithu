from rest_framework import serializers
from .models import User, Category, Product, Order, Review, Notification, Cart
from django.contrib.auth import authenticate

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'phone', 'address', 'date_joined']
        read_only_fields = ['date_joined']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'icon', 'image', 'product_count', 'created_at']

class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer()
    
    class Meta:
        model = Product
        fields = ['id', 'name', 'category', 'price', 'original_price', 'discount', 
                 'rating', 'reviews_count', 'image', 'images', 'description', 
                 'in_stock', 'tags', 'is_trending', 'created_at']

class OrderSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    
    class Meta:
        model = Order
        fields = ['id', 'user', 'items', 'total', 'status', 'address', 'phone', 
                 'payment_method', 'created_at', 'updated_at']

class ReviewSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    product = ProductSerializer()
    order = OrderSerializer()
    
    class Meta:
        model = Review
        fields = ['id', 'user', 'product', 'order', 'rating', 'comment', 'created_at']
    rating = serializers.IntegerField()
    comment = serializers.CharField()
    created_at = serializers.DateTimeField()

class NotificationSerializer(serializers.ModelSerializer):
    user = UserSerializer()
    
    class Meta:
        model = Notification
        fields = ['id', 'user', 'title', 'message', 'read', 'created_at']

class CartSerializer(serializers.Serializer):
    id = serializers.CharField()
    user = UserSerializer()
    items = serializers.ListField()
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()

# Authentication Serializers
class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'first_name', 'last_name', 'phone']

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()