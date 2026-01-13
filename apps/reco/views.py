import redis
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from apps.community.models import Post
from apps.community.serializers import PostListSerializer

r = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

def recent_posts(uid):
    return [int(x) for x in r.lrange(f"u:{uid}:recent", 0, 9)]

class ForYouFeedView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        uid = request.user.id
        cache_key = f"rec:user:{uid}"
        cached = r.get(cache_key)
        if cached:
            ids = [int(x) for x in cached.split(",") if x]
            qs = Post.objects.filter(id__in=ids).order_by("-created_at")[:20]
            return Response(PostListSerializer(qs, many=True).data)

        seeds = recent_posts(uid)
        if not seeds:
            qs = Post.objects.all().order_by("-created_at")[:20]
            return Response(PostListSerializer(qs, many=True).data)

        scores = {}
        seen = set(seeds)
        for pid in seeds:
            key = f"z:coview:{pid}"
            for other, sc in r.zrevrange(key, 0, 50, withscores=True):
                oid = int(other)
                if oid in seen:
                    continue
                scores[oid] = scores.get(oid, 0) + sc

        ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        top_ids = [pid for pid, _ in ranked[:50]]

        qs = Post.objects.filter(id__in=top_ids).order_by("-created_at")[:20]
        result_ids = [p.id for p in qs]

        r.setex(cache_key, settings.CACHE_TTL_MED, ",".join(map(str, result_ids)))
        return Response(PostListSerializer(qs, many=True).data)
