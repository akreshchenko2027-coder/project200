from django.contrib.auth import get_user_model
from rest_framework import serializers

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
  password = serializers.CharField(write_only=True, min_length=8)
  email = serializers.EmailField(required=True)

  class Meta:
    model = User
    fields = ("id", "username", "email", "password")
    read_only_fields = ("id",)

  def validate_email(self, value):
    normalized = value.strip().lower()
    if User.objects.filter(email__iexact=normalized).exists():
      raise serializers.ValidationError("User with this email already exists.")
    return normalized

  def create(self, validated_data):
    user = User.objects.create_user(
        username=validated_data["username"].strip(),
        email=validated_data["email"],
        password=validated_data["password"],
    )
    user.role = User.Role.STUDENT
    user.save(update_fields=["role"])
    return user