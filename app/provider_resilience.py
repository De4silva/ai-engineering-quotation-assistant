"""Safe error categories and one shared transient retry per read-only assistant request."""
import random
import time
from threading import Lock
import httpx


class ProviderDeadline(RuntimeError):
    pass


def provider_category(exc):
    seen = set()
    while exc is not None and id(exc) not in seen:
        seen.add(id(exc))
        if isinstance(exc, ProviderDeadline):
            return "provider_deadline"
        code = getattr(exc, "code", None)
        if isinstance(code, int) and not isinstance(code, bool):
            if code == 429:
                return "provider_rate_limit"
            if code in (401, 403, 404):
                return "provider_access"
            if code in (408, 500, 502, 503, 504):
                return "provider_availability"
            return "provider_request"
        if isinstance(exc, (TimeoutError, httpx.TransportError)):
            return "provider_network"
        exc = exc.__cause__ or exc.__context__
    return "unverified_response"


class ProviderBudget:
    """Entry deadline, not forced cancellation: each in-flight SDK call has its own timeout.

    Authentication, quota, invalid responses and schema failures are not retried.
    Model and embedding requests share ONE retry; SDK-internal retries stay disabled.
    """
    def __init__(self, *, seconds=75, clock=time.monotonic, sleep=time.sleep,
                 jitter=lambda: random.uniform(0.8, 1.2)):
        self.clock, self.sleep, self.jitter = clock, sleep, jitter
        self.deadline = clock() + seconds
        self.retries = 0
        self.lock = Lock()

    def check(self):
        if self.clock() >= self.deadline:
            raise ProviderDeadline("Assistant request budget exhausted")

    def run(self, call):
        self.check()
        try:
            return call()
        except Exception as exc:
            if provider_category(exc) not in {"provider_network", "provider_availability"}:
                raise
            with self.lock:
                delay = self.jitter()
                if self.retries or self.clock() + delay >= self.deadline:
                    raise
                self.retries += 1
            self.sleep(delay)
            self.check()
            return call()  # No retry of this retry; no mutation tool is exposed.
