from __future__ import annotations

from typing import Any
from urllib.parse import quote

import httpx

from rasepi.exceptions import RasepiApiError


class AsyncHttpClient:
    """Async HTTP client with auth, retry, and token refresh."""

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
        self._client = httpx.AsyncClient(base_url=self.base_url, timeout=timeout)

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

    async def get(self, path: str) -> Any:
        return await self._request("GET", path)

    async def post(self, path: str, json: Any = None) -> Any:
        return await self._request("POST", path, json=json)

    async def put(self, path: str, json: Any = None) -> Any:
        return await self._request("PUT", path, json=json)

    async def delete(self, path: str) -> Any:
        return await self._request("DELETE", path)

    async def post_form(self, path: str, data: dict[str, str]) -> Any:
        return await self._request("POST", path, data=data)

    async def _request(self, method: str, path: str, json: Any = None, data: Any = None) -> Any:
        import asyncio

        for attempt in range(self._max_retries + 1):
            headers = self._auth_headers()
            try:
                response = await self._client.request(
                    method, path, json=json, data=data, headers=headers
                )
            except httpx.TransportError:
                if attempt < self._max_retries:
                    await asyncio.sleep(self._retry_delay * (attempt + 1))
                    continue
                raise

            if response.status_code == 401 and self._refresh_token and attempt == 0:
                if await self._try_refresh_token():
                    continue

            if (response.status_code == 429 or response.status_code >= 500) and attempt < self._max_retries:
                retry_after = float(response.headers.get("Retry-After", self._retry_delay * (attempt + 1)))
                await asyncio.sleep(retry_after)
                continue

            if response.status_code >= 400:
                raise RasepiApiError(response.status_code, response.text, response.text)

            if response.status_code == 204 or not response.content:
                return None

            return response.json()

        raise RasepiApiError(0, "Max retries exceeded")

    async def _try_refresh_token(self) -> bool:
        if not self._refresh_token:
            return False
        try:
            response = await self._client.post(
                "/connect/token",
                data={"grant_type": "refresh_token", "refresh_token": self._refresh_token},
            )
            if response.status_code != 200:
                return False
            tokens = response.json()
            self._access_token = tokens["access_token"]
            self._refresh_token = tokens.get("refresh_token", self._refresh_token)
            if self._on_token_refreshed:
                await self._on_token_refreshed(tokens)
            return True
        except Exception:
            return False

    async def close(self) -> None:
        await self._client.aclose()


class AsyncRasepiClient:
    """Async Rasepi API client — mirrors RasepiClient with async/await."""

    def __init__(
        self,
        base_url: str,
        access_token: str | None = None,
        refresh_token: str | None = None,
        dev_token: tuple[str, str] | None = None,
        timeout: float = 30.0,
        max_retries: int = 3,
        on_token_refreshed=None,
    ):
        self._http = AsyncHttpClient(
            base_url=base_url,
            access_token=access_token,
            refresh_token=refresh_token,
            dev_token=dev_token,
            timeout=timeout,
            max_retries=max_retries,
            on_token_refreshed=on_token_refreshed,
        )

        # Re-use the same resource class pattern but with async http
        from rasepi.resources import (
            AIResource, AnalyticsResource, AuthResource, BillingResource, CategoriesResource,
            EntriesResource, ExpiryTemplatesResource, FreshnessResource, GlossariesResource,
            GroupsResource, HubsResource, LanguagesResource, NotificationsResource,
            PluginsResource, PortalResource, SharingResource, TagsResource,
            TranslationsResource, UsersResource,
        )

        self.auth = AuthResource(self._http)
        self.hubs = HubsResource(self._http)
        self.entries = EntriesResource(self._http)
        self.translations = TranslationsResource(self._http)
        self.analytics = AnalyticsResource(self._http)
        self.ai = AIResource(self._http)
        self.portal = PortalResource(self._http)
        self.sharing = SharingResource(self._http)
        self.expiry_templates = ExpiryTemplatesResource(self._http)
        self.tags = TagsResource(self._http)
        self.categories = CategoriesResource(self._http)
        self.glossaries = GlossariesResource(self._http)
        self.languages = LanguagesResource(self._http)
        self.plugins = PluginsResource(self._http)
        self.users = UsersResource(self._http)
        self.groups = GroupsResource(self._http)
        self.notifications = NotificationsResource(self._http)
        self.freshness = FreshnessResource(self._http)
        self.billing = BillingResource(self._http)

    async def close(self) -> None:
        await self._http.close()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        await self.close()
