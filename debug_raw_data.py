#!/usr/bin/env python3
"""
Debug raw ticket data to see date format issues
"""

from hubspot_integration.client import HubSpotClient
from dotenv import load_dotenv

load_dotenv()

def main():
    client = HubSpotClient()
    
    print("🔍 Getting raw ticket data...")
    
    # Get a few tickets with all date-related properties
    response = client.get_all_tickets(
        properties=[
            'subject', 'createdate', 'hs_lastmodifieddate', 'closed_date', 
            'hs_pipeline_stage', 'hs_ticket_priority', 'hs_ticket_category'
        ],
        limit=10
    )
    
    tickets = response.get('results', [])
    print(f"📊 Got {len(tickets)} tickets")
    
    for i, ticket in enumerate(tickets[:3]):
        print(f"\n=== TICKET {i+1} ===")
        print(f"ID: {ticket.get('id')}")
        print(f"Subject: {ticket.get('properties', {}).get('subject')}")
        
        properties = ticket.get('properties', {})
        print("Properties:")
        for prop, value in properties.items():
            if 'date' in prop.lower() or prop in ['createdate']:
                print(f"  {prop}: {value} (type: {type(value)})")

if __name__ == "__main__":
    main()