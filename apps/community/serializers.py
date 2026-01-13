from rest_framework import serializers
from .models import Post, Comment

class CommentTreeSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source="author.username")
    children = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ["id", "author", "content", "created_at", "parent", "children"]

    def get_children(self, obj):
        qs = obj.children.all().order_by("created_at")
        return CommentTreeSerializer(qs, many=True).data

class PostListSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source="author.username")

    class Meta:
        model = Post
        fields = ["id", "title", "author", "created_at", "view_count", "like_count", "comment_count"]

class PostDetailSerializer(serializers.ModelSerializer):
    author = serializers.SerializerMethodField()
    comments = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ["id", "title", "content", "author", "created_at", "view_count", "like_count", "comment_count", "comments"]

    def get_author(self, obj):
        return {"id": obj.author_id, "username": obj.author.username}

    def get_comments(self, obj):
        roots = obj.comments.filter(parent__isnull=True).select_related("author").prefetch_related("children").order_by("created_at")
        return CommentTreeSerializer(roots, many=True).data

class PostSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.username", read_only=True)

    class Meta:
        model = Post
        fields = ["id", "title", "content", "author", "created_at", "comment_count", "like_count", "view_count"]
        read_only_fields = ["id", "author", "created_at", "comment_count", "like_count", "view_count"]