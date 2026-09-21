import time
from collections import defaultdict, deque


class RateLimiter:
    """Sliding-window rate limiter per key (misal per IP)."""

    def __init__(self, limit: int, window: float = 60.0):
        self.limit = limit
        self.window = window
        self._hits = defaultdict(deque)

    def _prune(self, key: str) -> deque:
        now = time.time()
        dq = self._hits[key]
        while dq and now - dq[0] > self.window:
            dq.popleft()
        return dq

    def allow(self, key: str) -> bool:
        dq = self._prune(key)
        if len(dq) >= self.limit:
            return False
        dq.append(time.time())
        return True

    def remaining(self, key: str) -> int:
        return max(self.limit - len(self._prune(key)), 0)

    def stats(self) -> dict:
        return {
            k: len(self._prune(k))
            for k in list(self._hits.keys())
        }