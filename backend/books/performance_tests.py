from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from django.db import connection, reset_queries
from django.test.utils import CaptureQueriesContext
from .models import Book, Category, Message, Wishlist
from decimal import Decimal
import time
import json

class PerformanceTests(TestCase):
    def setUp(self):
        # Create test user
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        self.client.login(username='testuser', password='testpass123')
        
        # Create test category
        self.category = Category.objects.create(name='Fiction')
        
        # Create multiple books for performance testing
        self.books = []
        for i in range(100):  # Creating 100 books for testing
            book = Book.objects.create(
                title=f'Test Book {i}',
                author=f'Test Author {i}',
                seller=self.user,
                category=self.category,
                price=Decimal('29.99'),
                isbn=f'ISBN{i}',
                condition='new'
            )
            self.books.append(book)

        # Create multiple messages
        self.recipient = User.objects.create_user(
            username='recipient',
            password='testpass123'
        )
        for i in range(50):  # Creating 50 messages
            Message.objects.create(
                sender=self.user,
                recipient=self.recipient,
                content=f'Test message {i}'
            )

    def test_book_listing_performance(self):
        """Test the performance of retrieving book listings"""
        start_time = time.time()
        
        with CaptureQueriesContext(connection) as context:
            response = self.client.get('/api/books/')  # Adjust URL as per your API
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        self.assertEqual(response.status_code, 200)
        print(f"\nBook listing performance:")
        print(f"Time taken: {execution_time:.4f} seconds")
        print(f"Number of queries: {len(context.captured_queries)}")
        
        # Assert reasonable performance expectations
        self.assertLess(execution_time, 1.0)  # Should take less than 1 second
        self.assertLess(len(context.captured_queries), 10)  # Should use less than 10 queries

    def test_book_search_performance(self):
        """Test the performance of book search functionality"""
        start_time = time.time()
        
        with CaptureQueriesContext(connection) as context:
            response = self.client.get('/api/books/?search=Test')  # Adjust URL as per your API
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"\nBook search performance:")
        print(f"Time taken: {execution_time:.4f} seconds")
        print(f"Number of queries: {len(context.captured_queries)}")
        
        self.assertLess(execution_time, 1.0)  # Should take less than 1 second

    def test_message_list_performance(self):
        """Test the performance of retrieving user messages"""
        start_time = time.time()
        
        with CaptureQueriesContext(connection) as context:
            response = self.client.get('/api/messages/')  # Adjust URL as per your API
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"\nMessage listing performance:")
        print(f"Time taken: {execution_time:.4f} seconds")
        print(f"Number of queries: {len(context.captured_queries)}")
        
        self.assertLess(execution_time, 0.5)  # Should take less than 0.5 seconds
        self.assertLess(len(context.captured_queries), 5)  # Should use less than 5 queries

    def test_database_query_performance(self):
        """Test the performance of complex database queries"""
        start_time = time.time()
        
        with CaptureQueriesContext(connection) as context:
            # Complex query combining multiple models
            books_with_wishlist = Book.objects.filter(
                seller=self.user
            ).select_related('category').prefetch_related('wishlisted_by')
            
            # Force query execution
            list(books_with_wishlist)
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        print(f"\nComplex query performance:")
        print(f"Time taken: {execution_time:.4f} seconds")
        print(f"Number of queries: {len(context.captured_queries)}")
        
        self.assertLess(execution_time, 0.5)  # Should take less than 0.5 seconds
        self.assertLess(len(context.captured_queries), 3)  # Should use less than 3 queries

    def test_bulk_operation_performance(self):
        """Test the performance of bulk database operations"""
        # Prepare bulk data
        new_books_data = [
            Book(
                title=f'Bulk Book {i}',
                author=f'Bulk Author {i}',
                seller=self.user,
                category=self.category,
                price=Decimal('19.99'),
                isbn=f'BULK{i}',
                condition='new'
            ) for i in range(50)
        ]
        
        # Test bulk create performance
        start_time = time.time()
        with CaptureQueriesContext(connection) as context:
            Book.objects.bulk_create(new_books_data)
        end_time = time.time()
        bulk_create_time = end_time - start_time
        
        print(f"\nBulk create performance:")
        print(f"Time taken: {bulk_create_time:.4f} seconds")
        print(f"Number of queries: {len(context.captured_queries)}")
        
        self.assertLess(bulk_create_time, 1.0)  # Should take less than 1 second
        self.assertLess(len(context.captured_queries), 2)  # Should use less than 2 queries 