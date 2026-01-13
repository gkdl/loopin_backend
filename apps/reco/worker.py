import json
import redis
from django.conf import settings

r = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

STREAM_KEY = "stream:events"
GROUP = "reco-group"
CONSUMER = "c1"

RECENT_MAX = 50
RECENT_KEY = lambda uid: f"u:{uid}:recent"
COVIEW_ZSET = lambda pid: f"z:coview:{pid}"

def ensure_group():
    try:
        r.xgroup_create(STREAM_KEY, GROUP, id="0", mkstream=True)
    except redis.ResponseError as e:
        if "BUSYGROUP" not in str(e):
            raise

def handle_event(fields: dict):
    etype = fields.get("type")
    uid = fields.get("user_id")
    if not uid:
        return
    payload = json.loads(fields.get("payload") or "{}")

    if etype == "post_view":
        post_id = int(payload["post_id"])
        recent = r.lrange(RECENT_KEY(uid), 0, 9)
        for prev in recent:
            if str(prev) == str(post_id):
                continue
            r.zincrby(COVIEW_ZSET(post_id), 1, prev)
            r.zincrby(COVIEW_ZSET(int(prev)), 1, post_id)

        r.lrem(RECENT_KEY(uid), 0, post_id)
        r.lpush(RECENT_KEY(uid), post_id)
        r.ltrim(RECENT_KEY(uid), 0, RECENT_MAX - 1)

        r.delete(f"rec:user:{uid}")

def run():
    ensure_group()
    while True:
        resp = r.xreadgroup(GROUP, CONSUMER, {STREAM_KEY: ">"}, count=50, block=2000)
        if not resp:
            continue
        for _, messages in resp:
            for msg_id, fields in messages:
                try:
                    handle_event(fields)
                finally:
                    r.xack(STREAM_KEY, GROUP, msg_id)

if __name__ == "__main__":
    run()
