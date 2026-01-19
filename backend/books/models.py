# booksproject/books/models.py

from django.db import models
from django.contrib.auth.models import User # To link the user who lists the book
from django.utils.text import slugify # For slugifying (creating URL-friendly text)
import uuid # For unique slugs (optional but good practice)

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Category Name")
    slug = models.SlugField(max_length=120, unique=True, blank=True, help_text="Unique short name for URL (auto-generated or can be entered manually).")
    # Optional: A description field can also be added for the category
    # description = models.TextField(blank=True, null=True, verbose_name="Description")

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories" # Plural name to be displayed in the admin panel
        ordering = ['name'] # Order categories by name

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug: # If slug is empty or not created
            # For a more robust method, check existing slugs and append if necessary.
            # For now, a simple slug generation:
            self.slug = slugify(self.name)
            # If the same slug exists, you might need to append something random.
            # Example: self.slug = slugify(self.name + '-' + str(uuid.uuid4())[:4])
        super().save(*args, **kwargs)


class Book(models.Model):
    # Choices for Book Condition and Listing Type
    CONDITION_CHOICES = [
        ('new', 'New'),
        ('like_new', 'Like New'),
        ('very_good', 'Very Good'),
        ('good', 'Good'),
        ('acceptable', 'Acceptable'),
    ]

    LISTING_TYPE_CHOICES = [
        ('sale', 'For Sale'),
        ('swap', 'For Swap'),
        ('sale_or_swap', 'For Sale or Swap'),
    ]

    # Basic Book Information
    title = models.CharField(max_length=255, verbose_name="Book Title")
    author = models.CharField(max_length=255, verbose_name="Author")
    seller = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Seller/Lister") # on_delete=models.CASCADE: If user is deleted, their books are also deleted.
    category = models.ForeignKey(Category, on_delete=models.PROTECT, verbose_name="Category") # on_delete=models.PROTECT: Prevents deletion of category if books are linked.
    
    # Detailed Book Information (Mostly optional)
    isbn = models.CharField(max_length=20, unique=True, blank=True, null=True, verbose_name="ISBN") # ISBN should be unique (if provided)
    publisher = models.CharField(max_length=150, blank=True, null=True, verbose_name="Publisher")
    publication_year = models.PositiveIntegerField(blank=True, null=True, verbose_name="Publication Year") # Only positive numbers
    language = models.CharField(max_length=50, default="English", blank=True, verbose_name="Language")
    
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='good', verbose_name="Book Condition")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    
    # Pricing and Listing
    price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Price ($)") # null=True and blank=True: price can be empty if only for swap
    listing_type = models.CharField(max_length=20, choices=LISTING_TYPE_CHOICES, default='sale', verbose_name="Listing Type")
    
    # Media and Additional Information
    # Pillow library needs to be installed for ImageField: pip install Pillow
    # Also, MEDIA_URL and MEDIA_ROOT settings need to be configured in your project's settings.py file.
    cover_image = models.ImageField(upload_to='book_covers/', blank=True, null=True, verbose_name="Cover Photo")
    tags = models.CharField(max_length=255, blank=True, null=True, help_text="Enter tags separated by commas (e.g., classic, adventure, bestseller)", verbose_name="Tags")
    
    # Automatic Fields
    date_listed = models.DateTimeField(auto_now_add=True, verbose_name="Date Listed") # Automatically takes the current date and time on creation
    date_updated = models.DateTimeField(auto_now=True, verbose_name="Date Updated") # Automatically updates to current date and time on every save
    is_active = models.BooleanField(default=True, verbose_name="Is Listing Active?") # Can be False if book is sold or unpublished

    class Meta:
        verbose_name = "Book"
        verbose_name_plural = "Books"
        ordering = ['-date_listed'] # Order books by the most recently listed

    def __str__(self):
        return f"{self.title} - {self.author}"

class Message(models.Model):
    sender = models.ForeignKey(User, related_name='sent_messages', on_delete=models.CASCADE)
    recipient = models.ForeignKey(User, related_name='received_messages', on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Message from {self.sender} to {self.recipient}'

class Wishlist(models.Model):
    user = models.ForeignKey(User, related_name='wishlisted_books', on_delete=models.CASCADE)
    book = models.ForeignKey(Book, related_name='wishlisted_by', on_delete=models.CASCADE)
    date_added = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'book')  # Prevent duplicate wishlist entries
        ordering = ['-date_added']

    def __str__(self):
        return f'{self.user.username}\'s wishlist - {self.book.title}'