from django.core.management.base import BaseCommand

from faker import Faker
from django.contrib.auth.models import User
from ...models import Car, Booking, Payment, Customer,Category 
import random

class Command(BaseCommand):
    def handle(self, *args, **options):
        categoryTemp, created= Category.objects.get_or_create(name="Эконом", description="Эконом класс")
        fake = Faker(['ru_RU'])
        admin_user, created = User.objects.get_or_create(
            username='adminFalse',
            defaults={
                'email': 'adminFalse@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin')
            admin_user.save()
        
        status_choices = ["свободна", "занята", "в ремонте"]

        for _ in range(10):
            Car.objects.create(
                category=categoryTemp,
                brand=fake.company(),
                model=fake.word(),
                number_plate=fake.license_plate(),
                year=fake.year(),
                status = random.choice(status_choices),
                user=admin_user
            )
            