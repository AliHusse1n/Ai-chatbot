import os
import time
from collections import defaultdict

RATE_LIMIT_PER_MINUTE = int(os.getenv("RATE_LIMIT_PER_MINUTE", "10"))
_request_store = defaultdict(list)

def check_rate_limit(user_id: int) -> bool:
    now = time.time()
    window_start = now - 60
    recent_requests = [ts for ts in _request_store[user_id] if ts >= window_start]
    _request_store[user_id] = recent_requests

    if len(recent_requests) >= RATE_LIMIT_PER_MINUTE:
        return False

    _request_store[user_id].append(now)
    return True
