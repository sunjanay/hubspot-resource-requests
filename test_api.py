#!/usr/bin/env python3
"""
HubSpot API Connectivity Test

This script tests your HubSpot API connection and permissions.
"""

import os
import requests
from dotenv import load_dotenv

load_dotenv()

def test_hubspot_api():
    """Test HubSpot API connectivity and permissions."""
    api_key = os.getenv("HUBSPOT_API_KEY")

    if not api_key:
        print("❌ No API key found in environment variables")
        return False

    print(f"🔑 Testing API key: {api_key[:10]}...")

    # Test 1: Basic API connectivity
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    test_urls = [
        ("Account Info", "https://api.hubapi.com/account-info/v3/details"),
        ("CRM Tickets", "https://api.hubapi.com/crm/v3/objects/tickets?limit=1"),
        ("CRM Contacts", "https://api.hubapi.com/crm/v3/objects/contacts?limit=1"),
        ("Ticket Properties", "https://api.hubapi.com/crm/v3/properties/tickets"),
    ]

    for test_name, url in test_urls:
        try:
            print(f"\n🧪 Testing {test_name}...")
            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                print(f"✅ {test_name}: SUCCESS")
                if 'results' in response.json():
                    results_count = len(response.json().get('results', []))
                    print(f"   Found {results_count} records")
            elif response.status_code == 403:
                print(f"🚫 {test_name}: PERMISSION DENIED")
                print(f"   Your app needs additional scopes for this endpoint")
            elif response.status_code == 404:
                print(f"❌ {test_name}: NOT FOUND")
                print(f"   Endpoint might not exist or API key is invalid")
            else:
                print(f"⚠️  {test_name}: HTTP {response.status_code}")
                print(f"   Response: {response.text[:200]}")

        except requests.exceptions.RequestException as e:
            print(f"❌ {test_name}: CONNECTION ERROR")
            print(f"   {str(e)}")

    return True

if __name__ == "__main__":
    print("🚀 HubSpot API Connectivity Test")
    print("=" * 40)
    test_hubspot_api()
    print("\n" + "=" * 40)
    print("💡 If you see 404 errors, check:")
    print("   1. API key is valid and not expired")
    print("   2. Private app has required CRM scopes")
    print("   3. HubSpot account has access to these features")