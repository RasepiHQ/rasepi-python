from __future__ import annotations

import time
from typing import Any
from urllib.parse import quote

import httpx

from rasepi.exceptions import RasepiApiError


class HttpClient:
    """Synchronous HTTP client with auth, retry, and token refresh."""

    def __init__(
        self,
        base_url: str,
        access_token: str | None = None,
        refresh_token: str | None = None,
        dev_token: tuple[str, str] | None = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        on_token_refreshed: Any = None,
    ):
        self.base_url = base_url.rstrip("/")
        self._access_token = access_token
        self._refresh_token = refresh_token
        self._dev_token = dev_token
        self._max_retries = max_retries
        self._retry_delay = retry_delay
        self._on_token_refreshed = on_token_refreshed
        self._client = httpx.Client(base_url=self.base_url, timeout=timeout)

    def set_tokens(self, access_token: str, refresh_token: str | None = None) -> None:
        self._access_token = access_token
        if refresh_token:
            self._refresh_token = refresh_token

    def _auth_headers(self) -> dict[str, str]:
        if self._dev_token:
            tenant_id, user_id = self._dev_token
            return {"Authorization": f"Bearer dev-token-{tenant_id}:{user_id}"}
        if self._access_token:
            return {"Authorization": f"Bearer {self._access_token}"}
        return {}

    def get(self, path: str) -> Any:
        return self._request("GET", path)

    def post(self, path: str, json: Any = None) -> Any:
        return self._request("POST", path, json=json)

    def put(self, path: str, json: Any = None) -> Any:
        return self._request("PUT", path, json=json)

    def delete(self, path: str) -> Any:
        return self._request("DELETE", path)

    def post_form(self, path: str, data: dict[str, str]) -> Any:
        return self._request("POST", path, data=data)

    def _request(self, method: str, path: str, json: Any = None, data: Any = None) -> Any:
        for attempt in range(self._max_retries + 1):
            headers = self._auth_headers()
            try:
                response = self._client.request(
                    method, path, json=json, data=data, headers=headers
                )
            except httpx.TransportError:
                if attempt < self._max_retries:
                    time.sleep(self._retry_delay * (attempt + 1))
                    continue
                raise

            # Auto-refresh on 401
            if response.status_code == 401 and self._refresh_token and attempt == 0:
                if self._try_refresh_token():
                    continue

            # Retry on 429 or 5xx
            if (response.status_code == 429 or response.status_code >= 500) and attempt < self._max_retries:
                retry_after = float(response.headers.get("Retry-After", self._retry_delay * (attempt + 1)))
                time.sleep(retry_after)
                continue

            if response.status_code >= 400:
                raise RasepiApiError(response.status_code, response.text, response.text)

            if response.status_code == 204 or not response.content:
                return None

            return response.json()

        raise RasepiApiError(0, "Max retries exceeded")

    def _try_refresh_token(self) -> bool:
        if not self._refresh_token:
            return False
        try:
            response = self._client.post(
                "/connect/token",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": self._refresh_token,
                },
            )
            if response.status_code != 200:
                return False
            tokens = response.json()
            self._access_token = tokens["access_token"]
            self._refresh_token = tokens.get("refresh_token", self._refresh_token)
            if self._on_token_refreshed:
                self._on_token_refreshed(tokens)
            return True
        except Exception:
            return False

    def close(self) -> None:
        self._client.close()
