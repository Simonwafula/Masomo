"""
User serializers.
"""

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import StudentParent

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for user details."""

    full_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "phone",
            "avatar_url",
            "grade",
            "curriculum",
            "onboarding_complete",
            "date_joined",
        ]
        read_only_fields = ["id", "email", "date_joined"]


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
    )
    password_confirm = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = [
            "email",
            "password",
            "password_confirm",
            "first_name",
            "last_name",
            "role",
            "phone",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError(
                {"password_confirm": "Passwords do not match."}
            )
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        user = User.objects.create_user(**validated_data)
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom token serializer that includes user data."""

    def validate(self, attrs):
        data = super().validate(attrs)

        # Add user data to response
        data["user"] = UserSerializer(self.user).data

        return data


class StudentOnboardingSerializer(serializers.ModelSerializer):
    """Serializer for student onboarding."""

    class Meta:
        model = User
        fields = ["curriculum", "grade", "onboarding_complete"]

    def update(self, instance, validated_data):
        instance.curriculum = validated_data.get("curriculum", instance.curriculum)
        instance.grade = validated_data.get("grade", instance.grade)
        instance.onboarding_complete = True
        instance.save()
        return instance


class StudentParentSerializer(serializers.ModelSerializer):
    """Serializer for student-parent relationships."""

    student_email = serializers.EmailField(source="student.email", read_only=True)
    parent_email = serializers.EmailField(source="parent.email", read_only=True)

    class Meta:
        model = StudentParent
        fields = ["id", "student", "parent", "student_email", "parent_email", "created_at"]
        read_only_fields = ["id", "created_at"]
