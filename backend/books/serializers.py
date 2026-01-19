# booksproject/books/serializers.py

from rest_framework import serializers
from django.contrib.auth.models import User # Needed for UserSerializer and UserCreateSerializer
from .models import Category, Book, Message, Wishlist

class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for the Category model.
    Provides id, name, and slug for categories.
    """
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']

class UserSerializer(serializers.ModelSerializer): # This is for displaying user info
    """
    Basic serializer for User information (e.g., for displaying seller details).
    Provides id, username, first_name, and last_name.
    """
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name']

class BookSerializer(serializers.ModelSerializer):
    """
    Serializer for the Book model.
    Uses a nested CategorySerializer for reading the 'category' field,
    and expects a category ID for writing via 'category_id'.
    Seller information is read-only and nested.
    """
    # For GET requests (reading/representation)
    category = CategorySerializer(read_only=True) 
    # This ensures that when a book is retrieved, its category field will be a nested object
    # containing id, name, and slug of the category.

    seller = UserSerializer(read_only=True) 
    # This ensures seller details are shown in a nested way for GET requests.
    # The actual 'seller' field on the Book model will be set in the view's perform_create method.

    # For POST/PUT requests (writing/input) for the category
    # This field will be used to accept the category ID when creating/updating a book.
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),  # Validates against existing categories
        source='category',                # Writes to the 'category' field on the Book model
        write_only=True                   # This field is only used for input, not for output representation
    )

    # Ensure is_active is True by default
    is_active = serializers.BooleanField(default=True)

    def create(self, validated_data):
        # Ensure is_active is set to True when creating a new book
        validated_data['is_active'] = True
        return super().create(validated_data)

    class Meta:
        model = Book
        fields = [
            'id', 
            'title', 
            'author', 
            'category',         # For READ: Nested CategorySerializer object
            'category_id',      # For WRITE: Expects the ID of the category
            'seller',           # For READ: Nested UserSerializer object (seller is set by the backend)
            'price', 
            'listing_type', 
            'condition',
            'cover_image',    
            'description',
            'publisher',
            'publication_year',
            'language',
            'isbn',
            'tags',
            'is_active',
            'date_listed',
            'date_updated',
        ]

# --- NEW USER REGISTRATION SERIALIZER ---
class UserCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new User accounts.
    Includes password confirmation.
    """
    password2 = serializers.CharField(style={'input_type': 'password'}, write_only=True, label="Confirm password")
    email = serializers.EmailField(required=True)
    first_name = serializers.CharField(required=False, allow_blank=True, label="First name")
    last_name = serializers.CharField(required=False, allow_blank=True, label="Last name")

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name']
        extra_kwargs = {
            'password': {'write_only': True, 'style': {'input_type': 'password'}, 'min_length': 8},
            # You can add more constraints like min_length for password here
        }

    def validate(self, attrs):
        # Check if passwords match
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Passwords do not match."})
        
        # Check if email is already in use
        if User.objects.filter(email=attrs['email']).exists():
            raise serializers.ValidationError({"email": "This email address is already in use."})
        
        # Check if username is already taken
        if User.objects.filter(username=attrs['username']).exists():
            raise serializers.ValidationError({"username": "This username is already taken."})
            
        # You can add more custom password validations here if needed
        # e.g., checking for complexity, common passwords etc.

        return attrs

    def create(self, validated_data):
        # Remove password2 from the data to be passed to create_user
        validated_data.pop('password2')
        
        # Handle optional first_name and last_name
        first_name = validated_data.get('first_name', '')
        last_name = validated_data.get('last_name', '')
        
        # Use create_user to handle password hashing
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'], # create_user handles hashing
            first_name=first_name,
            last_name=last_name
        )
        return user

class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    recipient = UserSerializer(read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'sender', 'recipient', 'content', 'created_at', 'is_read']

class MessageCreateSerializer(serializers.ModelSerializer):
    recipient_username = serializers.CharField(write_only=True)

    class Meta:
        model = Message
        fields = ['recipient_username', 'content']

    def create(self, validated_data):
        recipient_username = validated_data.pop('recipient_username')
        try:
            recipient = User.objects.get(username=recipient_username)
        except User.DoesNotExist:
            raise serializers.ValidationError({'recipient_username': 'User not found'})

        return Message.objects.create(
            sender=self.context['request'].user,
            recipient=recipient,
            **validated_data
        )

class WishlistSerializer(serializers.ModelSerializer):
    book = BookSerializer(read_only=True)
    book_id = serializers.PrimaryKeyRelatedField(
        queryset=Book.objects.all(),
        source='book',
        write_only=True
    )

    class Meta:
        model = Wishlist
        fields = ['id', 'book', 'book_id', 'date_added']
        read_only_fields = ['date_added']

    def validate(self, data):
        # Check if the book is already in user's wishlist
        user = self.context['request'].user
        if Wishlist.objects.filter(user=user, book=data['book']).exists():
            raise serializers.ValidationError({'book': 'This book is already in your wishlist'})
        return data

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)