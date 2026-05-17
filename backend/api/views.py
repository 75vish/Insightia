from rest_framework import generics, permissions, viewsets, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth.models import User
from .models import Interest
from .serializers import RegisterSerializer, InterestSerializer
from .serializers import UserProfileSerializer
from .models import Content
from .serializers import ContentSerializer
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from .models import SavedContent, LikedContent
from .serializers import SavedContentSerializer, LikedContentSerializer
from django.utils import timezone
from datetime import timedelta
from django.db.models import Count, F
from .pagination import StandardResultsSetPagination
from .rag import ask_question
from django.db.models import Q

class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer


class InterestListView(generics.ListAPIView):
    queryset = Interest.objects.all()
    serializer_class = InterestSerializer
    permission_classes = [permissions.AllowAny]


class UpdateInterestsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        interests_ids = request.data.get("interests", [])
        profile = request.user.userprofile
        profile.interests.set(interests_ids)
        profile.save()
        return Response({"message": "Interests updated"})


class ToggleSubscriptionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        profile = request.user.userprofile
        profile.is_subscribed = not profile.is_subscribed
        profile.save()
        return Response({
            "message": "Subscription updated",
            "subscribed": profile.is_subscribed
        })

class CurrentUserProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = request.user.userprofile
        serializer = UserProfileSerializer(profile)
        return Response(serializer.data)
    def patch(self, request):
        profile = request.user.userprofile
        serializer = UserProfileSerializer(profile, data=request.data, partial=True)
        
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        
        return Response(serializer.errors, status=400)
    
class UserDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = request.user.userprofile

        data = {
            "username": request.user.username,
            "selected_interests_count": profile.interests.count(),
            "subscribed": profile.is_subscribed
        }

        return Response(data)
    
class ContentCreateView(generics.ListCreateAPIView):
    queryset = Content.objects.all()
    serializer_class = ContentSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAdminUser()]   # Only admin can create
        return [IsAuthenticated()]  # All logged users can view

    
class SaveContentView(generics.CreateAPIView):
    serializer_class = SavedContentSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SavedListView(generics.ListAPIView):
    serializer_class = SavedContentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedContent.objects.filter(user=self.request.user)
    
class LikeViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    # POST /api/like/
    def create(self, request):
        content_id = request.data.get('content_id')
        if not content_id:
            return Response({"error": "content_id required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            content = Content.objects.get(id=content_id)
        except Content.DoesNotExist:
            return Response({"error": "Content not found"}, status=status.HTTP_404_NOT_FOUND)

        liked, created = LikedContent.objects.get_or_create(user=request.user, content=content)
        if not created:
            return Response({"message": "Already liked"}, status=status.HTTP_200_OK)
        
        serializer = LikedContentSerializer(liked)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # GET /api/likes/
    def list(self, request):
        likes = LikedContent.objects.filter(user=request.user)
        serializer = LikedContentSerializer(likes, many=True)
        return Response(serializer.data)
    
class FeedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = request.user.userprofile
        user_interests = profile.interests.all()

        # If no interests selected, show all papers
        if user_interests.exists():
            contents = Content.objects.filter(interests__in=user_interests).distinct()
        else:
            contents = Content.objects.all()

        # Annotate with number of likes
        contents = contents.annotate(like_count=Count('likedcontent'))

        # Compute recency + popularity score
        now = timezone.now()
        ranked_list = []
        for content in contents:
            delta = now - content.created_at
            recency_score = 1 / (delta.days + 1)
            score = 0.7 * recency_score + 0.3 * content.like_count
            ranked_list.append((score, content))

        ranked_list.sort(key=lambda x: x[0], reverse=True)
        sorted_contents = [c for _, c in ranked_list]

        paginator = StandardResultsSetPagination()
        page = paginator.paginate_queryset(sorted_contents, request, view=self)
        serializer = ContentSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    
class RAGQueryView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        query = request.data.get('query')
        history = request.data.get('history', [])
        if not query:
            return Response({"error": "Query is required"}, status=400)
        
        result = ask_question(query, conversation_history=history)
        return Response({"answer": result})

class WeeklyDigestDataView(APIView):
    permission_classes = []  # no JWT auth

    def get(self, request):
        # Simple secret key check
        secret = request.headers.get('X-Secret-Key')
        if secret != 'insightia-n8n-secret-2026':
            return Response({'error': 'Unauthorized'}, status=401)

        from django.contrib.auth.models import User
        subscribed_users = User.objects.filter(
            userprofile__is_subscribed=True
        ).exclude(email='')
        
        digest_data = []
        for user in subscribed_users:
            profile = user.userprofile
            interests = profile.interests.all()
            if interests.exists():
                papers = Content.objects.filter(
                    interests__in=interests
                ).distinct().order_by('-created_at')[:5]
            else:
                papers = Content.objects.order_by('-created_at')[:5]

            digest_data.append({
                "email": user.email,
                "username": user.username,
                "papers": ContentSerializer(papers, many=True).data
            })

        return Response(digest_data)


class SearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query = request.query_params.get('q', '')
        if not query:
            return Response({"results": [], "count": 0})

        contents = Content.objects.filter(
            Q(title__icontains=query) | Q(description__icontains=query) | Q(topic__icontains=query)
        ).distinct().order_by('-created_at')

        paginator = StandardResultsSetPagination()
        paginator.page_size = 10
        page = paginator.paginate_queryset(contents, request, view=self)
        serializer = ContentSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)