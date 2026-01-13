from django.db import models
from rest_framework.generics import ListCreateAPIView
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from .models import Comment, Post
from .serializers import CommentTreeSerializer
from apps.reco.events import emit

class CommentListCreateView(ListCreateAPIView):
    permission_classes = [IsAuthenticatedOrReadOnly]
    serializer_class = CommentTreeSerializer

    def get_queryset(self):
        return Comment.objects.filter(
            post_id=self.kwargs["post_id"],
            parent__isnull=True
        ).select_related("author").prefetch_related("children")

    def perform_create(self, serializer):
        post = Post.objects.get(id=self.kwargs["post_id"])
        c = serializer.save(author=self.request.user, post=post)
        Post.objects.filter(id=post.id).update(comment_count=models.F("comment_count") + 1)

        if self.request.user.is_authenticated:
            emit("comment_create", self.request.user.id, {"post_id": post.id, "comment_id": c.id, "parent_id": c.parent_id or ""})
