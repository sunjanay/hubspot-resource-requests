#!/usr/bin/env python3
"""
Vercel Entry Point for HubSpot Ticket Dashboard

This file serves as the entry point for Vercel deployment.
"""

from dashboard import app

# Vercel needs this to be the entry point
if __name__ == "__main__":
    app.run()

# Export the Flask app for Vercel
application = app