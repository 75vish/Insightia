from django.urls import path
from .views import *

like_list = LikeViewSet.as_view({'get': 'list', 'post': 'create'})

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("interests/", InterestListView.as_view()),
    path("update-interests/", UpdateInterestsView.as_view()),
    path("toggle-subscription/", ToggleSubscriptionView.as_view()),
    path("profile/", CurrentUserProfileView.as_view()),
    path("dashboard/", UserDashboardView.as_view()),
    path("content/", ContentCreateView.as_view(), name="content"),
    path("feed/", FeedView.as_view(), name="feed"),
    path("save/", SaveContentView.as_view(), name="save-content"),
    path("saved/", SavedListView.as_view(), name="saved-list"),
    path('like/', like_list, name='like'),
    path('query-rag/', RAGQueryView.as_view(), name='query-rag'),
    path('weekly-digest-data/', WeeklyDigestDataView.as_view()),\
    path('search/', SearchView.as_view(), name='search'),
]