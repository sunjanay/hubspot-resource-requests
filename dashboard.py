#!/usr/bin/env python3
"""
HubSpot Ticket Dashboard

Interactive web dashboard for visualizing HubSpot ticket requests and analytics.
"""

import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
import pandas as pd
import plotly
import plotly.graph_objects as go
import plotly.express as px
from flask import Flask, render_template, jsonify, request
from dotenv import load_dotenv

from hubspot_integration.client import HubSpotClient
from hubspot_integration.models import Ticket, TicketSearchResult

load_dotenv()

app = Flask(__name__)

class TicketDashboard:
    """Dashboard controller for HubSpot tickets."""
    
    def __init__(self):
        """Initialize the dashboard with HubSpot client."""
        self.client = HubSpotClient()
        
    def get_all_tickets_data(self) -> List[Dict[str, Any]]:
        """Fetch all tickets from HubSpot with comprehensive data."""
        all_tickets = []
        after = None
        
        # Properties to fetch for comprehensive dashboard
        properties = [
            'subject', 'content', 'hs_pipeline_stage', 'hs_ticket_priority',
            'source_type', 'hs_ticket_category', 'hubspot_owner_id',
            'hs_primary_contact_id', 'createdate', 'hs_lastmodifieddate',
            'closed_date', 'time_to_close', 'hs_time_to_first_response',
            'service_provided'
        ]
        
        try:
            while True:
                response = self.client.get_all_tickets(
                    properties=properties,
                    limit=100,
                    after=after
                )
                
                tickets = [Ticket.from_api_response(ticket) for ticket in response.get('results', [])]
                all_tickets.extend([ticket.__dict__ for ticket in tickets])
                
                # Check for pagination
                paging = response.get('paging', {})
                if 'next' not in paging:
                    break
                after = paging['next']['after']
                
        except Exception as e:
            print(f"Error fetching tickets: {e}")
            return []
            
        return all_tickets
    
    def create_osw_process_chart(self, tickets_data: List[Dict]) -> str:
        """Create a modern bar chart showing tickets in process with OSW."""
        df = pd.DataFrame(tickets_data)
        if df.empty:
            return "{}"
            
        # Filter for OSW tickets
        osw_count = len(df[df['status'] == 'IN_PROCESS_OSW'])
        
        fig = go.Figure(data=[
            go.Bar(
                x=['OSW'],
                y=[osw_count], 
                marker=dict(
                    color='#1E5F99',
                    cornerradius=8,
                    line=dict(width=0)
                ),
                text=[str(osw_count)],
                textposition='outside',
                textfont=dict(size=14, weight='bold', color='#0f172a'),
                width=0.5
            )
        ])
        fig.update_layout(
            height=220,
            showlegend=False,
            margin=dict(l=20, r=20, t=10, b=40),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="system-ui, sans-serif"),
            xaxis=dict(
                fixedrange=True,
                showgrid=False,
                showline=False,
                zeroline=False,
                tickfont=dict(size=12, color='#64748b')
            ),
            yaxis=dict(
                fixedrange=True,
                showgrid=True,
                gridcolor='rgba(226, 232, 240, 0.5)',
                showline=False,
                zeroline=False,
                tickfont=dict(size=10, color='#94a3b8')
            )
        )
        
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    def create_employment_staffmark_chart(self, tickets_data: List[Dict]) -> str:
        """Create a modern bar chart showing Employment Support and Staffmark process tickets."""
        df = pd.DataFrame(tickets_data)
        if df.empty:
            return "{}"
            
        # Count tickets for each category
        employment_count = len(df[df['status'] == 'EMPLOYMENT_SUPPORT'])
        staffmark_count = len(df[df['status'] == 'IN_PROCESS_STAFFMARK'])
        
        fig = go.Figure(data=[
            go.Bar(
                x=['Employment', 'Staffmark'], 
                y=[employment_count, staffmark_count],
                marker=dict(
                    color=['#F39C12', '#27AE60'],
                    cornerradius=8,
                    line=dict(width=0)
                ),
                text=[str(employment_count), str(staffmark_count)], 
                textposition='outside',
                textfont=dict(size=14, weight='bold', color='#0f172a'),
                width=0.6
            )
        ])
        fig.update_layout(
            height=220,
            showlegend=False,
            margin=dict(l=20, r=20, t=10, b=40),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="system-ui, sans-serif"),
            xaxis=dict(
                fixedrange=True,
                showgrid=False,
                showline=False,
                zeroline=False,
                tickfont=dict(size=12, color='#64748b')
            ),
            yaxis=dict(
                fixedrange=True,
                showgrid=True,
                gridcolor='rgba(226, 232, 240, 0.5)',
                showline=False,
                zeroline=False,
                tickfont=dict(size=10, color='#94a3b8')
            )
        )
        
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    def create_service_provided_chart(self, tickets_data: List[Dict]) -> str:
        """Create a pie chart showing distribution of services provided."""
        df = pd.DataFrame(tickets_data)
        if df.empty:
            return "{}"
            
        # Count services provided
        service_counts = df['service_provided'].value_counts()
        
        # Filter out None/NaN values
        service_counts = service_counts.dropna()
        
        if service_counts.empty:
            return "{}"
        
        # Create color palette - different colors for each service
        colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#06B6D4', '#84CC16', '#F97316', '#EC4899', '#14B8A6']
        
        fig = go.Figure(data=[
            go.Pie(
                labels=service_counts.index.tolist(),
                values=service_counts.values.tolist(),
                hole=0.4,
                marker=dict(
                    colors=colors[:len(service_counts)],
                    line=dict(color='#FFFFFF', width=2)
                ),
                textinfo='none',
                showlegend=True
            )
        ])
        
        fig.update_layout(
            showlegend=True,
            legend=dict(
                orientation="h",
                yanchor="top",
                y=-0.15,
                xanchor="center",
                x=0.5,
                font=dict(size=9),
                itemsizing="constant",
                itemclick="toggleothers"
            ),
            margin=dict(l=10, r=10, t=10, b=70),
            autosize=True,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="system-ui, sans-serif")
        )
        
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    def create_resource_support_chart(self, tickets_data: List[Dict]) -> str:
        """Create a modern chart for Resource Support workflow."""
        df = pd.DataFrame(tickets_data)
        if df.empty:
            return "{}"
            
        # Count tickets for workflow stages
        resource_support = len(df[df['status'] == 'RESOURCE_SUPPORT'])
        waiting_response = len(df[df['status'] == 'WAITING_FOR_RESPONSE'])
        
        fig = go.Figure(data=[
            go.Bar(
                x=['Resource', 'Waiting'], 
                y=[resource_support, waiting_response],
                marker=dict(
                    color=['#E74C3C', '#D6E9F5'],
                    cornerradius=8,
                    line=dict(width=0)
                ),
                text=[str(resource_support), str(waiting_response)], 
                textposition='outside',
                textfont=dict(size=14, weight='bold', color='#0f172a'),
                width=0.6
            )
        ])
        fig.update_layout(
            height=180,
            showlegend=False,
            margin=dict(l=15, r=15, t=5, b=25),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family="system-ui, sans-serif"),
            xaxis=dict(
                fixedrange=True,
                showgrid=False,
                showline=False,
                zeroline=False,
                tickfont=dict(size=11, color='#64748b')
            ),
            yaxis=dict(
                fixedrange=True,
                showgrid=True,
                gridcolor='rgba(226, 232, 240, 0.5)',
                showline=False,
                zeroline=False,
                tickfont=dict(size=9, color='#94a3b8')
            )
        )
        
        return json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    
    def get_new_tickets_this_week(self, tickets_data: List[Dict]) -> int:
        """Calculate number of tickets created this week."""
        if not tickets_data:
            return 0
        
        df = pd.DataFrame(tickets_data)
        
        # Get current date and start of this week (Monday)
        from datetime import datetime, timedelta
        today = datetime.now()
        start_of_week = today - timedelta(days=today.weekday())
        start_of_week = start_of_week.replace(hour=0, minute=0, second=0, microsecond=0)
        
        # Convert created_at to datetime
        df['created_datetime'] = pd.to_datetime(df['created_at'], errors='coerce')
        
        # Filter tickets created this week
        this_week_tickets = df[df['created_datetime'] >= start_of_week]
        
        return len(this_week_tickets)
    
    def get_dashboard_stats(self, tickets_data: List[Dict]) -> Dict[str, Any]:
        """Calculate key dashboard statistics."""
        if not tickets_data:
            return {
                'total_tickets': 0,
                'open_tickets': 0,
                'closed_tickets': 0,
                'new_tickets_this_week': 0,
                'osw_count': 0,
                'staffmark_count': 0
            }
        
        df = pd.DataFrame(tickets_data)
        
        total_tickets = len(df)
        open_tickets = len(df[df['status'].isin(['NEW', 'BACKLOG', 'RESOURCE_SUPPORT', 'EMPLOYMENT_SUPPORT', 'IN_PROCESS_STAFFMARK', 'IN_PROCESS_OSW', 'WAITING_FOR_RESPONSE'])])
        closed_tickets = len(df[df['status'].isin(['CLOSED', 'COMPLETED', 'ARCHIVED'])])
        
        # Get specific counts
        osw_count = len(df[df['status'] == 'IN_PROCESS_OSW'])
        staffmark_count = len(df[df['status'] == 'IN_PROCESS_STAFFMARK'])
        
        # Get new tickets this week
        new_tickets_this_week = self.get_new_tickets_this_week(tickets_data)
        
        return {
            'total_tickets': total_tickets,
            'open_tickets': open_tickets,
            'closed_tickets': closed_tickets,
            'new_tickets_this_week': new_tickets_this_week,
            'osw_count': osw_count,
            'staffmark_count': staffmark_count
        }

