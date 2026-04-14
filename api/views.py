from django.shortcuts import render
from rest_framework import viewsets, status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.utils import timezone
from .models import User, Category, Product, Order, Review, Notification, Cart
from .serializers import (
    UserSerializer, CategorySerializer, ProductSerializer,
    OrderSerializer, ReviewSerializer, NotificationSerializer,
    RegisterSerializer, LoginSerializer, CartSerializer
)
import uuid

# Authentication Views
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = authenticate(
            email=serializer.validated_data['email'],
            password=serializer.validated_data['password']
        )
        if user:
            token, created = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'user': UserSerializer(user).data
            })
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_token_view(request):
    """
    Get the current user's token (useful for social login)
    """
    token, created = Token.objects.get_or_create(user=request.user)
    return Response({
        'token': token.key,
        'user': UserSerializer(request.user).data
    })

# Model ViewSets
class CategoryViewSet(viewsets.ViewSet):
    def list(self, request):
        categories = Category.objects.all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        try:
            category = Category.objects.get(id=pk)
            serializer = CategorySerializer(category)
            return Response(serializer.data)
        except Category.DoesNotExist:
            return Response({'error': 'Category not found'}, status=status.HTTP_404_NOT_FOUND)

class ProductViewSet(viewsets.ViewSet):
    def list(self, request):
        products = Product.objects.all()

        # Filtering
        category = request.query_params.get('category', None)
        search = request.query_params.get('search', None)

        if category and category != 'All':
            products = products.filter(category__name=category)
        if search:
            products = products.filter(
                name__icontains=search
            ) | products.filter(
                description__icontains=search
            ) | products.filter(
                tags__icontains=search
            )

        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        try:
            product = Product.objects.get(id=pk)
            serializer = ProductSerializer(product)
            return Response(serializer.data)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)

class OrderViewSet(viewsets.ViewSet):
    def list(self, request):
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

        orders = Order.objects.filter(user=request.user.id)
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)

    def retrieve(self, request, pk=None):
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            order = Order.objects.get(id=pk, user=request.user.id)
            serializer = OrderSerializer(order)
            return Response(serializer.data)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)

class ReviewViewSet(viewsets.ViewSet):
    def list(self, request):
        reviews = Review.objects.all()
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

class NotificationViewSet(viewsets.ViewSet):
    def list(self, request):
        if not request.user.is_authenticated:
            return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

        notifications = Notification.objects.filter(user=request.user.id)
        serializer = NotificationSerializer(notifications, many=True)
        return Response(serializer.data)

# Cart Management
@api_view(['GET', 'POST', 'PUT', 'DELETE'])
def cart_view(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

    cart, created = Cart.objects.get_or_create(user=request.user.id, defaults={'items': []})

    if request.method == 'GET':
        return Response({'items': cart.items, 'count': len(cart.items)})

    elif request.method in ['POST', 'PUT']:
        cart.items = request.data.get('items', [])
        cart.updated_at = timezone.now()
        cart.save()
        return Response({'items': cart.items, 'count': len(cart.items)})

    elif request.method == 'DELETE':
        cart.items = []
        cart.updated_at = timezone.now()
        cart.save()
        return Response({'items': [], 'count': 0})

# User Profile
@api_view(['GET', 'PUT'])
def user_profile(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Order Management
@api_view(['POST'])
def create_order(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        order_data = request.data
        order = Order(
            id=str(uuid.uuid4())[:8],
            user=request.user.id,
            items=order_data['items'],
            total=order_data['total'],
            address=order_data['address'],
            phone=order_data['phone'],
            payment_method=order_data['paymentMethod']
        )
        order.save()

        # Create notification
        notification = Notification(
            user=request.user.id,
            title='Order Placed',
            message=f'Your order #{order.id} has been placed successfully!'
        )
        notification.save()

        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def create_review(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required'}, status=status.HTTP_401_UNAUTHORIZED)

    try:
        review_data = request.data
        review = Review(
            user=request.user.id,
            product=review_data['productId'],
            order=review_data['orderId'],
            rating=review_data['rating'],
            comment=review_data.get('comment', '')
        )
        review.save()

        # Update product rating
        product = Product.objects.get(id=review_data['productId'])
        reviews = Review.objects.filter(product=product.id)
        product.rating = sum(r.rating for r in reviews) / len(reviews)
        product.reviews_count = len(reviews)
        product.save()

        serializer = ReviewSerializer(review)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

# Admin Views
@api_view(['GET'])
def admin_stats(request):
    if not request.user.is_authenticated or not request.user.is_staff:
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    stats = {
        'total_products': Product.objects.count(),
        'total_orders': Order.objects.count(),
        'total_users': User.objects.count(),
        'total_revenue': sum(order.total for order in Order.objects.all())
    }

    return Response(stats)

@api_view(['POST'])
def update_order_status(request, order_id):
    if not request.user.is_authenticated or not request.user.is_staff:
        return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

    try:
        order = Order.objects.get(id=order_id)
        order.status = request.data['status']
        order.updated_at = timezone.now()
        order.save()

        # Create notification for user
        notification = Notification(
            user=order.user.id,
            title='Order Status Updated',
            message=f'Your order #{order.id} status has been updated to {order.status}'
        )
        notification.save()

        return Response({'status': 'updated'})

    except Order.DoesNotExist:
        return Response({'error': 'Order not found'}, status=status.HTTP_404_NOT_FOUND)
