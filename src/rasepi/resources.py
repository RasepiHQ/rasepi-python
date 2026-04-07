from __future__ import annotations

from typing import Any
from urllib.parse import quote


class AuthResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def get_login_url(self, provider: str, redirect_uri: str) -> str:
        return f"{self._http.base_url}/auth/login/{quote(provider)}?redirectUri={quote(redirect_uri)}"

    def exchange_code(self, code: str) -> dict:
        tokens = self._http.post_form("/connect/token", {"grant_type": "urn:rasepi:social", "code": code})
        self._http.set_tokens(tokens["access_token"], tokens.get("refresh_token"))
        return tokens

    def refresh_token(self, refresh_token: str) -> dict:
        tokens = self._http.post_form("/connect/token", {"grant_type": "refresh_token", "refresh_token": refresh_token})
        self._http.set_tokens(tokens["access_token"], tokens.get("refresh_token"))
        return tokens


class HubsResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self) -> list[dict]:
        return self._http.get("/hubs")

    def get(self, key: str) -> dict:
        return self._http.get(f"/hubs/{quote(key)}")

    def create(self, *, key: str, name: str, default_expiry_days: int, **kwargs: Any) -> dict:
        body = {"key": key, "name": name, "defaultExpiryDays": default_expiry_days, **_to_camel(kwargs)}
        return self._http.post("/hubs", json=body)

    def update(self, key: str, **kwargs: Any) -> None:
        self._http.put(f"/hubs/{quote(key)}", json=_to_camel(kwargs))

    def delete(self, key: str) -> None:
        self._http.delete(f"/hubs/{quote(key)}")

    def transfer_ownership(self, key: str, new_owner_id: str) -> None:
        self._http.post(f"/hubs/{quote(key)}/transfer-ownership", json={"newOwnerId": new_owner_id})

    def reorder_entries(self, key: str, entries: list[dict]) -> None:
        self._http.put(f"/hubs/{quote(key)}/entries/reorder", json={"entries": entries})

    def list_memberships(self, hub_id: str) -> list[dict]:
        return self._http.get(f"/hubs/{hub_id}/memberships")

    def add_user_membership(self, hub_id: str, user_id: str, role: str) -> None:
        self._http.post(f"/hubs/{hub_id}/memberships/users", json={"userId": user_id, "role": role})

    def add_group_membership(self, hub_id: str, group_id: str, role: str) -> None:
        self._http.post(f"/hubs/{hub_id}/memberships/groups", json={"groupId": group_id, "role": role})

    def remove_membership(self, hub_id: str, membership_id: str) -> None:
        self._http.delete(f"/hubs/{hub_id}/memberships/{membership_id}")


class EntriesResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list_by_hub(self, hub_key: str) -> list[dict]:
        return self._http.get(f"/entries/hubs/{quote(hub_key)}")

    def get_root_entry(self, hub_key: str) -> dict:
        return self._http.get(f"/entries/hubs/{quote(hub_key)}/root-entry")

    def get(self, entry_id: str) -> dict:
        return self._http.get(f"/entries/{entry_id}")

    def create(self, *, hub_key: str, key: str, original_language: str, title: str, content: str, expiry_days: int, **kwargs: Any) -> dict:
        body = {
            "hubKey": hub_key, "key": key, "originalLanguage": original_language,
            "title": title, "content": content, "expiryDays": expiry_days,
            **_to_camel(kwargs),
        }
        return self._http.post("/entries", json=body)

    def update(self, entry_id: str, *, language: str | None = None, **kwargs: Any) -> None:
        path = f"/entries/{entry_id}"
        if language:
            path += f"?language={quote(language)}"
        self._http.put(path, json=_to_camel(kwargs))

    def publish(self, entry_id: str) -> None:
        self._http.post(f"/entries/{entry_id}/publish")

    def renew(self, entry_id: str) -> None:
        self._http.put(f"/entries/{entry_id}/renew")

    def delete(self, entry_id: str) -> None:
        self._http.delete(f"/entries/{entry_id}")

    def list_expired(self) -> list[dict]:
        return self._http.get("/entries/expired")

    def list_permissions(self, entry_id: str) -> list[dict]:
        return self._http.get(f"/entries/{entry_id}/permissions")

    def add_user_permission(self, entry_id: str, user_id: str, permission_level: str) -> None:
        self._http.post(f"/entries/{entry_id}/permissions/users", json={"userId": user_id, "permissionLevel": permission_level})

    def add_group_permission(self, entry_id: str, group_id: str, permission_level: str) -> None:
        self._http.post(f"/entries/{entry_id}/permissions/groups", json={"groupId": group_id, "permissionLevel": permission_level})

    def remove_permission(self, entry_id: str, permission_id: str) -> None:
        self._http.delete(f"/entries/{entry_id}/permissions/{permission_id}")


class TranslationsResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self, entry_id: str) -> list[dict]:
        return self._http.get(f"/entries/{entry_id}/translations")

    def get(self, entry_id: str, language: str) -> dict:
        return self._http.get(f"/entries/{entry_id}/translations/{quote(language)}")

    def create(self, entry_id: str, language: str, *, title: str, content: str, use_auto_translation: bool = False, translation_provider: str | None = None) -> None:
        body: dict[str, Any] = {"title": title, "content": content, "useAutoTranslation": use_auto_translation}
        if translation_provider:
            body["translationProvider"] = translation_provider
        self._http.post(f"/entries/{entry_id}/translations/{quote(language)}", json=body)

    def get_status(self, entry_id: str, language: str) -> dict:
        return self._http.get(f"/entries/{entry_id}/translations/{quote(language)}/status")

    def get_stale_blocks(self, entry_id: str, language: str) -> list[dict]:
        return self._http.get(f"/entries/{entry_id}/translations/{quote(language)}/stale-blocks")

    def mark_up_to_date(self, entry_id: str, language: str) -> None:
        self._http.put(f"/entries/{entry_id}/translations/{quote(language)}/mark-uptodate")

    def delete(self, entry_id: str, language: str) -> None:
        self._http.delete(f"/entries/{entry_id}/translations/{quote(language)}")


class AnalyticsResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def get_summary(self, entry_id: str) -> dict:
        return self._http.get(f"/analytics/entries/{entry_id}/summary")

    def get_events(self, entry_id: str, *, event_type: str | None = None, skip: int = 0, take: int = 50) -> list[dict]:
        path = f"/analytics/entries/{entry_id}/events?skip={skip}&take={take}"
        if event_type:
            path += f"&eventType={quote(event_type)}"
        return self._http.get(path)

    def report_time_spent(self, entry_id: str, seconds: int, language: str | None = None) -> None:
        body: dict[str, Any] = {"seconds": seconds}
        if language:
            body["language"] = language
        self._http.post(f"/analytics/entries/{entry_id}/time-spent", json=body)


class AIResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def search(self, *, query: str, mode: str | None = None, scope: str | None = None, hub_key: str | None = None, language: str | None = None, top_k: int | None = None, min_score: float | None = None, include_expired: bool | None = None) -> dict:
        body: dict[str, Any] = {"query": query}
        if mode: body["mode"] = mode
        if scope: body["scope"] = scope
        if hub_key: body["hubKey"] = hub_key
        if language: body["language"] = language
        if top_k is not None: body["topK"] = top_k
        if min_score is not None: body["minScore"] = min_score
        if include_expired is not None: body["includeExpired"] = include_expired
        return self._http.post("/ai/search", json=body)

    def create_conversation(self, title: str | None = None) -> dict:
        return self._http.post("/ai/conversations", json={"title": title})

    def list_conversations(self, include_archived: bool = False) -> list[dict]:
        return self._http.get(f"/ai/conversations?includeArchived={str(include_archived).lower()}")

    def get_conversation(self, conversation_id: str) -> dict:
        return self._http.get(f"/ai/conversations/{conversation_id}")

    def delete_conversation(self, conversation_id: str) -> None:
        self._http.delete(f"/ai/conversations/{conversation_id}")

    def send_message(self, conversation_id: str, *, content: str, hub_key: str | None = None, language: str | None = None) -> dict:
        body: dict[str, Any] = {"content": content}
        if hub_key: body["hubKey"] = hub_key
        if language: body["language"] = language
        return self._http.post(f"/ai/conversations/{conversation_id}/messages", json=body)


class PortalResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def get_feed(self) -> dict:
        return self._http.get("/read/portal/feed")

    def get_pinned(self) -> list[dict]:
        return self._http.get("/read/portal/pinned")

    def get_popular(self, limit: int = 10) -> list[dict]:
        return self._http.get(f"/read/portal/popular?limit={limit}")

    def get_recently_viewed(self, limit: int = 8) -> list[dict]:
        return self._http.get(f"/read/portal/recently-viewed?limit={limit}")

    def get_recently_updated(self, limit: int = 10) -> list[dict]:
        return self._http.get(f"/read/portal/recently-updated?limit={limit}")

    def get_starred(self) -> list[dict]:
        return self._http.get("/read/portal/starred")

    def get_topics(self) -> list[dict]:
        return self._http.get("/read/topics")

    def get_topic(self, topic_key: str) -> dict:
        return self._http.get(f"/read/topics/{quote(topic_key)}")

    def get_content(self, topic_key: str, content_key: str, language: str | None = None) -> dict:
        path = f"/read/topics/{quote(topic_key)}/content/{quote(content_key)}"
        if language:
            path += f"?lang={quote(language)}"
        return self._http.get(path)

    def search(self, query: str, topic_key: str | None = None, limit: int = 20) -> list[dict]:
        path = f"/read/search?q={quote(query)}&limit={limit}"
        if topic_key:
            path += f"&topicKey={quote(topic_key)}"
        return self._http.get(path)


class SharingResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def create(self, content_key: str, expires_at: str | None = None) -> dict:
        body: dict[str, Any] = {}
        if expires_at:
            body["expiresAt"] = expires_at
        return self._http.post(f"/read/content/{quote(content_key)}/share", json=body)

    def list(self, content_key: str) -> list[dict]:
        return self._http.get(f"/read/content/{quote(content_key)}/share")

    def revoke(self, content_key: str, link_id: str) -> None:
        self._http.delete(f"/read/content/{quote(content_key)}/share/{link_id}")

    def get_shared_content(self, token: str, language: str | None = None) -> dict:
        path = f"/read/shared/{quote(token)}"
        if language:
            path += f"?lang={quote(language)}"
        return self._http.get(path)


class ExpiryTemplatesResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self, active_only: bool = True) -> list[dict]:
        return self._http.get(f"/expiry-templates?activeOnly={str(active_only).lower()}")

    def get_default(self) -> dict:
        return self._http.get("/expiry-templates/default")

    def get(self, template_id: str) -> dict:
        return self._http.get(f"/expiry-templates/{template_id}")

    def create(self, **kwargs: Any) -> dict:
        return self._http.post("/expiry-templates", json=_to_camel(kwargs))

    def update(self, template_id: str, **kwargs: Any) -> None:
        self._http.put(f"/expiry-templates/{template_id}", json=_to_camel(kwargs))

    def delete(self, template_id: str) -> None:
        self._http.delete(f"/expiry-templates/{template_id}")

    def set_default(self, template_id: str) -> None:
        self._http.post(f"/expiry-templates/{template_id}/set-default")


class TagsResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self) -> list[dict]:
        return self._http.get("/tags")

    def search(self, query: str) -> list[dict]:
        return self._http.get(f"/tags/search?q={quote(query)}")

    def get(self, tag_id: str) -> dict:
        return self._http.get(f"/tags/{tag_id}")

    def create(self, **kwargs: Any) -> dict:
        return self._http.post("/tags", json=_to_camel(kwargs))

    def update(self, tag_id: str, **kwargs: Any) -> None:
        self._http.put(f"/tags/{tag_id}", json=_to_camel(kwargs))

    def delete(self, tag_id: str) -> None:
        self._http.delete(f"/tags/{tag_id}")


class CategoriesResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self) -> list[dict]:
        return self._http.get("/categories")

    def get(self, category_id: str) -> dict:
        return self._http.get(f"/categories/{category_id}")

    def create(self, **kwargs: Any) -> dict:
        return self._http.post("/categories", json=_to_camel(kwargs))

    def update(self, category_id: str, **kwargs: Any) -> None:
        self._http.put(f"/categories/{category_id}", json=_to_camel(kwargs))

    def delete(self, category_id: str) -> None:
        self._http.delete(f"/categories/{category_id}")


class GlossariesResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self) -> list[dict]:
        return self._http.get("/admin/glossaries")

    def get(self, glossary_id: str) -> dict:
        return self._http.get(f"/admin/glossaries/{glossary_id}")

    def create(self, **kwargs: Any) -> dict:
        return self._http.post("/admin/glossaries", json=_to_camel(kwargs))

    def update(self, glossary_id: str, **kwargs: Any) -> None:
        self._http.put(f"/admin/glossaries/{glossary_id}", json=_to_camel(kwargs))

    def delete(self, glossary_id: str) -> None:
        self._http.delete(f"/admin/glossaries/{glossary_id}")


class LanguagesResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self) -> list[dict]:
        return self._http.get("/admin/languages")

    def list_enabled(self) -> list[dict]:
        return self._http.get("/admin/languages/enabled")

    def get_default(self) -> dict:
        return self._http.get("/admin/languages/default")

    def get(self, language_code: str) -> dict:
        return self._http.get(f"/admin/languages/{quote(language_code)}")

    def create(self, **kwargs: Any) -> None:
        self._http.post("/admin/languages", json=_to_camel(kwargs))

    def update(self, language_code: str, **kwargs: Any) -> None:
        self._http.put(f"/admin/languages/{quote(language_code)}", json=_to_camel(kwargs))

    def set_default(self, language_code: str) -> None:
        self._http.put(f"/admin/languages/{quote(language_code)}/set-default")

    def delete(self, language_code: str) -> None:
        self._http.delete(f"/admin/languages/{quote(language_code)}")


class PluginsResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self) -> list[dict]:
        return self._http.get("/plugins")

    def get(self, plugin_id: str) -> dict:
        return self._http.get(f"/plugins/{quote(plugin_id)}")

    def enable(self, plugin_id: str) -> None:
        self._http.put(f"/plugins/{quote(plugin_id)}/enable")

    def disable(self, plugin_id: str) -> None:
        self._http.put(f"/plugins/{quote(plugin_id)}/disable")

    def list_translation_providers(self) -> list[dict]:
        return self._http.get("/plugins/translation-providers")


class UsersResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def get_me(self) -> dict:
        return self._http.get("/users/me")

    def list(self) -> list[dict]:
        return self._http.get("/users")

    def set_preferred_language(self, language_code: str) -> None:
        self._http.put("/users/me/preferred-language", json={"languageCode": language_code})

    def clear_preferred_language(self) -> None:
        self._http.delete("/users/me/preferred-language")

    def invite(self, email: str, role: str = "Member") -> None:
        self._http.post("/users/invite", json={"email": email, "role": role})

    def list_invitations(self) -> list[dict]:
        return self._http.get("/users/invitations")


class GroupsResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self) -> list[dict]:
        return self._http.get("/groups")

    def create(self, **kwargs: Any) -> dict:
        return self._http.post("/groups", json=_to_camel(kwargs))

    def update(self, group_id: str, **kwargs: Any) -> None:
        self._http.put(f"/groups/{group_id}", json=_to_camel(kwargs))

    def delete(self, group_id: str) -> None:
        self._http.delete(f"/groups/{group_id}")


class NotificationsResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def get_expiry_warnings(self) -> list[dict]:
        return self._http.get("/notifications/expiry-warnings")

    def acknowledge(self, notification_id: str) -> None:
        self._http.post(f"/notifications/{notification_id}/acknowledge")

    def bulk_renew(self, entry_ids: list[str]) -> None:
        self._http.post("/notifications/bulk-renew", json={"entryIds": entry_ids})


class FreshnessResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def get_score(self, entry_id: str) -> dict:
        return self._http.get(f"/entries/{entry_id}/freshness")

    def get_signals(self, entry_id: str) -> list[dict]:
        return self._http.get(f"/entries/{entry_id}/freshness/signals")

    def recalculate(self, entry_id: str) -> None:
        self._http.post(f"/entries/{entry_id}/freshness/recalculate")

    def get_personal_dashboard(self) -> dict:
        return self._http.get("/expiry-dashboard/me")


class BillingResource:
    def __init__(self, http: Any) -> None:
        self._http = http

    def get_subscription(self) -> dict:
        return self._http.get("/billing/subscription")

    def get_usage(self) -> dict:
        return self._http.get("/billing/usage")


def _to_camel(d: dict[str, Any]) -> dict[str, Any]:
    """Convert snake_case keys to camelCase."""
    result = {}
    for k, v in d.items():
        parts = k.split("_")
        camel = parts[0] + "".join(p.capitalize() for p in parts[1:])
        result[camel] = v
    return result