# Initialize dashboard
dashboard = TicketDashboard()

@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('dashboard.html')

@app.route('/debug')
def debug():
    """Debug page to test connectivity and components."""
    return render_template('debug.html')

@app.route('/api/dashboard-data')
def get_dashboard_data():
    """API endpoint to fetch all dashboard data."""
    try:
        tickets_data = dashboard.get_all_tickets_data()
        
        return jsonify({
            'success': True,
            'stats': dashboard.get_dashboard_stats(tickets_data),
            'charts': {
                'resource_support': dashboard.create_resource_support_chart(tickets_data),
                'service_provided': dashboard.create_service_provided_chart(tickets_data)
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/tickets')
def get_tickets():
    """API endpoint to fetch tickets with optional filtering."""
    try:
        status_filter = request.args.get('status')
        priority_filter = request.args.get('priority')
        limit = int(request.args.get('limit', 50))
        
        # Build search filters
        filters = []
        if status_filter:
            filters.append({
                'propertyName': 'hs_ticket_status',
                'operator': 'EQ',
                'value': status_filter
            })
        if priority_filter:
            filters.append({
                'propertyName': 'hs_ticket_priority',
                'operator': 'EQ',
                'value': priority_filter
            })
        
        # Add filter for recent tickets (last 30 days)
        from datetime import datetime, timedelta
        thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        
        recent_filter = {
            'propertyName': 'createdate',
            'operator': 'GTE',
            'value': thirty_days_ago
        }
        
        if filters:
            filters.append(recent_filter)
        else:
            filters = [recent_filter]
        
        response = dashboard.client.search_tickets(
            filters=filters,
            properties=['subject', 'hs_pipeline_stage', 'hs_ticket_priority', 'createdate', 'hs_ticket_category', 'closed_date'],
            limit=limit,
            sorts=[{'propertyName': 'createdate', 'direction': 'DESCENDING'}]
        )
        
        tickets = [Ticket.from_api_response(ticket).__dict__ for ticket in response.get('results', [])]
        
        return jsonify({
            'success': True,
            'tickets': tickets,
            'total': len(tickets)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8080)