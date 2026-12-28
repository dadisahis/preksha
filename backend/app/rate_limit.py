"""Process-local request throttles for the unauthenticated demo.

Run one backend instance for these limits to be shared across all demo traffic.
"""
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone
from time import monotonic

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse


@dataclass(frozen=True)
class Limit:
    requests: int
    seconds: int


@dataclass
class Window:
    count: int
    reset_at: float


class DemoRateLimiter:
    def __init__(self, *, global_daily: int = 120):
        self.global_daily = global_daily
        self.by_ip: dict[tuple[str, str], deque[float]] = defaultdict(deque)
        self.daily: dict[tuple[str, str], Window] = {}

    def check(self, ip: str, bucket: str, limits: tuple[Limit, ...], *, daily: bool = False):
        now = monotonic()
        key = (ip, bucket)
        for limit in limits:
            events = self.by_ip[(ip, bucket + ':' + str(limit.seconds))]
            while events and events[0] <= now - limit.seconds:
                events.popleft()
            if len(events) >= limit.requests:
                return max(1, int(events[0] + limit.seconds - now + .999))
        for limit in limits:
            self.by_ip[(ip, bucket + ':' + str(limit.seconds))].append(now)

        if daily:
            today = datetime.now(timezone.utc).date().isoformat()
            window = self.daily.get((today, 'ai'))
            if window is None:
                window = Window(0, now + 86400)
                self.daily = {(today, 'ai'): window}
            if window.count >= self.global_daily:
                return max(1, int(window.reset_at - now))
            window.count += 1
        return None


class DemoRateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limiter: DemoRateLimiter | None = None):
        super().__init__(app)
        self.limiter = limiter or DemoRateLimiter()

    async def dispatch(self, request: Request, call_next):
        if request.method != 'POST':
            return await call_next(request)
        path = request.url.path
        # Per-address request caps: (per minute, per hour, daily global AI cap).
        if path.endswith('/conversation-turns'):
            bucket, limits, paid = 'chat', (Limit(6, 60), Limit(40, 3600)), True
        elif path.endswith('/transcriptions'):
            bucket, limits, paid = 'transcription', (Limit(3, 60), Limit(15, 3600)), True
        elif path.endswith('/explore/speech'):
            bucket, limits, paid = 'speech', (Limit(3, 60), Limit(15, 3600)), True
        elif path.endswith('/explore/recommendations'):
            bucket, limits, paid = 'recommendations', (Limit(4, 60), Limit(24, 3600)), True
        elif path.endswith('/statement-imports'):
            bucket, limits, paid = 'statement_imports', (Limit(3, 60), Limit(15, 3600)), True
        elif path.endswith('/presentation'):
            bucket, limits, paid = 'presentation', (Limit(6, 60), Limit(36, 3600)), True
        elif path.endswith('/look-back/scenarios'):
            bucket, limits, paid = 'scenario', (Limit(12, 60), Limit(100, 3600)), False
        else:
            return await call_next(request)

        ip = request.client.host if request.client else 'unknown'
        retry_after = self.limiter.check(ip, bucket, limits, daily=paid)
        if retry_after is not None:
            return JSONResponse(
                status_code=429,
                content={'detail': 'Too many requests. Please wait before trying again.',
                         'code': 'rate_limited'},
                headers={'Retry-After': str(retry_after), 'Cache-Control': 'no-store'},
            )
        return await call_next(request)
