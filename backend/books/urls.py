# booksproject/books/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, BookViewSet, CurrentUserView, MessageViewSet # ESKİ VİEW İSİMLERİ YERİNE ViewSet'LERİ İMPORT EDİYORUZ

app_name = 'books'

# Bir router instance'ı oluşturuyoruz
router = DefaultRouter()

# ViewSet'lerimizi router'a kaydediyoruz:
# router.register(r'url_oneki', ViewSetSinifi, basename='url_ismi_icin_temel')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'books', BookViewSet, basename='book')
router.register(r'messages', MessageViewSet, basename='message')

# urlpatterns listemiz şimdi router tarafından oluşturulan URL'leri içerecek
urlpatterns = [
    path('', include(router.urls)), # Router tarafından oluşturulan tüm URL'leri buraya dahil ediyoruz
    path('users/me/', CurrentUserView.as_view(), name='current_user'),
]