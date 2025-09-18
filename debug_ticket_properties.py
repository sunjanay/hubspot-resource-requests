#!/usr/bin/env python3
"""
Debug script to check available ticket properties in HubSpot
"""

from hubspot_integration.client import HubSpotClient
from dotenv import load_dotenv

load_dotenv()

def main():
    client = HubSpotClient()
    
    print("🔍 Checking available ticket properties...")
    try:
        props_response = client.get_ticket_properties()
        properties = props_response.get('results', [])
        
        print(f"\n📊 Found {len(properties)} ticket properties:")
        print("-" * 60)
        
        # Filter for relevant properties
        relevant_props = []
        for prop in properties:
            name = prop.get('name', '')
            label = prop.get('label', '')
            
            # Look for status, priority, category, date properties
            if any(keyword in name.lower() for keyword in ['status', 'priority', 'category', 'date', 'source', 'contact']):
                relevant_props.append({
                    'name': name,
                    'label': label,
                    'type': prop.get('type', ''),
                    'description': prop.get('description', '')[:100] + '...' if prop.get('description', '') else ''
                })
        
        # Sort by relevance
        relevant_props.sort(key=lambda x: x['name'])
        
        for prop in relevant_props:
            print(f"Name: {prop['name']}")
            print(f"  Label: {prop['label']}")
            print(f"  Type: {prop['type']}")
            if prop['description']:
                print(f"  Description: {prop['description']}")
            print()
            
    except Exception as e:
        print(f"❌ Error: {e}")

    # Also test getting a single ticket with all default properties
    print("\n🎫 Testing single ticket with all properties...")
    try:
        tickets_response = client.get_all_tickets(limit=1)
        if tickets_response.get('results'):
            ticket = tickets_response['results'][0]
            print(f"\n📋 Sample ticket properties:")
            properties = ticket.get('properties', {})
            for prop_name, prop_value in sorted(properties.items()):
                if prop_value is not None:
                    print(f"  {prop_name}: {prop_value}")
                    
    except Exception as e:
        print(f"❌ Error getting sample ticket: {e}")

if __name__ == "__main__":
    main()