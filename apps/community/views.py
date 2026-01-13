from django.core.cache import cache
from django.conf import settings
from rest_framework.response import Response
from .serializers import PostListSerializer, PostDetailSerializer
from apps.reco.events import emit
from .models import Post
from .serializers import PostSerializer
from rest_framework import viewsets, permissions

class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related("author").order_by("-created_at")
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_create(self, serializer):
        print("### perform_create called / user =", self.request.user, "auth=", self.request.user.is_authenticated)
        serializer.save(author=self.request.user)

    def get_serializer_class(self):
        return PostListSerializer if self.action == "list" else PostDetailSerializer

    def list(self, request, *args, **kwargs):
        page = request.query_params.get("page", "1")
        cache_key = f"post:list:p{page}"
        data = cache.get(cache_key)
        if data is not None:
            return Response(data)

        resp = super().list(request, *args, **kwargs)
        cache.set(cache_key, resp.data, timeout=settings.CACHE_TTL_MED)
        return resp

    def retrieve(self, request, *args, **kwargs):
        post_id = kwargs["pk"]
        cache_key = f"post:detail:{post_id}"
        data = cache.get(cache_key)
        if data is None:
            obj = self.get_object()
            data = self.get_serializer(obj).data
            cache.set(cache_key, data, timeout=settings.CACHE_TTL_MED)

        if request.user.is_authenticated:
            emit("post_view", request.user.id, {"post_id": int(post_id)})

        return Response(data)
