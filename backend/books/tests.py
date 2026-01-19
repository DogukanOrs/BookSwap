from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import Category, Book, Message, Wishlist
from django.utils import timezone
from django.core.files.uploadedfile import SimpleUploadedFile
import time
from django.db import models

class CategoryTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name='Fiction'
        )

    def test_category_creation(self):
        self.assertEqual(self.category.name, 'Fiction')
        self.assertEqual(self.category.slug, 'fiction')

    def test_category_str_method(self):
        self.assertEqual(str(self.category), 'Fiction')

    def test_unique_category_name(self):
        with self.assertRaises(Exception):
            Category.objects.create(name='Fiction')

class BookTests(TestCase):
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Create test category
        self.category = Category.objects.create(
            name='Fiction'
        )
        
        # Create test book
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            seller=self.user,
            category=self.category,
            isbn='1234567890',
            price=Decimal('29.99'),
            condition='new',
            listing_type='sale'
        )

    def test_book_creation(self):
        self.assertEqual(self.book.title, 'Test Book')
        self.assertEqual(self.book.author, 'Test Author')
        self.assertEqual(self.book.seller, self.user)
        self.assertEqual(self.book.category, self.category)
        self.assertEqual(self.book.price, Decimal('29.99'))
        self.assertEqual(self.book.condition, 'new')
        self.assertTrue(self.book.is_active)

    def test_book_str_method(self):
        expected_str = 'Test Book - Test Author'
        self.assertEqual(str(self.book), expected_str)

    def test_book_listing_types(self):
        # Test different listing types
        self.book.listing_type = 'swap'
        self.book.save()
        self.assertEqual(self.book.listing_type, 'swap')

        self.book.listing_type = 'sale_or_swap'
        self.book.save()
        self.assertEqual(self.book.listing_type, 'sale_or_swap')

class MessageTests(TestCase):
    def setUp(self):
        # Create test users
        self.sender = User.objects.create_user(
            username='sender',
            password='senderpass123'
        )
        self.recipient = User.objects.create_user(
            username='recipient',
            password='recipientpass123'
        )
        # Create another user for filtering tests
        self.another_user = User.objects.create_user(
            username='another',
            password='another123'
        )

    def test_message_creation(self):
        message = Message.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            content='Test message content'
        )
        self.assertEqual(message.sender, self.sender)
        self.assertEqual(message.recipient, self.recipient)
        self.assertEqual(message.content, 'Test message content')
        self.assertFalse(message.is_read)

    def test_message_str_method(self):
        message = Message.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            content='Test message content'
        )
        expected_str = f'Message from {self.sender} to {self.recipient}'
        self.assertEqual(str(message), expected_str)

    def test_message_ordering(self):
        # Create first message
        first_message = Message.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            content='First test message'
        )
        time.sleep(0.1)  # Add a small delay to ensure different timestamps
        
        # Create second message
        second_message = Message.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            content='Second test message'
        )
        
        # Get all messages ordered by created_at
        messages = Message.objects.all()
        self.assertEqual(messages.first().content, 'Second test message')  # Newest message should be first
        self.assertEqual(messages.last().content, 'First test message')  # Oldest message should be last

    def test_mark_message_as_read(self):
        # Create an unread message
        message = Message.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            content='Test message content'
        )
        self.assertFalse(message.is_read)  # Verify it starts as unread
        
        # Mark as read
        message.is_read = True
        message.save()
        
        # Refresh from database and verify
        message.refresh_from_db()
        self.assertTrue(message.is_read)

    def test_message_deletion(self):
        # Create a message
        message = Message.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            content='Test message to delete'
        )
        
        # Verify message exists
        self.assertEqual(Message.objects.count(), 1)
        
        # Delete message
        message.delete()
        
        # Verify message is deleted
        self.assertEqual(Message.objects.count(), 0)

    def test_message_filtering(self):
        # Create multiple messages with different senders and recipients
        message1 = Message.objects.create(
            sender=self.sender,
            recipient=self.recipient,
            content='Message 1'
        )
        message2 = Message.objects.create(
            sender=self.recipient,
            recipient=self.sender,
            content='Message 2'
        )
        message3 = Message.objects.create(
            sender=self.another_user,
            recipient=self.recipient,
            content='Message 3'
        )
        
        # Test filtering sent messages
        sent_messages = Message.objects.filter(sender=self.sender)
        self.assertEqual(sent_messages.count(), 1)
        self.assertEqual(sent_messages.first(), message1)
        
        # Test filtering received messages
        received_messages = Message.objects.filter(recipient=self.recipient)
        self.assertEqual(received_messages.count(), 2)
        
        # Test filtering conversation between two users
        conversation = Message.objects.filter(
            models.Q(sender=self.sender, recipient=self.recipient) |
            models.Q(sender=self.recipient, recipient=self.sender)
        )
        self.assertEqual(conversation.count(), 2)
        self.assertNotIn(message3, conversation)

class WishlistTests(TestCase):
    def setUp(self):
        # Create test user
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        # Create test category
        self.category = Category.objects.create(
            name='Fiction'
        )
        
        # Create test book
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            seller=self.user,
            category=self.category,
            price=Decimal('29.99')
        )
        
        # Create test wishlist entry
        self.wishlist = Wishlist.objects.create(
            user=self.user,
            book=self.book
        )

    def test_wishlist_creation(self):
        self.assertEqual(self.wishlist.user, self.user)
        self.assertEqual(self.wishlist.book, self.book)

    def test_wishlist_str_method(self):
        expected_str = f"{self.user.username}'s wishlist - {self.book.title}"
        self.assertEqual(str(self.wishlist), expected_str)

    def test_unique_wishlist_entry(self):
        # Test that we can't create duplicate wishlist entries
        with self.assertRaises(Exception):
            Wishlist.objects.create(
                user=self.user,
                book=self.book
            )
