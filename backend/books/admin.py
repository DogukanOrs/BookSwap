# booksproject/books/admin.py

from django.contrib import admin
from .models import Category, Book # Importing our models

class CategoryAdmin(admin.ModelAdmin):
    # Fields to display in the list view of categories in the admin panel
    list_display = ('name', 'slug') 
    # Automatically populate the 'slug' field based on the 'name' field as the user types
    prepopulated_fields = {'slug': ('name',)} 
    # Enable searching in the 'name' field when using the search box for categories
    search_fields = ['name'] 

class BookAdmin(admin.ModelAdmin):
    # Fields to display in the list view of books in the admin panel
    list_display = ('title', 'author', 'category', 'seller', 'price', 'listing_type', 'is_active', 'date_listed') 
    # Add filters to the right sidebar of the book list page in the admin panel
    list_filter = ('category', 'seller', 'listing_type', 'is_active', 'condition') 
    # Enable searching in these fields when using the search box for books
    search_fields = ('title', 'author', 'isbn', 'tags') 
    # Allow these fields to be edited directly from the list view (use with caution as it can lead to accidental edits)
    list_editable = ('price', 'is_active', 'listing_type') 
    # We don't have a slug field in the Book model that needs prepopulating from another field,
    # so this line can be empty or removed.
    # prepopulated_fields = {} 
    # Enable autocomplete widgets for ForeignKey fields, improves performance with many related objects.
    # 'category' will use an autocomplete widget (requires search_fields in CategoryAdmin).
    # 'seller' (User model) will also use an autocomplete widget (UserAdmin usually has search_fields).
    autocomplete_fields = ['category', 'seller'] 

# Register the Category model with the admin site, using the CategoryAdmin customisations
admin.site.register(Category, CategoryAdmin) 
# Register the Book model with the admin site, using the BookAdmin customisations
admin.site.register(Book, BookAdmin)