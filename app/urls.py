from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from carbooking.api import CustomerViewSet, CategoryViewSet, CarViewSet, BookingViewSet, PaymentViewSet , UserViewset
from django.conf import settings
from django.conf.urls.static import static

router = DefaultRouter()
router.register(r'categories', CategoryViewSet)
router.register(r'cars', CarViewSet)
router.register(r'bookings', BookingViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'customers', CustomerViewSet)
router.register(r'user', UserViewset, basename='user')


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
]

# отдача media-файлов в режиме разработки
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
