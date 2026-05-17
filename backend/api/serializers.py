from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Interest, UserProfile


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class InterestSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interest
        fields = ['id', 'name']

class UserProfileSerializer(serializers.ModelSerializer):
    interests = serializers.PrimaryKeyRelatedField(
        queryset=Interest.objects.all(),
        many=True
    )

    class Meta:
        model = UserProfile
        fields = ["interests", "is_subscribed"]

from .models import Content

class ContentSerializer(serializers.ModelSerializer):
    like_count = serializers.IntegerField(read_only=True, default=0)
    score = serializers.FloatField(read_only=True, default=0)

    class Meta:
        model = Content
        fields = ['id', 'title', 'description', 'authors', 'source', 'arxiv_id', 'topic', 'created_at', 'url', 'like_count', 'score']

from .models import SavedContent

class SavedContentSerializer(serializers.ModelSerializer):
    content = ContentSerializer(read_only=True)
    content_id = serializers.PrimaryKeyRelatedField(
        queryset=Content.objects.all(),
        source="content",
        write_only=True
    )

    class Meta:
        model = SavedContent
        fields = ["id", "content", "content_id", "saved_at"]

from .models import LikedContent

class LikedContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = LikedContent
        fields = ['id', 'user', 'content', 'created_at']
        read_only_fields = ['user', 'created_at']