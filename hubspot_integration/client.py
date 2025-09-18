"""
HubSpot API Client

This module provides a client for interacting with the HubSpot API.
It handles authentication, request formatting, and response parsing.
"""
import os
import json
import logging
from typing import Dict, Any, Optional, List, Union
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class HubSpotClient:
    """A client for interacting with the HubSpot API."""
    
    BASE_URL = "https://api.hubapi.com"
    API_VERSION = "v3"
    
    def __init__(self, api_key: str = None):
        """Initialize the HubSpot client with an API key.
        
        Args:
            api_key: Your HubSpot API key. If not provided, will try to get from
                   HUBSPOT_API_KEY environment variable.
        """
        self.api_key = api_key or os.getenv("HUBSPOT_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key is required. Either pass it to the constructor or set "
                "the HUBSPOT_API_KEY environment variable."
            )
            
        # Set up a session with retry logic
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        """Create a requests session with retry logic."""
        session = requests.Session()
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST", "PUT", "DELETE"]
        )
        
        # Mount the retry strategy to all HTTP and HTTPS requests
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        return session
    
    def _get_headers(self) -> Dict[str, str]:
        """Get the default headers for API requests."""
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        data: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Make an HTTP request to the HubSpot API.
        
        Args:
            method: The HTTP method (GET, POST, PUT, DELETE, etc.)
            endpoint: The API endpoint (e.g., '/crm/v3/objects/contacts')
            params: Query parameters for the request
            data: Form data for the request
            json_data: JSON data for the request
            
        Returns:
            The parsed JSON response from the API
            
        Raises:
            requests.exceptions.RequestException: If the request fails
        """
        url = f"{self.BASE_URL}{endpoint}"
        
        # Handle different API key types
        if params is None:
            params = {}
        
        # Private app tokens (starting with 'pat-') use Bearer auth, not query params
        if not self.api_key.startswith('pat-'):
            if 'hapikey' not in params:
                params['hapikey'] = self.api_key
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                data=data,
                json=json_data,
                headers=self._get_headers(),
                timeout=30
            )
            
            # Log the request details for debugging
            logger.debug(
                "%s %s - Status: %s",
                method.upper(),
                url,
                response.status_code
            )
            
            # Raise an exception for HTTP errors
            response.raise_for_status()
            
            # Return the JSON response if available
            if response.text:
                return response.json()
            return {}
            
        except requests.exceptions.RequestException as e:
            logger.error("Request failed: %s", str(e))
            if hasattr(e, 'response') and e.response is not None:
                logger.error("Response: %s", e.response.text)
            raise

    # Contact-related methods will be added here
    def get_contact(self, contact_id: str, properties: List[str] = None) -> Dict[str, Any]:
        """Get a contact by ID.
        
        Args:
            contact_id: The ID of the contact to retrieve
            properties: List of contact properties to include in the response
            
        Returns:
            A dictionary containing the contact data
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/contacts/{contact_id}"
        params = {}
        
        if properties:
            params['properties'] = ','.join(properties)
            
        return self._make_request("GET", endpoint, params=params)
    
    def create_contact(self, properties: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new contact.
        
        Args:
            properties: A dictionary of contact properties
            
        Returns:
            A dictionary containing the created contact data
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/contacts"
        data = {"properties": properties}
        
        return self._make_request("POST", endpoint, json_data=data)
    
    def update_contact(
        self,
        contact_id: str,
        properties: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update an existing contact.
        
        Args:
            contact_id: The ID of the contact to update
            properties: A dictionary of contact properties to update
            
        Returns:
            A dictionary containing the updated contact data
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/contacts/{contact_id}"
        data = {"properties": properties}
        
        return self._make_request("PATCH", endpoint, json_data=data)
    
    def delete_contact(self, contact_id: str) -> bool:
        """Delete a contact.
        
        Args:
            contact_id: The ID of the contact to delete
            
        Returns:
            True if the contact was successfully deleted
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/contacts/{contact_id}"
        
        try:
            self._make_request("DELETE", endpoint)
            return True
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Contact {contact_id} not found")
                return False
            raise

    def search_contacts(
        self,
        query: str,
        properties: List[str] = None,
        limit: int = 10
    ) -> Dict[str, Any]:
        """Search for contacts using a query string.
        
        Args:
            query: The search query string
            properties: List of contact properties to include in the response
            limit: Maximum number of results to return (default: 10)
            
        Returns:
            A dictionary containing the search results
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/contacts/search"
        
        request_data = {
            "query": query,
            "limit": limit
        }
        
        if properties:
            request_data["properties"] = properties
            
        return self._make_request("POST", endpoint, json_data=request_data)

    # Ticket-related methods
    def get_ticket(self, ticket_id: str, properties: List[str] = None) -> Dict[str, Any]:
        """Get a ticket by ID.
        
        Args:
            ticket_id: The ID of the ticket to retrieve
            properties: List of ticket properties to include in the response
            
        Returns:
            A dictionary containing the ticket data
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/{ticket_id}"
        params = {}
        
        if properties:
            params['properties'] = ','.join(properties)
            
        return self._make_request("GET", endpoint, params=params)
    
    def create_ticket(self, properties: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new ticket.
        
        Args:
            properties: A dictionary of ticket properties
            
        Returns:
            A dictionary containing the created ticket data
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets"
        data = {"properties": properties}
        
        return self._make_request("POST", endpoint, json_data=data)
    
    def update_ticket(
        self,
        ticket_id: str,
        properties: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update an existing ticket.
        
        Args:
            ticket_id: The ID of the ticket to update
            properties: A dictionary of ticket properties to update
            
        Returns:
            A dictionary containing the updated ticket data
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/{ticket_id}"
        data = {"properties": properties}
        
        return self._make_request("PATCH", endpoint, json_data=data)
    
    def delete_ticket(self, ticket_id: str) -> bool:
        """Delete a ticket.
        
        Args:
            ticket_id: The ID of the ticket to delete
            
        Returns:
            True if the ticket was successfully deleted
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/{ticket_id}"
        
        try:
            self._make_request("DELETE", endpoint)
            return True
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Ticket {ticket_id} not found")
                return False
            raise

    def get_all_tickets(
        self,
        properties: List[str] = None,
        limit: int = 100,
        after: str = None
    ) -> Dict[str, Any]:
        """Get all tickets with pagination support.
        
        Args:
            properties: List of ticket properties to include in the response
            limit: Maximum number of tickets to return (default: 100, max: 100)
            after: Pagination cursor for next page
            
        Returns:
            A dictionary containing tickets and pagination info
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets"
        params = {"limit": min(limit, 100)}
        
        if properties:
            params['properties'] = ','.join(properties)
        if after:
            params['after'] = after
            
        return self._make_request("GET", endpoint, params=params)

    def search_tickets(
        self,
        filters: List[Dict[str, Any]] = None,
        properties: List[str] = None,
        sorts: List[Dict[str, str]] = None,
        limit: int = 100,
        after: str = None
    ) -> Dict[str, Any]:
        """Search for tickets using filters.
        
        Args:
            filters: List of filter objects for the search
            properties: List of ticket properties to include in the response
            sorts: List of sort objects for the search results
            limit: Maximum number of results to return (default: 100)
            after: Pagination cursor for next page
            
        Returns:
            A dictionary containing the search results
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/search"
        
        request_data = {
            "limit": limit
        }
        
        if filters:
            request_data["filterGroups"] = [{"filters": filters}]
        if properties:
            request_data["properties"] = properties
        if sorts:
            request_data["sorts"] = sorts
        if after:
            request_data["after"] = after
            
        return self._make_request("POST", endpoint, json_data=request_data)

    def batch_read_tickets(
        self,
        ticket_ids: List[str],
        properties: List[str] = None,
        properties_with_history: List[str] = None,
        id_property: str = None
    ) -> Dict[str, Any]:
        """Batch read multiple tickets by ID.
        
        Args:
            ticket_ids: List of ticket IDs to retrieve
            properties: List of ticket properties to include in the response
            properties_with_history: List of properties to include with history
            id_property: Custom unique identifier property name (default: 'hs_object_id')
            
        Returns:
            A dictionary containing the batch read results
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/batch/read"
        
        request_data = {
            "inputs": [{"id": ticket_id} for ticket_id in ticket_ids]
        }
        
        if properties:
            request_data["properties"] = properties
        if properties_with_history:
            request_data["propertiesWithHistory"] = properties_with_history
        if id_property:
            request_data["idProperty"] = id_property
            
        return self._make_request("POST", endpoint, json_data=request_data)

    def batch_update_tickets(
        self,
        updates: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Batch update multiple tickets.
        
        Args:
            updates: List of update objects, each containing 'id' and 'properties'
                    Example: [{'id': '123', 'properties': {'subject': 'New Subject'}}]
            
        Returns:
            A dictionary containing the batch update results
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/batch/update"
        
        request_data = {"inputs": updates}
        
        return self._make_request("POST", endpoint, json_data=request_data)

    def create_ticket_association(
        self,
        ticket_id: str,
        to_object_type: str,
        to_object_id: str,
        association_type_id: int
    ) -> bool:
        """Create an association between a ticket and another object.
        
        Args:
            ticket_id: The ID of the ticket
            to_object_type: The type of object to associate with (e.g., 'contacts', 'companies')
            to_object_id: The ID of the object to associate with
            association_type_id: The association type ID
            
        Returns:
            True if the association was created successfully
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/{ticket_id}/associations/{to_object_type}/{to_object_id}/{association_type_id}"
        
        try:
            self._make_request("PUT", endpoint)
            return True
        except requests.exceptions.HTTPError as e:
            logger.error(f"Failed to create association: {e}")
            return False

    def remove_ticket_association(
        self,
        ticket_id: str,
        to_object_type: str,
        to_object_id: str,
        association_type_id: int
    ) -> bool:
        """Remove an association between a ticket and another object.
        
        Args:
            ticket_id: The ID of the ticket
            to_object_type: The type of object to disassociate from
            to_object_id: The ID of the object to disassociate from
            association_type_id: The association type ID
            
        Returns:
            True if the association was removed successfully
        """
        endpoint = f"/crm/{self.API_VERSION}/objects/tickets/{ticket_id}/associations/{to_object_type}/{to_object_id}/{association_type_id}"
        
        try:
            self._make_request("DELETE", endpoint)
            return True
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"Association not found for ticket {ticket_id}")
                return False
            logger.error(f"Failed to remove association: {e}")
            return False

    def get_ticket_properties(self) -> Dict[str, Any]:
        """Get all available ticket properties.
        
        Returns:
            A dictionary containing all ticket property definitions
        """
        endpoint = f"/crm/{self.API_VERSION}/properties/tickets"
        
        return self._make_request("GET", endpoint)

    def pin_activity_to_ticket(
        self,
        ticket_id: str,
        engagement_id: str
    ) -> Dict[str, Any]:
        """Pin an activity/engagement to a ticket.
        
        Args:
            ticket_id: The ID of the ticket
            engagement_id: The ID of the engagement/activity to pin
            
        Returns:
            A dictionary containing the updated ticket data
        """
        properties = {
            "hs_pinned_engagement_id": engagement_id
        }
        
        return self.update_ticket(ticket_id, properties)
