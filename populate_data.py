#!/usr/bin/env python
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce_backend.settings')
django.setup()

from api.models import Category, Product

def populate_sample_data():
    """Populate MongoDB with sample data for testing"""

    # Create categories
    categories_data = [
        {'id': 'electronics', 'name': 'Electronics', 'icon': '📱'},
        {'id': 'clothing', 'name': 'Clothing', 'icon': '👕'},
        {'id': 'books', 'name': 'Books', 'icon': '📚'},
        {'id': 'home', 'name': 'Home & Garden', 'icon': '🏠'},
        {'id': 'sports', 'name': 'Sports', 'icon': '⚽'},
    ]

    for cat_data in categories_data:
        category, created = Category.objects.get_or_create(
            id=cat_data['id'],
            defaults=cat_data
        )
        if created:
            print(f"Created category: {category.name}")

    # Create sample products
    products_data = [
        {
            'id': 'iphone-15',
            'name': 'iPhone 15 Pro',
            'description': 'Latest iPhone with advanced features',
            'price': 999.99,
            'original_price': 1099.99,
            'category_id': 'electronics',
            'image': 'https://via.placeholder.com/300x300?text=iPhone+15',
            'images': ['https://via.placeholder.com/300x300?text=iPhone+15'],
            'tags': ['smartphone', 'apple', 'premium'],
            'rating': 4.8,
            'reviews_count': 1250,
            'in_stock': True,
            'is_trending': True
        },
        {
            'id': 'macbook-air',
            'name': 'MacBook Air M3',
            'description': 'Lightweight laptop with M3 chip',
            'price': 1099.99,
            'original_price': 1199.99,
            'category_id': 'electronics',
            'image': 'https://via.placeholder.com/300x300?text=MacBook+Air',
            'images': ['https://via.placeholder.com/300x300?text=MacBook+Air'],
            'tags': ['laptop', 'apple', 'ultrabook'],
            'rating': 4.9,
            'reviews_count': 890,
            'in_stock': True,
            'is_trending': True
        },
        {
            'id': 'nike-air-max',
            'name': 'Nike Air Max 270',
            'description': 'Comfortable running shoes',
            'price': 129.99,
            'original_price': 149.99,
            'category_id': 'sports',
            'image': 'https://via.placeholder.com/300x300?text=Nike+Air+Max',
            'images': ['https://via.placeholder.com/300x300?text=Nike+Air+Max'],
            'tags': ['shoes', 'running', 'nike'],
            'rating': 4.5,
            'reviews_count': 567,
            'in_stock': True,
            'is_trending': False
        },
        {
            'id': 'python-book',
            'name': 'Python Crash Course',
            'description': 'Learn Python programming from scratch',
            'price': 29.99,
            'original_price': 39.99,
            'category_id': 'books',
            'image': 'https://via.placeholder.com/300x300?text=Python+Book',
            'images': ['https://via.placeholder.com/300x300?text=Python+Book'],
            'tags': ['programming', 'python', 'education'],
            'rating': 4.7,
            'reviews_count': 234,
            'in_stock': True,
            'is_trending': False
        }
    ]

    for prod_data in products_data:
        category = Category.objects.get(id=prod_data.pop('category_id'))
        product, created = Product.objects.get_or_create(
            id=prod_data['id'],
            defaults={**prod_data, 'category': category}
        )
        if created:
            print(f"Created product: {product.name}")

    print("Sample data populated successfully!")

if __name__ == '__main__':
    populate_sample_data()