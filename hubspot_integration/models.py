"""
Data models for the HubSpot integration.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime

@dataclass
class Contact:
    """Represents a HubSpot contact."""
    id: Optional[str] = None
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    website: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    properties: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'Contact':
        """Create a Contact instance from HubSpot API response."""
        if not data:
            return cls()
            
        # Extract properties
        properties = data.get('properties', {})
        
        # Map common properties
        return cls(
            id=data.get('id'),
            email=properties.get('email'),
            first_name=properties.get('firstname'),
            last_name=properties.get('lastname'),
            phone=properties.get('phone'),
            company=properties.get('company'),
            website=properties.get('website'),
            created_at=cls._parse_datetime(properties.get('createdate')),
            updated_at=cls._parse_datetime(properties.get('lastmodifieddate')),
            properties=properties
        )
    
    def to_api_data(self) -> Dict[str, Any]:
        """Convert the contact to a dictionary for API requests."""
        # Start with direct property mappings
        data = {
            'email': self.email,
            'firstname': self.first_name,
            'lastname': self.last_name,
            'phone': self.phone,
            'company': self.company,
            'website': self.website,
        }
        
        # Add any additional properties
        data.update(self.properties)
        
        # Remove None values
        return {k: v for k, v in data.items() if v is not None}
    
    @staticmethod
    def _parse_datetime(dt_str: Optional[str]) -> Optional[datetime]:
        """Parse a datetime string from HubSpot API."""
        if not dt_str:
            return None
            
        try:
            # HubSpot datetime format: '2023-01-01T12:00:00.000Z'
            return datetime.strptime(dt_str, '%Y-%m-%dT%H:%M:%S.%fZ')
        except (ValueError, TypeError):
            return None

@dataclass
class SearchResult:
    """Represents a search result from HubSpot."""
    total: int = 0
    results: List[Contact] = field(default_factory=list)
    paging: Optional[Dict[str, Any]] = None
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'SearchResult':
        """Create a SearchResult instance from HubSpot API response."""
        if not data:
            return cls()
            
        results = [
            Contact.from_api_response(result)
            for result in data.get('results', [])
        ]
        
        return cls(
            total=data.get('total', 0),
            results=results,
            paging=data.get('paging')
        )


@dataclass
class Ticket:
    """Represents a HubSpot ticket/service request."""
    id: Optional[str] = None
    subject: Optional[str] = None
    content: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    source: Optional[str] = None
    category: Optional[str] = None
    service_provided: Optional[str] = None
    owner_id: Optional[str] = None
    contact_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    properties: Dict[str, Any] = field(default_factory=dict)
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'Ticket':
        """Create a Ticket instance from HubSpot API response."""
        if not data:
            return cls()
            
        properties = data.get('properties', {})
        
        return cls(
            id=data.get('id'),
            subject=properties.get('subject'),
            content=properties.get('content'),
            status=cls._get_status_from_stage(properties.get('hs_pipeline_stage')),
            priority=properties.get('hs_ticket_priority'),
            source=properties.get('source_type'),
            category=properties.get('hs_ticket_category'),
            service_provided=properties.get('service_provided'),
            owner_id=properties.get('hubspot_owner_id'),
            contact_id=properties.get('hs_primary_contact_id'),
            created_at=cls._parse_datetime(properties.get('createdate')),
            updated_at=cls._parse_datetime(properties.get('hs_lastmodifieddate')),
            closed_at=cls._parse_datetime(properties.get('closed_date')),
            properties=properties
        )
    
    def to_api_data(self) -> Dict[str, Any]:
        """Convert the ticket to a dictionary for API requests."""
        data = {
            'subject': self.subject,
            'content': self.content,
            'hs_ticket_status': self.status,
            'hs_ticket_priority': self.priority,
            'source_type': self.source,
            'hs_ticket_category': self.category,
            'hubspot_owner_id': self.owner_id,
            'hs_primary_contact_id': self.contact_id,
        }
        
        data.update(self.properties)
        return {k: v for k, v in data.items() if v is not None}
    
    @staticmethod
    def _parse_datetime(dt_str: Optional[str]) -> Optional[datetime]:
        """Parse a datetime string from HubSpot API."""
        if not dt_str:
            return None
            
        try:
            # Try the standard HubSpot format first
            if dt_str.endswith('Z'):
                return datetime.strptime(dt_str, '%Y-%m-%dT%H:%M:%S.%fZ')
            else:
                # Try without microseconds
                return datetime.strptime(dt_str, '%Y-%m-%dT%H:%M:%SZ')
        except (ValueError, TypeError):
            try:
                # Try ISO format as fallback
                from dateutil.parser import parse
                parsed_dt = parse(dt_str)
                # Convert timezone-aware to UTC and make naive for pandas compatibility
                if parsed_dt.tzinfo is not None:
                    parsed_dt = parsed_dt.utctimetuple()
                    return datetime(*parsed_dt[:6])
                return parsed_dt
            except:
                return None
    
    @staticmethod
    def _get_status_from_stage(stage_id: Optional[str]) -> Optional[str]:
        """Convert HubSpot pipeline stage ID to readable status."""
        if not stage_id:
            return None
            
        # Map pipeline stage IDs to readable status names
        stage_mapping = {
            '1': 'NEW',
            '2': 'BACKLOG', 
            '3': 'RESOURCE_SUPPORT',
            '4': 'CLOSED',
            '257285392': 'WAITING_FOR_RESPONSE',
            '257285393': 'COMPLETED',
            '1686843097': 'IN_PROCESS_STAFFMARK',
            '1687677633': 'EMPLOYMENT_SUPPORT',
            '999098012': 'IN_PROCESS_OSW',
            '1746656967': 'ARCHIVED'
        }
        
        return stage_mapping.get(str(stage_id), f'STAGE_{stage_id}')


@dataclass
class TicketSearchResult:
    """Represents a ticket search result from HubSpot."""
    total: int = 0
    results: List[Ticket] = field(default_factory=list)
    paging: Optional[Dict[str, Any]] = None
    
    @classmethod
    def from_api_response(cls, data: Dict[str, Any]) -> 'TicketSearchResult':
        """Create a TicketSearchResult instance from HubSpot API response."""
        if not data:
            return cls()
            
        results = [
            Ticket.from_api_response(result)
            for result in data.get('results', [])
        ]
        
        return cls(
            total=data.get('total', 0),
            results=results,
            paging=data.get('paging')
        )
