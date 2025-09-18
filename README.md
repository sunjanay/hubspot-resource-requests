# HubSpot Integration

A Python package for interacting with the HubSpot API. This package provides a clean, Pythonic interface for working with HubSpot's CRM and other features.

## Features

- **Contact Management**: Create, read, update, and delete contacts
- **Search**: Search for contacts with flexible querying
- **Error Handling**: Comprehensive error handling with custom exceptions
- **Type Hints**: Full type hints for better IDE support and code quality
- **Retry Logic**: Built-in retry logic for handling rate limits and transient errors

## Installation

1. Clone this repository
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Set your HubSpot API key as an environment variable:

```bash
export HUBSPOT_API_KEY='your_api_key_here'
```

Or create a `.env` file in your project root:

```env
HUBSPOT_API_KEY=your_api_key_here
```

## Usage

### Basic Example

```python
from hubspot_integration.client import HubSpotClient
from hubspot_integration.models import Contact

# Initialize the client
client = HubSpotClient()

# Create a new contact
contact_data = {
    'email': 'john.doe@example.com',
    'firstname': 'John',
    'lastname': 'Doe',
    'phone': '+1234567890',
    'company': 'Acme Inc.'
}

# Create the contact
contact = client.create_contact(contact_data)
print(f"Created contact with ID: {contact.id}")

# Get a contact by ID
contact = client.get_contact(contact.id)
print(f"Retrieved contact: {contact.first_name} {contact.last_name}")

# Search for contacts
results = client.search_contacts("John Doe")
for contact in results.results:
    print(f"Found contact: {contact.email}")

# Update a contact
update_data = {'phone': '+1987654321'}
updated_contact = client.update_contact(contact.id, update_data)
print(f"Updated phone number: {updated_contact.phone}")

# Delete a contact
client.delete_contact(contact.id)
print("Contact deleted")
```

## Error Handling

The package provides custom exceptions for different types of errors:

```python
from hubspot_integration.exceptions import (
    HubSpotError,
    HubSpotAuthenticationError,
    HubSpotRateLimitError,
    HubSpotNotFoundError,
    HubSpotValidationError,
    HubSpotServerError
)

try:
    # Your HubSpot API calls here
    pass
except HubSpotAuthenticationError as e:
    print(f"Authentication error: {e}")
except HubSpotRateLimitError as e:
    print(f"Rate limit exceeded: {e}")
except HubSpotError as e:
    print(f"HubSpot error: {e}")
```

## Testing

To run the tests, you'll need to set up a test environment with a valid HubSpot API key. Create a `.env.test` file with your test credentials:

```env
HUBSPOT_API_KEY=your_test_api_key_here
```

Then run the tests:

```bash
pytest tests/
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [HubSpot API Documentation](https://developers.hubspot.com/docs/api/overview)
