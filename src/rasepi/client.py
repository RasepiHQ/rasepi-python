from __future__ import annotations

from rasepi.http_client import HttpClient
from rasepi.resources import (
    AIResource, AnalyticsResource, AuthResource, BillingResource, CategoriesResource,
    EntriesResource, ExpiryTemplatesResource, FreshnessResource, GlossariesResource,
    GroupsResource, HubsResource, LanguagesResource, NotificationsResource,
    PluginsResource, PortalResource, SharingResource, TagsResource,
    TranslationsResource, UsersResource,
)


class RasepiClient:
    """Synchronous Rasepi API client."""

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
        self._http = HttpClient(
            base_url=base_url,
            access_token=access_token,
            refresh_token=refresh_token,
            dev_token=dev_token,
            timeout=timeout,
            max_retries=max_retries,
            on_token_refreshed=on_token_refreshed,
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

    def close(self) -> None:
        self._http.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
