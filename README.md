# Rasepi Python SDK

Official Python client library for the [Rasepi API](https://rasepi.com) — a multilingual-first collaborative documentation platform with forced expiry and plugin architecture.

[![PyPI](https://img.shields.io/pypi/v/rasepi.svg)](https://pypi.org/project/rasepi/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

## Installation

```bash
pip install rasepi
```

## Quick Start

```python
from rasepi import RasepiClient

# Create client with API token
client = RasepiClient(
    base_url="https://your-instance.rasepi.com",
    access_token="your-access-token"
)

# List hubs
hubs = client.hubs.list()
for hub in hubs:
    print(f"{hub['name']} ({hub['key']})")

# Get an entry
entry = client.entries.get(entry_id)
print(entry["title"])

# Create a new entry
new_entry = client.entries.create(
    hub_key="engineering",
    key="getting-started",
    title="Getting Started Guide",
    content="<p>Hello world</p>",
    original_language="en",
    expiry_days=90
)
```

## Authentication

### OAuth 2.0 Flow

```python
from rasepi import RasepiClient

client = RasepiClient(base_url="https://your-instance.rasepi.com")

# Step 1: Get the OAuth login URL
login_url = client.auth.get_login_url("google", redirect_uri="https://your-app.com/callback")

# Step 2: After user completes OAuth, exchange the code
tokens = client.auth.exchange_code(auth_code)
# Client automatically stores and uses the tokens

# Step 3: Tokens are refreshed automatically when expired
```

### Token Refresh

```python
# Manual refresh
tokens = client.auth.refresh_token(refresh_token)
```

### Development Token

```python
client = RasepiClient(
    base_url="http://localhost:5000",
    dev_token=("tenant-id", "user-id")
)
```

## API Reference

### Hubs

```python
# List all accessible hubs
hubs = client.hubs.list()

# Get a hub by key
hub = client.hubs.get("engineering")

# Create a hub
hub = client.hubs.create(
    key="engineering",
    name="Engineering",
    default_expiry_days=90,
    icon="mdi-code-braces",
    icon_color="#4CAF50"
)

# Update a hub
client.hubs.update("engineering", name="Engineering Docs", default_expiry_days=120)

# Delete a hub
client.hubs.delete("engineering")

# Transfer ownership
client.hubs.transfer_ownership("engineering", new_owner_id)
```

### Entries

```python
# List entries in a hub
entries = client.entries.list_by_hub("engineering")

# Get entry by ID
entry = client.entries.get(entry_id)

# Create entry
entry = client.entries.create(
    hub_key="engineering",
    key="getting-started",
    title="Getting Started",
    content="<p>Hello</p>",
    original_language="en",
    expiry_days=90
)

# Update entry
client.entries.update(entry_id, title="Updated Title", content="<p>Updated</p>")

# Publish entry
client.entries.publish(entry_id)

# Renew entry expiry
client.entries.renew(entry_id)

# Delete entry
client.entries.delete(entry_id)
```

### Translations

```python
# List translations
translations = client.translations.list(entry_id)

# Get specific translation
translation = client.translations.get(entry_id, "de")

# Create/update translation
client.translations.create(entry_id, "de",
    title="Erste Schritte",
    content="<p>Hallo Welt</p>",
    use_auto_translation=True,
    translation_provider="deepl"
)

# Get translation status
status = client.translations.get_status(entry_id, "de")

# Get stale blocks
stale = client.translations.get_stale_blocks(entry_id, "de")

# Mark translation as up-to-date
client.translations.mark_up_to_date(entry_id, "de")
```

### Analytics

```python
# Get entry analytics summary
summary = client.analytics.get_summary(entry_id)

# Get activity events (paginated)
events = client.analytics.get_events(entry_id, skip=0, take=50)

# Report time spent
client.analytics.report_time_spent(entry_id, seconds=120)
```

### AI & Search

```python
# Semantic search
results = client.ai.search(
    query="how to deploy",
    mode="hybrid",
    top_k=20
)

# Agent conversations
conversation = client.ai.create_conversation(title="My Question")
response = client.ai.send_message(
    conversation["id"],
    content="How do I set up CI/CD?",
    hub_key="engineering"
)
```

### Knowledge Portal

```python
# Get portal feed
feed = client.portal.get_feed()

# Get topics
topics = client.portal.get_topics()

# Get content
content = client.portal.get_content("engineering", "getting-started", language="en")

# Search
results = client.portal.search("deployment guide")
```

### Sharing

```python
from datetime import datetime, timedelta

# Create share link
link = client.sharing.create("getting-started",
    expires_at=(datetime.utcnow() + timedelta(days=7)).isoformat()
)

# List share links
links = client.sharing.list("getting-started")

# Revoke share link
client.sharing.revoke("getting-started", link_id)
```

## Error Handling

```python
from rasepi import RasepiApiError

try:
    hub = client.hubs.get("non-existent")
except RasepiApiError as e:
    if e.status_code == 404:
        print("Hub not found")
    elif e.status_code == 403:
        print("Access denied")
    else:
        print(f"API error {e.status_code}: {e.message}")
```

## Async Support

```python
from rasepi import AsyncRasepiClient

client = AsyncRasepiClient(
    base_url="https://your-instance.rasepi.com",
    access_token="your-access-token"
)

hubs = await client.hubs.list()
```

## Requirements

- Python 3.10+
- `httpx` for HTTP requests

## License

MIT — see [LICENSE](LICENSE) for details.
