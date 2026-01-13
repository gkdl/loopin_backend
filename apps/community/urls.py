from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PostViewSet
from .comment_views import CommentListCreateView

router = DefaultRouter()
router.register("posts", PostViewSet, basename="posts")

app_name = 'community'

urlpatterns = [
    path("", include(router.urls)),
    path("posts/<int:post_id>/comments/", CommentListCreateView.as_view()),
]
