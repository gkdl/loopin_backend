from django.core.cache import cache
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from elasticsearch import Elasticsearch

es = Elasticsearch("http://localhost:9200")

class SearchView(APIView):
    def get(self, request):
        q = (request.GET.get("q") or "").strip()
        if not q:
            return Response([])

        key = f"search:q:{q.lower()}"
        cached = cache.get(key)
        if cached is not None:
            return Response(cached)

        res = es.search(
            index="posts",
            query={"multi_match": {"query": q, "fields": ["title^2", "content"]}},
            size=20,
        )
        data = [hit["_source"] for hit in res["hits"]["hits"]]
        cache.set(key, data, timeout=settings.CACHE_TTL_SHORT)
        return Response(data)
