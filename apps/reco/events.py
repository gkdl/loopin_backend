import json, time
import redis
from django.conf import settings

r = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
STREAM_KEY = "stream:events"

def emit(event_type: str, user_id: int | None, payload: dict):
    body = {
        "type": event_type,
        "user_id": str(user_id or ""),
        "ts": str(int(time.time())),
        "payload": json.dumps(payload, ensure_ascii=False),
    }
    r.xadd(STREAM_KEY, body, maxlen=200000, approximate=True)
