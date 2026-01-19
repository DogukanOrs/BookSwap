from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken import views as authtoken_views
from books.views import (
    UserCreateAPIView,
    CategoryViewSet,
    BookViewSet,
    MessageViewSet,
    WishlistViewSet,
    CurrentUserView
)

# Create a router and register our viewsets with it
router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'books', BookViewSet, basename='book')
router.register(r'messages', MessageViewSet, basename='message')
router.register(r'wishlist', WishlistViewSet, basename='wishlist')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/auth/token/', authtoken_views.obtain_auth_token, name='api_token_auth'),
    path('api/auth/register/', UserCreateAPIView.as_view(), name='user_register'),
    path('api/users/me/', CurrentUserView.as_view(), name='current_user'),
]

# Serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)