from django.urls import path, include
from rest_framework.routers import DefaultRouter
from books.views import CategoryViewSet, BookViewSet, MessageViewSet, WishlistViewSet

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'books', BookViewSet)
router.register(r'messages', MessageViewSet)
router.register(r'wishlist', WishlistViewSet, basename='wishlist')

urlpatterns = [
    path('', include(router.urls)),
] 