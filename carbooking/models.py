from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


class Category(models.Model):
    name = models.TextField("Название категории")
    description = models.TextField("Описание категории")
    class Meta:
        verbose_name = "Категория"
        verbose_name_plural = "Категории"

    def __str__(self):
        return self.name



class Car(models.Model):
    STATUS_CHOICES = [
        ("свободна", "Свободна"),
        ("занята", "Занята"),
        ("в ремонте", "В ремонте"),
    ]

    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True)
    brand = models.TextField("Марка автомобиля")
    model = models.TextField("Модель автомобиля")
    number_plate = models.TextField("Номерной знак")
    year = models.IntegerField()
    picture = models.ImageField(upload_to='car_pictures/', null=True,)
    status = models.TextField(max_length=10, choices=STATUS_CHOICES, default="свободна")
    user = models.ForeignKey("auth.User", verbose_name="Пользователь", null=True, on_delete=models.CASCADE)


    class Meta:
        verbose_name = "Автомобиль"
        verbose_name_plural = "Автомобили"
    def __str__(self):
        return f"{self.brand} {self.model} ({self.number_plate})"


class Booking(models.Model):
    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
        ("canceled", "Canceled"),
    ]

    user = models.ForeignKey("auth.User", verbose_name="Пользователь", null=True, on_delete=models.CASCADE)
    car = models.ForeignKey(Car, on_delete=models.CASCADE)
    car_image=models.ImageField(upload_to='booking_car_images/', null=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    status = models.TextField(max_length=10, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField(auto_now_add=True)
    customer = models.ForeignKey('carbooking.Customer', null=True, blank=True, on_delete=models.SET_NULL, related_name='bookings')
 
    class Meta:
        verbose_name = "Бронирование"
        verbose_name_plural = "Бронирования"

    def __str__(self):
        return f"Booking {self.id} - {self.car}"


class Payment(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    paid_at = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50)
    user = models.ForeignKey("auth.User", verbose_name="Пользователь", null=True, on_delete=models.CASCADE)


    class Meta:
        verbose_name = "Платеж"
        verbose_name_plural = "Платежи"

    def __str__(self):
        return f"Payment for booking {self.booking.id}"


class Customer(models.Model):
    user = models.OneToOneField("auth.User", on_delete=models.CASCADE)
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    totp_key=models.CharField(max_length=128, null=True, blank=True)

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"

    def __str__(self):
        return self.full_name
    def save(self, *args, **kwargs):
        if self.id is None and self.totp_key is None:
            import pyotp
            self.totp_key = pyotp.random_base32()
        super().save(*args, **kwargs)


@receiver(post_save, sender=User)
def create_customer_profile(sender, instance, created, **kwargs):
    if created:
        Customer.objects.create(user=instance, full_name=instance.username, email=instance.email)
