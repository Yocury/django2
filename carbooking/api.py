from rest_framework import viewsets, serializers
from django.contrib.auth import authenticate, login, logout
from .models import Customer, Category, Car, Booking, Payment
from .serializers import CarSerializer, CategorySerializer, CustomerSerializer, BookingSerializer, PaymentSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Avg, Max, Min, Sum
from openpyxl import Workbook
from django.http import HttpResponse

class UserViewset(viewsets.GenericViewSet):
    permission_classes = []

    @action(detail=False, url_path="info", methods=["GET"])
    def get_info(self, request, *args, **kwargs):
        return Response({
            "username": request.user.username,
            "is_authenticated": request.user.is_authenticated,
            "is_staff": request.user.is_staff,
        })

    @action(detail=False, url_path="login", methods=["POST"])
    def login_user(self, request, *args, **kwargs):
        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return Response({'success': True})
        
        return Response({'success': False})
    
    @action(detail=False, url_path="logout", methods=["POST"])
    def process_logout(self, request, *args, **kwargs):
        logout(request)
        return Response({'status': "success"})


class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer
    
    @action(detail=False, url_path="my", methods=["GET"])
    def get_my_profile(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response({'error': 'Не аутентифицирован'})
        
        response_data = {
            'user': request.user.username,
            'is_authenticated': request.user.is_authenticated,
            'is_staff': request.user.is_staff,
        }
        
        return Response(response_data)

    @action(detail=False, url_path="login", methods=["POST"])
    def process_login(self, request, *args, **kwargs):
        class LoginSerializer(serializers.Serializer):
            username = serializers.CharField()
            password = serializers.CharField()
        
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)
        if user:
            login(request, user)
            return Response({'status': "success"})
        else:
            return Response({'success': False}, status=401)

    @action(detail=False, url_path="logout", methods=["POST"])
    def process_logout(self, request, *args, **kwargs):
        logout(request)
        return Response({'status': "success"})

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save()

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser:
            return qs
        if self.request.user.is_authenticated:
            qs = qs.filter(user=self.request.user)
        return qs

    class CustomerStatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_customer_stats(self, request, *args, **kwargs):
        stats = {
            'total': Customer.objects.count()
        }
        serializer = self.CustomerStatsSerializer(stats)
        return Response(serializer.data)


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    class CategoryStatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_category_stats(self, request, *args, **kwargs):        
        stats = {
            'total': Category.objects.count(),
        }
        serializer = self.CategoryStatsSerializer(stats)
        return Response(serializer.data)


class CarViewSet(viewsets.ModelViewSet):
    queryset = Car.objects.all()
    serializer_class = CarSerializer

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save()

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_stats(self, request, *args, **kwargs):
        stats = {
            'count': Car.objects.count()
        }
        serializer = self.StatsSerializer(stats)
        return Response(serializer.data)

    @action(detail=False, methods=['GET'], url_path='excel_unload')
    def excel_unload(self, request, *args, **kwargs):
        cars = Car.objects.all()

        wb = Workbook()
        ws = wb.active
        ws.title = "Cars"
        ws.append(['ID', 'Brand', 'Model', 'Number Plate', 'Year', 'Status', 'Category'])

        for car in cars:
            ws.append([
                car.id,
                car.brand,
                car.model,
                car.number_plate,
                car.year,
                car.status,
                car.category.name if car.category else ''
            ])  
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="cars.xlsx"'
            
        # 7. Сохраняем в ответ
        wb.save(response)
            
        # 8. ВАЖНО: возвращаем ответ
        return response

class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    
    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_superuser:
            return qs
        if self.request.user.is_authenticated:
            qs = qs.filter(user=self.request.user)
        return qs

    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save()

    class BookingStatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        active = serializers.IntegerField()
        non_active = serializers.IntegerField()

    @action(detail=False, methods=['GET'], url_path='stats')
    def get_booking_stats(self, request, *args, **kwargs):
        stats = {
            'active': Booking.objects.filter(status='active').count(),
            'non_active': Booking.objects.exclude(status='active').count(),
            'total': Booking.objects.count()
        }
        serializer = self.BookingStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['GET'], url_path='excel_unload')
    def excel_unload(self, request, *args, **kwargs):
        bookings = Booking.objects.all()

        wb = Workbook()
        ws = wb.active
        ws.title = "Bookings"
        ws.append(['ID', 'User', 'Car', 'Start Date', 'End Date', 'Status', 'Created At'])

        for booking in bookings:
            ws.append([
                booking.id,
                booking.user.username if booking.user else '',
                str(booking.car),
                booking.start_date.strftime('%Y-%m-%d %H:%M'),
                booking.end_date.strftime('%Y-%m-%d %H:%M'),
                booking.status,
                booking.created_at.strftime('%Y-%m-%d %H:%M'),
            ])  
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="bookings.xlsx"'
            
        # 7. Сохраняем в ответ
        wb.save(response)
            
        # 8. ВАЖНО: возвращаем ответ
        return response


class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    
    def perform_create(self, serializer):
        if self.request.user.is_authenticated:
            serializer.save(user=self.request.user)
        else:
            serializer.save()

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_authenticated:
            qs = qs.filter(user=self.request.user)
        return qs

    class PaymentStatsSerializer(serializers.Serializer):
        total = serializers.IntegerField()
        total_amount = serializers.DecimalField(max_digits=10, decimal_places=2)
        total_card = serializers.IntegerField()
        total_cash = serializers.IntegerField()
        
    @action(detail=False, methods=['GET'], url_path='stats')
    def get_payment_stats(self, request, *args, **kwargs):
        total_amount = Payment.objects.aggregate(total=Sum('amount'))['total'] or 0
        
        stats = {
            'total': Payment.objects.count(),
            'total_amount': total_amount,
            'total_card': Payment.objects.filter(payment_method='card').count(),
            'total_cash': Payment.objects.filter(payment_method='cash').count(),
        }
        serializer = self.PaymentStatsSerializer(stats)
        return Response(serializer.data)