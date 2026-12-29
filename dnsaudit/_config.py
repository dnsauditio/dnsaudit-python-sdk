import os
from typing import Optional
from urllib.parse import urlsplit

_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


def resolve_base_url(base_url: Optional[str], default: str) -> str:
    """Return the API base URL: the argument, then DNSAUDIT_BASE_URL, then the default.

    The API key is sent on every request, so plain http is only accepted for a local host.
    """
    url = (base_url or os.getenv("DNSAUDIT_BASE_URL") or default).strip().rstrip("/")
    parts = urlsplit(url)
    is_local_http = parts.scheme == "http" and parts.hostname in _LOCAL_HOSTS
    if not parts.hostname or not (parts.scheme == "https" or is_local_http):
        raise ValueError(f"Invalid API base URL: {url!r}. Use an https URL, for example {default}")
    return url
