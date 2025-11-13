# Email Filtering System

A comprehensive solution for filtering bad emails and non-urgent emails.

## Features

- **Bad Email Detection**: Identifies spam, malicious content, and invalid email formats
- **Urgency Classification**: Categorizes emails by urgency level (urgent, normal, low)
- **Flexible Filtering**: Configurable rules and patterns
- **Easy Integration**: Simple API for filtering emails

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from email_filter import EmailFilter, Email

# Create filter instance
email_filter = EmailFilter()

# Create an email object
email = Email(
    sender="user@example.com",
    subject="Important: Action Required",
    body="This requires immediate attention...",
    received_date="2025-11-13T10:30:00"
)

# Filter the email
result = email_filter.filter_email(email)

print(f"Is bad email: {result.is_bad}")
print(f"Is urgent: {result.is_urgent}")
print(f"Urgency level: {result.urgency_level}")
print(f"Reasons: {result.reasons}")
```

## Email Classification

### Bad Email Criteria
- Invalid email format
- Known spam patterns
- Suspicious links or attachments
- Blacklisted domains
- Excessive promotional content

### Urgency Levels
- **URGENT**: Requires immediate attention (keywords: urgent, asap, emergency, critical)
- **NORMAL**: Standard priority
- **LOW**: Can be handled later (newsletters, promotions, automated notifications)

## Configuration

You can customize filtering rules by modifying the configuration in `email_filter.py`:

- Spam keywords
- Urgent keywords
- Blacklisted domains
- Suspicious patterns

## Running Tests

```bash
python test_email_filter.py
```

## License

MIT
