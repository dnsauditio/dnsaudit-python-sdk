import os
from dnsaudit import Client, DNSAuditError

# Initialize the client with your provided API key
api_key = "dns_tt22vs2d7xrprnrb7759"

print(f"Initializing DNSAudit SDK with API Key: {api_key[:8]}...")

try:
    with Client(api_key=api_key) as client:
        # Run a scan on example.com
        print("Scanning example.com...")
        result = client.scan("example.com")
        
        grade = result.get('grade', {}).get('grade')
        score = result.get('grade', {}).get('score')
        
        print("\n--- Scan Results ---")
        print(f"Domain: example.com")
        print(f"Security Grade: {grade}")
        print(f"Security Score: {score}")
        print("--------------------\n")
        
except DNSAuditError as e:
    print(f"An error occurred: {e}")
