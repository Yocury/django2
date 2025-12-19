import pytest
from django.contrib.auth.models import User
from rest_framework.test import APIClient
from carbooking.api import Category, Car, Booking, Payment
from django.utils import timezone
from datetime import timedelta


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(username="testuser", password="password123")


@pytest.fixture
def category():
    return Category.objects.create(
        name="Econom",
        description="Cheap cars"
    )


@pytest.fixture
def car(category):
    return Car.objects.create(
        brand="Toyota",
        model="Corolla",
        year=2015,
        number_plate="A123BC",
        category=category,
        is_available=True
    )


@pytest.fixture
def booking(user, car):
    return Booking.objects.create(
        user=user,
        car=car,
        start_date=timezone.now(),
        end_date=timezone.now() + timedelta(days=1),
        status="active"
    )


@pytest.fixture
def payment(booking):
    return Payment.objects.create(
        booking=booking,
        amount=1000.50,
        payment_method="card"
    )

@pytest.mark.django_db
def test_category_crud(api_client):
    # CREATE
    response = api_client.post("/api/categories/", {"name": "Premium", "description": "expensive"}, format="json")
    assert response.status_code == 201
    cat_id = response.data["id"]

    # READ
    response = api_client.get(f"/api/categories/{cat_id}/")
    assert response.status_code == 200
    assert response.data["name"] == "Premium"

    # UPDATE
    response = api_client.put(
        f"/api/categories/{cat_id}/",
        {"name": "Premium+", "description": "very expensive"},
        format="json"
    )
    assert response.status_code == 200
    assert response.data["name"] == "Premium+"

    # DELETE
    response = api_client.delete(f"/api/categories/{cat_id}/")
    assert response.status_code == 204


@pytest.mark.django_db
def test_car_crud(api_client, category):
    # CREATE
    response = api_client.post("/api/cars/", {
        "brand": "BMW",
        "model": "X5",
        "year": 2020,
        "number_plate": "B777BB",
        "is_available": True,
        "category": category.id
    }, format="json")
    assert response.status_code == 201
    car_id = response.data["id"]

    # READ
    response = api_client.get(f"/api/cars/{car_id}/")
    assert response.status_code == 200
    assert response.data["brand"] == "BMW"

    # UPDATE
    response = api_client.patch(
        f"/api/cars/{car_id}/",
        {"is_available": False},
        format="json"
    )
    assert response.status_code == 200
    assert response.data["is_available"] is False

    # DELETE
    response = api_client.delete(f"/api/cars/{car_id}/")
    assert response.status_code == 204



@pytest.mark.django_db
def test_booking_crud(api_client, user, car):
    # CREATE
    response = api_client.post("/api/bookings/", {
        "user": user.id,
        "car": car.id,
        "start_date": str(timezone.now()),
        "end_date": str(timezone.now() + timedelta(days=3)),
        "status": "active"
    }, format="json")
    assert response.status_code == 201
    booking_id = response.data["id"]

    # READ
    response = api_client.get(f"/api/bookings/{booking_id}/")
    assert response.status_code == 200
    assert response.data["status"] == "active"

    # UPDATE
    response = api_client.patch(
        f"/api/bookings/{booking_id}/",
        {"status": "completed"},
        format="json"
    )
    assert response.status_code == 200
    assert response.data["status"] == "completed"

    # DELETE
    response = api_client.delete(f"/api/bookings/{booking_id}/")
    assert response.status_code == 204



@pytest.mark.django_db
def test_payment_crud(api_client, booking):
    # CREATE
    response = api_client.post("/api/payments/", {
        "booking": booking.id,
        "amount": "1500.99",
        "payment_method": "card"
    }, format="json")
    assert response.status_code == 201
    payment_id = response.data["id"]

    # READ
    response = api_client.get(f"/api/payments/{payment_id}/")
    assert response.status_code == 200
    assert float(response.data["amount"]) == 1500.99

    # UPDATE
    response = api_client.patch(
        f"/api/payments/{payment_id}/",
        {"payment_method": "cash"},
        format="json"
    )
    assert response.status_code == 200
    assert response.data["payment_method"] == "cash"

    # DELETE
    response = api_client.delete(f"/api/payments/{payment_id}/")
    assert response.status_code == 204
