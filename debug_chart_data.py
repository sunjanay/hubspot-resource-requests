#!/usr/bin/env python3
"""
Debug the chart data creation to see why pie chart shows equal distribution
"""

import pandas as pd
from dashboard import TicketDashboard

def main():
    dashboard = TicketDashboard()
    
    print("🔍 Debugging chart data creation...")
    
    # Get tickets data
    tickets_data = dashboard.get_all_tickets_data()
    print(f"Total tickets: {len(tickets_data)}")
    
    if tickets_data:
        df = pd.DataFrame(tickets_data)
        
        # Check status distribution
        print("\n=== RAW STATUS COUNTS ===")
        status_counts = df['status'].value_counts()
        print("Value counts:")
        print(status_counts)
        print(f"Value counts type: {type(status_counts)}")
        print(f"Values: {status_counts.values}")
        print(f"Index: {status_counts.index}")
        
        # Test chart creation manually
        print("\n=== TESTING CHART CREATION ===")
        try:
            chart_json = dashboard.create_status_distribution_chart(tickets_data)
            print(f"Chart JSON length: {len(chart_json)}")
            print(f"Chart JSON preview: {chart_json[:200]}...")
        except Exception as e:
            print(f"Chart creation error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()