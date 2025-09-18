#!/usr/bin/env python3
"""
Debug dashboard data to see what's wrong with status distribution and dates
"""

from dashboard import TicketDashboard
import pandas as pd

def main():
    dashboard = TicketDashboard()
    
    print("🔍 Debugging dashboard data...")
    
    # Get raw tickets data
    tickets_data = dashboard.get_all_tickets_data()
    print(f"📊 Total tickets fetched: {len(tickets_data)}")
    
    if tickets_data:
        df = pd.DataFrame(tickets_data)
        
        # Check status distribution
        print("\n=== STATUS ANALYSIS ===")
        print("Status value counts:")
        status_counts = df['status'].value_counts()
        print(status_counts)
        
        print(f"\nUnique statuses: {df['status'].unique().tolist()}")
        print(f"Null statuses: {df['status'].isnull().sum()}")
        
        # Check dates
        print("\n=== DATE ANALYSIS ===")
        print("Created at sample values:")
        print(df['created_at'].head(10))
        print(f"Null created_at: {df['created_at'].isnull().sum()}")
        print(f"Created_at type: {type(df['created_at'].iloc[0])}")
        
        # Check recent tickets data
        print("\n=== RECENT TICKETS SAMPLE ===")
        recent = df.head(3)[['subject', 'status', 'priority', 'created_at']]
        for idx, row in recent.iterrows():
            print(f"Subject: {row['subject']}")
            print(f"Status: {row['status']}")
            print(f"Priority: {row['priority']}")
            print(f"Created: {row['created_at']} (type: {type(row['created_at'])})")
            print("-" * 40)
            
    else:
        print("❌ No tickets data received")

if __name__ == "__main__":
    main()