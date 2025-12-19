from rest_framework import serializers
from .models import Category, Car, Booking, Payment, Customer



class CategorySerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if "request" in self.context:
            validated_data['user'] = self.context['request'].user

        return super().create(validated_data)
    class Meta:
        model = Category
        fields = '__all__'


class CarSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Car
        fields = '__all__'


class BookingSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if "request" in self.context:
            validated_data['user'] = self.context['request'].user
            
        return super().create(validated_data)
    class Meta:
        model = Booking
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if "request" in self.context:
            validated_data['user'] = self.context['request'].user
            
        return super().create(validated_data)
    class Meta:
        model = Payment
        fields = '__all__'

class CustomerSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if "request" in self.context:
            validated_data['user'] = self.context['request'].user
            
        return super().create(validated_data)
    class Meta:
        model = Customer
        fields = '__all__'