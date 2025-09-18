""
Utility functions for the HubSpot integration.
"""
import logging
from typing import Any, Dict, List, Optional, Union
from datetime import datetime, date, time

logger = logging.getLogger(__name__)

def format_property_value(value: Any) -> Union[str, int, float, bool, None]:
    """Format a property value for the HubSpot API.
    
    Args:
        value: The value to format
        
    Returns:
        The formatted value
    """
    if value is None:
        return None
    elif isinstance(value, (str, int, float, bool)):
        return value
    elif isinstance(value, (datetime, date, time)):
        # Format datetime as ISO 8601 string
        if isinstance(value, datetime):
            return value.isoformat() + 'Z' if value.tzinfo is None else value.isoformat()
        elif isinstance(value, date):
            return value.isoformat()
        else:  # time
            return value.isoformat()
    else:
        # Convert to string as a fallback
        logger.warning(
            "Converting %s value '%s' to string for HubSpot API",
            type(value).__name__,
            value
        )
        return str(value)

def format_properties(properties: Dict[str, Any]) -> Dict[str, Any]:
    """Format a dictionary of properties for the HubSpot API.
    
    Args:
        properties: Dictionary of property names to values
        
    Returns:
        Dictionary with formatted property values
    """
    return {
        name: format_property_value(value)
        for name, value in properties.items()
        if value is not None
    }

def parse_datetime(dt_str: Optional[str]) -> Optional[datetime]:
    """Parse a datetime string from the HubSpot API.
    
    Args:
        dt_str: Datetime string from HubSpot API
        
    Returns:
        datetime object or None if parsing fails
    """
    if not dt_str:
        return None
        
    # Try ISO 8601 format with timezone
    try:
        return datetime.fromisoformat(dt_str.replace('Z', '+00:00'))
    except (ValueError, TypeError):
        pass
        
    # Try HubSpot format: '2023-01-01T12:00:00.000Z'
    try:
        return datetime.strptime(dt_str, '%Y-%m-%dT%H:%M:%S.%fZ')
    except (ValueError, TypeError):
        pass
        
    # Try HubSpot format without milliseconds: '2023-01-01T12:00:00Z'
    try:
        return datetime.strptime(dt_str, '%Y-%m-%dT%H:%M:%SZ')
    except (ValueError, TypeError):
        logger.warning("Failed to parse datetime string: %s", dt_str)
        return None

def chunk_list(items: List[Any], chunk_size: int) -> List[List[Any]]:
    """Split a list into chunks of the specified size.
    
    Args:
        items: The list to split
        chunk_size: Maximum size of each chunk
        
    Returns:
        List of lists, each containing up to chunk_size items
    """
    return [
        items[i:i + chunk_size]
        for i in range(0, len(items), chunk_size)
    ]

def get_property_value(properties: Dict[str, Any], property_name: str) -> Any:
    """Safely get a property value from a HubSpot properties dictionary.
    
    Args:
        properties: Dictionary of HubSpot properties
        property_name: Name of the property to get
        
    Returns:
        The property value, or None if not found
    """
    if not properties or not property_name:
        return None
        
    # Try to get the value directly
    value = properties.get(property_name)
    
    # If the value is a dictionary with a 'value' key, use that
    if isinstance(value, dict) and 'value' in value:
        return value['value']
        
    return value
