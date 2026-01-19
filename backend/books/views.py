# booksproject/books/views.py

from rest_framework import viewsets
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAuthenticatedOrReadOnly # AllowAny imported for UserCreateAPIView
from rest_framework.generics import CreateAPIView # CreateAPIView imported for UserCreateAPIView
from django.contrib.auth.models import User # User model imported for UserCreateAPIView
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from django.contrib.auth import get_user_model
from rest_framework.decorators import action

from .models import Category, Book, Message, Wishlist
from .serializers import CategorySerializer, BookSerializer, UserSerializer, UserCreateSerializer, MessageSerializer, MessageCreateSerializer, WishlistSerializer # UserCreateSerializer imported

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint that allows categories to be viewed.
    Provides `list` (all categories) and `retrieve` (single category by pk) actions.
    """
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]
    pagination_class = None  # Disable pagination for this viewset

class BookViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows books to be viewed or edited.
    Provides all CRUD (Create, Read, Update, Delete) actions.
    Supports pagination, searching, and filtering.
    Access for write operations is restricted to authenticated users.
    """
    queryset = Book.objects.filter(is_active=True).order_by('-date_listed')
    serializer_class = BookSerializer
    
    # Allow anyone to view books, but require authentication for modifications
    permission_classes = [IsAuthenticatedOrReadOnly]

    filter_backends = [SearchFilter, DjangoFilterBackend] 
    search_fields = ['title', 'author', 'isbn', 'description', 'tags']
    filterset_fields = {
        'category': ['exact'],
        'condition': ['exact'],
        'listing_type': ['exact'],
        'author': ['icontains'],
        'price': ['exact', 'lt', 'lte', 'gt', 'gte'],
        'language': ['exact', 'icontains'],
    }

    def perform_create(self, serializer):
        """
        Automatically set the seller to the currently logged-in user when a new book is created.
        Also ensures the book is active by default.
        """
        serializer.save(seller=self.request.user, is_active=True)

# --- NEW USER REGISTRATION VIEW ---
class UserCreateAPIView(CreateAPIView):
    """
    API endpoint for new user registration.
    Accessible by any user (AllowAny).
    """
    queryset = User.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Return a more complete response
        return Response({
            'message': 'User registered successfully',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name
            }
        }, status=201)

class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data, status=status.HTTP_200_OK)

class MessageViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    serializer_class = MessageSerializer

    def get_queryset(self):
        return Message.objects.filter(recipient=self.request.user)

    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer

    @action(detail=False, methods=['get'])
    def inbox(self, request):
        messages = Message.objects.filter(recipient=request.user).order_by('-created_at')
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def sent(self, request):
        messages = Message.objects.filter(sender=request.user).order_by('-created_at')
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def read(self, request, pk=None):
        message = self.get_object()
        if message.recipient != request.user:
            return Response(
                {'detail': 'You can only mark your own received messages as read.'},
                status=status.HTTP_403_FORBIDDEN
            )
        message.is_read = True
        message.save()
        return Response({'status': 'message marked as read'})

class WishlistViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows users to manage their wishlist.
    """
    serializer_class = WishlistSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def toggle(self, request):
        try:
            book_id = request.data.get('book_id')
            if not book_id:
                return Response({'error': 'book_id is required'}, status=status.HTTP_400_BAD_REQUEST)

            book = Book.objects.get(id=book_id)
            wishlist_item = Wishlist.objects.filter(user=request.user, book=book).first()

            if wishlist_item:
                # If book is already in wishlist, remove it
                wishlist_item.delete()
                return Response({'status': 'removed'}, status=status.HTTP_200_OK)
            else:
                # If book is not in wishlist, add it
                Wishlist.objects.create(user=request.user, book=book)
                return Response({'status': 'added'}, status=status.HTTP_201_CREATED)

        except Book.DoesNotExist:
            return Response({'error': 'Book not found'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)