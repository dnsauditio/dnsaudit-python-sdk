import os
import asyncio
from dnsaudit import Client, AsyncClient
import json

api_key = "dns_tt22vs2d7xrprnrb7759"
os.environ["DNSAUDIT_API_KEY"] = api_key

def sync_test():
    print("--- SYNCHRONOUS TEST ---")
    with Client() as client:
        # 1. Clear cache and scan
        print("Scanning example.com...")
        res = client.scan("example.com", no_cache=True)
        print(f"Sync Scan Result: Grade {res.get('grade', {}).get('grade')}, Score {res.get('grade', {}).get('score')}")
        
        # 2. History
        history = client.get_history(limit=2)
        print(f"Sync History Count: {len(history.get('scans', []))}")

async def async_test():
    print("\n--- ASYNCHRONOUS TEST ---")
    async with AsyncClient() as client:
        print("Scanning example.com asynchronously...")
        res = await client.scan("example.com", no_cache=True)
        print(f"Async Scan Result: Grade {res.get('grade', {}).get('grade')}, Score {res.get('grade', {}).get('score')}")

if __name__ == "__main__":
    sync_test()
    asyncio.run(async_test())
