from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import MessageViewSet

router = DefaultRouter()
# ... existing router registrations ...
router.register(r'messages', MessageViewSet, basename='message')

urlpatterns = [
    # ... existing url patterns ...
    path('', include(router.urls)),
] 