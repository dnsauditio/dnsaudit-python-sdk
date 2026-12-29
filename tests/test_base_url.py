import asyncio
import os
import unittest
from unittest.mock import patch

import httpx

from dnsaudit import AsyncClient, Client

DEFAULT = "https://dnsaudit.io/api"


def recorder(seen):
    def handler(request):
        seen.append(str(request.url))
        return httpx.Response(200, json={"domain": "example.com"})
    return handler


class TestBaseUrl(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ)
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("DNSAUDIT_BASE_URL", None)

    def test_default(self):
        self.assertEqual(Client(api_key="k").base_url, DEFAULT)
        self.assertEqual(AsyncClient(api_key="k").base_url, DEFAULT)

    def test_env_and_argument(self):
        os.environ["DNSAUDIT_BASE_URL"] = "https://env.example/api/"
        for cls in (Client, AsyncClient):
            self.assertEqual(cls(api_key="k").base_url, "https://env.example/api")
            self.assertEqual(cls(api_key="k", base_url="https://arg.example").base_url, "https://arg.example")

    def test_empty_env_uses_default(self):
        os.environ["DNSAUDIT_BASE_URL"] = ""
        self.assertEqual(Client(api_key="k").base_url, DEFAULT)

    def test_subclass_override_still_works(self):
        class Custom(Client):
            BASE_URL = "https://custom.example/api"
        self.assertEqual(Custom(api_key="k").base_url, "https://custom.example/api")

    def test_rejects_unsafe_urls(self):
        for bad in ("http://dnsaudit.io/api", "dnsaudit.io/api", "ftp://dnsaudit.io", "https://", "http://localhost.evil.example"):
            with self.assertRaises(ValueError, msg=bad):
                Client(api_key="k", base_url=bad)
        self.assertEqual(Client(api_key="k", base_url="http://localhost:5000/api").base_url, "http://localhost:5000/api")

    def test_every_method_uses_it(self):
        seen = []
        c = Client(api_key="k", base_url="https://api.example")
        c.client = httpx.Client(transport=httpx.MockTransport(recorder(seen)))
        c.scan("example.com", no_cache=True); c.get_history(); c.export_json("example.com"); c.export_pdf("example.com")
        self.assertEqual(len(seen), 5)
        self.assertTrue(all(u.startswith("https://api.example/") for u in seen), seen)

    def test_every_async_method_uses_it(self):
        seen = []

        async def run():
            c = AsyncClient(api_key="k", base_url="https://api.example")
            c.client = httpx.AsyncClient(transport=httpx.MockTransport(recorder(seen)))
            await c.scan("example.com", no_cache=True)
            await c.get_history()
            await c.export_json("example.com")
            await c.export_pdf("example.com")
        asyncio.run(run())
        self.assertEqual(len(seen), 5)
        self.assertTrue(all(u.startswith("https://api.example/") for u in seen), seen)


if __name__ == "__main__":
    unittest.main()
