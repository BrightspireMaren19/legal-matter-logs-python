"""Small REST client shared by the legal workflow example."""
import os
import time
from typing import Any

import requests

BASE_URL = "https://api.infrai.cc"
# canonical capability: logs.ingest; the same client also calls logs.search and account.keys.list.


class InfraiError(RuntimeError):
    def __init__(self, error: dict[str, Any], status: int):
        self.error = error
        self.status = status
        super().__init__(f"{error.get('code', 'request_failed')}: {error.get('message', 'request rejected')}")


class InfraiClient:
    def __init__(self, key: str | None = None):
        self.key = key or os.environ["INFRAI_API_KEY"]

    def call(self, method: str, path: str, payload: dict[str, Any] | None = None,
             params: dict[str, str] | None = None) -> dict[str, Any]:
        for attempt in range(4):
            response = requests.request(
                method=method,
                url=f"{BASE_URL}{path}",
                json=payload,
                params=params,
                headers={"Authorization": f"Bearer {self.key}"},
                timeout=30,
            )
            envelope = response.json()
            if response.status_code != 429:
                if not envelope.get("ok"):
                    raise InfraiError(envelope.get("error") or {}, response.status_code)
                return envelope.get("data") or {}
            retry_after = response.headers.get("Retry-After")
            time.sleep(float(retry_after) if retry_after else 2**attempt)
        raise InfraiError({"message": "retry budget exhausted"}, 429)

    def ingest(self, event: dict[str, Any]) -> dict[str, Any]:
        return self.call("POST", "/v1/logs/ingest", {"entries": [event], "idempotency_key": event["event_id"]})

    def search(self, query: str) -> dict[str, Any]:
        return self.call("GET", "/v1/logs/search", params={"q": query})

    def account_keys(self) -> dict[str, Any]:
        return self.call("GET", "/v1/account/keys/list")
