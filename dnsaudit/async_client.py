import os
import asyncio
import httpx
from urllib.parse import quote

from ._config import resolve_base_url
from .exceptions import AuthenticationError, RateLimitError, APIError

class AsyncClient:
    """Asynchronous Client for the DNSAudit.io API."""
    
    BASE_URL = "https://dnsaudit.io/api"

    def __init__(self, api_key: str = None, timeout: int = 120, base_url: str = None):
        self.api_key = api_key or os.getenv("DNSAUDIT_API_KEY")
        if not self.api_key:
            raise AuthenticationError("API key is required. Pass it to the AsyncClient or set DNSAUDIT_API_KEY.")

        self.base_url = resolve_base_url(base_url, self.BASE_URL)

        self.client = httpx.AsyncClient(
            timeout=timeout,
            headers={
                "X-API-Key": self.api_key,
                "User-Agent": "dnsaudit-python-sdk/1.1"
            }
        )

    async def _handle_response(self, response: httpx.Response, request_coro_func, *args, **kwargs):
        if response.status_code == 429:
            try:
                data = response.json()
                retry_after = data.get("retryAfter")
                if retry_after and retry_after > 0:
                    await asyncio.sleep(retry_after)
                    # Retry once
                    retry_resp = await request_coro_func(*args, **kwargs)
                    return self._check_errors(retry_resp)
            except Exception:
                pass
            raise RateLimitError("Rate limit exceeded.")
            
        return self._check_errors(response)

    def _check_errors(self, response: httpx.Response):
        if response.status_code >= 400:
            try:
                data = response.json()
                error_msg = data.get("error", "API Error")
                message = data.get("message", response.text)
                raise APIError(f"{error_msg}: {message}", status_code=response.status_code, payload=data)
            except ValueError:
                raise APIError(f"HTTP {response.status_code}: {response.text}", status_code=response.status_code)
        return response

    async def clear_cache(self, domain: str) -> None:
        """Silently clear the cache for a domain."""
        url = f"{self.base_url}/v1/cache/clear/{quote(domain)}"
        try:
            resp = await self.client.post(url)
            await self._handle_response(resp, self.client.post, url)
        except Exception:
            pass

    async def scan(self, domain: str, no_cache: bool = False) -> dict:
        """Run a DNS security scan on a domain asynchronously."""
        if no_cache:
            await self.clear_cache(domain)
            
        url = f"{self.base_url}/v1/scan?domain={quote(domain)}"
        resp = await self._handle_response(await self.client.get(url), self.client.get, url)
        return resp.json()

    async def get_history(self, limit: int = 10) -> dict:
        """Fetch recent scan history asynchronously."""
        url = f"{self.base_url}/v1/scan-history?limit={limit}"
        resp = await self._handle_response(await self.client.get(url), self.client.get, url)
        return resp.json()

    async def export_json(self, domain: str) -> dict:
        """Export full scan results as JSON asynchronously."""
        url = f"{self.base_url}/export/json/{quote(domain)}"
        resp = await self._handle_response(await self.client.get(url), self.client.get, url)
        return resp.json()

    async def export_pdf(self, domain: str) -> bytes:
        """Export full scan results as a PDF asynchronously."""
        url = f"{self.base_url}/export/pdf/{quote(domain)}?format=detailed"
        resp = await self._handle_response(await self.client.get(url), self.client.get, url)
        return resp.content

    async def close(self):
        await self.client.aclose()
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
