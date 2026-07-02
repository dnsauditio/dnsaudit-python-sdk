import os
from dnsaudit import Client, DNSAuditError

api_key = "valid_api_key_here"  # Replace with your actual API key

print(f"Initializing DNSAudit SDK with API Key: {api_key[:8]}...")

try:
    # This automatically instantiates the connection pool
    with Client(api_key=api_key) as client:
        print("Scanning example.com...")
        
        # This calls the live API using the Python library we just built
        result = client.scan("example.com")
        
        print(result)  # Print the raw result for debugging purposes
        grade = result.get('grade', {}).get('grade')
        score = result.get('grade', {}).get('score')
        
        print("\n--- Scan Results ---")
        print(f"Domain: example.com")
        print(f"Security Grade: {grade}")
        print(f"Security Score: {score}")
        print("--------------------\n")
        
except DNSAuditError as e:
    print(f"An error occurred: {e}")
