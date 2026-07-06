# ===========================================================
# serializers.py → Django + JWT Auth + Card + Transaction
# ===========================================================

from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.exceptions import AuthenticationFailed
from django.utils import timezone
import jwt
from django.conf import settings

from .models import Card, Transaction


# ===========================================================
# JWT Utility Functions
# ===========================================================

def generate_jwt(user):
    """
    Generate JWT token with:
    - user id
    - issued time
    - expiration time
    """
    payload = {
        'id': user.id,
        'username': user.username,
        'iat': timezone.now(),
        'exp': timezone.now() + timezone.timedelta(hours=5)
    }

    token = jwt.encode(payload, settings.SECRET_KEY, algorithm='HS256')
    return token


# ===========================================================
# User Registration Serializer
# ===========================================================

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        """
        Create user with hashed password
        """
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data["email"],
            password=validated_data["password"]
        )
        return user


# ===========================================================
# User Login Serializer
# ===========================================================

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)
    token = serializers.CharField(read_only=True)

    def validate(self, data):

        user = authenticate(
            username=data.get("username"),
            password=data.get("password")
        )

        if not user:
            raise AuthenticationFailed("Incorrect username or password.")

        if not user.is_active:
            raise AuthenticationFailed("User account disabled.")

        token = generate_jwt(user)

        return {
            "username": user.username,
            "token": token
        }


# ===========================================================
# Card Serializer (Masked Card)
# ===========================================================

class CardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Card
        fields = ['id', 'card_brand', 'masked_number', 'last4',
                  'expiry_month', 'expiry_year', 'created_at']
        read_only_fields = ['masked_number', 'last4', 'created_at']


# ===========================================================
# Transaction Serializer
# ===========================================================

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            'id',
            'amount',
            'currency',
            'reference',
            'status',
            'created_at'
        ]
