# CCAI Python Client

Version: 1.2.0

A Python client for interacting with the CloudContactAI API.

## Installation

```bash
pip install ccai-python
```

## Usage

### SMS

```python
from ccai_python import CCAI

# Initialize the client
ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Send a single SMS
response = ccai.sms.send_single(
    first_name="John",
    last_name="Doe",
    phone="+15551234567",
    message="Hello ${first_name}, this is a test message!",
    title="Test Campaign"
)

print(f"Message sent with ID: {response.id}")

# Send to multiple recipients
accounts = [
    {"first_name": "John", "last_name": "Doe", "phone": "+15551234567"},
    {"first_name": "Jane", "last_name": "Smith", "phone": "+15559876543"}
]

campaign_response = ccai.sms.send(
    accounts=accounts,
    message="Hello ${first_name} ${last_name}, this is a test message!",
    title="Bulk Test Campaign"
)

print(f"Campaign sent with ID: {campaign_response.campaign_id}")
```

#### Send one SMS to an existing contact

`send_to_contact` texts one existing contact without creating a campaign. The message goes out from the number the
contact already texts with, so the conversation continues there. Use the contact's id (a `userClientId` also works).
The SMS is queued with status `PENDING`; it is not delivered yet. Add the file key of an uploaded image (see
[MMS](#mms)) to send an MMS.

```python
sent = ccai.sms.send_to_contact("CONTACT-ID", "Hi ${firstName}, your table is ready!")
print(sent.id, sent.status)  # 98231 PENDING

# As an MMS
ccai.sms.send_to_contact("CONTACT-ID", "Here is the menu", "YOUR-CLIENT-ID/campaign/menu.jpg")
```

It raises `APIError` (with `status_code`) when the request is refused: `404` for an unknown contact, `400` for a
contact without a phone number, marked do-not-text, or an untrusted account, and `426` when the plan's limit is
exceeded. `send_single` is unchanged: it creates a campaign with one recipient.

### SMS — Template-Controlled Accounts

If an account has been configured to enforce template-only messaging, all campaigns must reference a pre-approved template ID. Sending a free-text message to such an account will result in a `422` error.

```python
# Send to multiple recipients using a template
response = ccai.sms.send_with_template(
    accounts=accounts,
    template_id=12345,   # the ID of the approved template
    title="My Campaign"
)

# Send to a single recipient using a template
response = ccai.sms.send_single_with_template(
    first_name="John",
    last_name="Doe",
    phone="+15551234567",
    template_id=12345,
    title="My Campaign"
)
```

The message body is resolved server-side from the template. Variable substitution (e.g. `${firstName}`) is applied automatically using the recipient's account data.

### MMS

```python
from ccai_python import CCAI, Account, SMSOptions

# Initialize the client
ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Define a progress callback
def track_progress(status):
    print(f"Progress: {status}")

# Create options with progress tracking
options = SMSOptions(
    timeout=60,
    on_progress=track_progress
)

# Complete MMS workflow (get URL, upload image, send MMS)
image_path = "path/to/your/image.jpg"
content_type = "image/jpeg"

# Define recipient
account = Account(
    first_name="John",
    last_name="Doe",
    phone="+15551234567"  # Use E.164 format
)

# Send MMS with image in one step
response = ccai.mms.send_with_image(
    image_path=image_path,
    content_type=content_type,
    accounts=[account],
    message="Hello ${first_name}, check out this image!",
    title="MMS Campaign Example",
    options=options
)

print(f"MMS sent! Campaign ID: {response.campaign_id}")
```

### Email

```python
from ccai_python import CCAI, EmailAccount, EmailCampaign
from datetime import datetime, timedelta

# Initialize the client
ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Send a single email
response = ccai.email.send_single(
    first_name="John",
    last_name="Doe",
    email="john@example.com",
    subject="Welcome to Our Service",
    message="<p>Hello John,</p><p>Thank you for signing up!</p>",
    sender_email="noreply@yourcompany.com",
    reply_email="support@yourcompany.com",
    sender_name="Your Company",
    title="Welcome Email"
)

print(f"Email sent with ID: {response.id}")

# Send email campaign to multiple recipients
accounts = [
    EmailAccount(
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        phone=""
    ),
    EmailAccount(
        first_name="Jane",
        last_name="Smith",
        email="jane@example.com",
        phone=""
    )
]

campaign = EmailCampaign(
    subject="Monthly Newsletter",
    title="July 2025 Newsletter",
    message="<h1>Hello ${firstName}!</h1><p>Here's our monthly update...</p>",
    sender_email="newsletter@yourcompany.com",
    reply_email="support@yourcompany.com",
    sender_name="Your Company Newsletter",
    accounts=accounts
)

response = ccai.email.send_campaign(campaign)
print(f"Email campaign sent: {response}")

# Schedule an email for future delivery
tomorrow = datetime.now() + timedelta(days=1)
tomorrow = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)

scheduled_campaign = EmailCampaign(
    subject="Scheduled Email",
    title="Future Email",
    message="<p>This email was scheduled in advance!</p>",
    sender_email="scheduled@yourcompany.com",
    reply_email="support@yourcompany.com",
    sender_name="Your Company",
    accounts=[accounts[0]],
    scheduled_timestamp=tomorrow.isoformat(),
    scheduled_timezone="America/New_York"
)

response = ccai.email.send_campaign(scheduled_campaign)
print(f"Email scheduled: {response}")
```

#### Send one email to an existing contact

`send_to_contact` emails one existing contact without creating a campaign, and `get_senders` lists the senders the
client can send from (the default one first; empty when the client has no email provider). The email is queued with
status `PENDING`; it is not sent yet. The subject and the message (HTML) can use personalization tags such as
`${firstName}`, and the message can't include an unsubscribe link. Without `sender_email` the client's default sender
is used; the sender name and the reply-to are the sender's own unless you pass them, for that email only.

```python
senders = ccai.email.get_senders()
# [EmailSender(sender_email='support@acme.com', sender_name='Acme Support', reply_email='help@acme.com', default=True), ...]

sent = ccai.email.send_to_contact(
    "CONTACT-ID",
    "Your appointment on Friday",
    "<p>Hi ${firstName}, we look forward to seeing you on Friday.</p>",
    sender_email="support@acme.com",   # optional, one of the client's senders
    sender_name="Acme Support",        # optional
    reply_email="help@acme.com",       # optional
)
print(sent.message_id, sent.status)  # 98231 PENDING
```

It raises an `Exception` whose message starts with `API Error: <status> - <body>` when the request is refused: `404`
for an unknown contact; `400` for a contact without an email address, unsubscribed, with a bounced or spam-marked
address, a client without an email provider, a sender that isn't one of the client's, or an unsubscribe link; `403`
for an untrusted account; `423` when the account is locked from sending today. `send_single` is unchanged: it
creates a campaign with one recipient.

### Contacts

```python
from ccai_python import CCAI

# Initialize the client
ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Set do not text status using contact ID
response = ccai.contact.set_do_not_text(
    do_not_text=True,
    contact_id="your-contact-id"
)
print(f"Contact {response.contact_id} do not text set to {response.do_not_text}")

# Set do not text status using phone number
response = ccai.contact.set_do_not_text(
    do_not_text=True,
    phone="+15551234567"
)
print(f"Contact {response.contact_id} ({response.phone}) do not text set to {response.do_not_text}")

# Remove do not text status from a contact
response = ccai.contact.set_do_not_text(
    do_not_text=False,
    contact_id="your-contact-id"
)
print(f"Contact {response.contact_id} do not text removed: {response.do_not_text}")
```

### Contact Validator

Validate email addresses and phone numbers.

> Bulk endpoints accept up to 50 contacts per request and are processed server-side in chunks.

```python
from ccai_python import CCAI

ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Validate a single email
email_result = ccai.contact_validator.validate_email("user@example.com")
print(email_result.status)  # "valid" | "invalid" | "risky"
print(email_result.metadata.get("safe_to_send"))  # True | False

# Validate multiple emails (up to 50, processed server-side in chunks)
bulk_emails = ccai.contact_validator.validate_emails(["user@example.com", "bad@invalid.xyz"])
print(bulk_emails.summary.model_dump())  # {"total": 2, "valid": 1, "invalid": 1, "risky": 0, "landline": 0}

# Validate a single phone number
phone_result = ccai.contact_validator.validate_phone("+15551234567", country_code="US")
print(phone_result.status)  # "valid" | "invalid" | "landline"
print(phone_result.metadata.get("carrier_type"))  # "mobile" | "landline" | "voip"

# Validate multiple phone numbers (up to 50, processed server-side in chunks)
bulk_phones = ccai.contact_validator.validate_phones([
    {"phone": "+15551234567"},
    {"phone": "+15559876543", "countryCode": "US"}
])
print(bulk_phones.summary.model_dump())  # {"total": 2, "valid": 1, "invalid": 0, "risky": 0, "landline": 1}
```

#### Email validation details

Email validation uses Amazon SES. Nothing is sent to the address. Besides `status` and `metadata["safe_to_send"]`, each email result has these optional fields (they are read from `metadata`, and are `None` when the response does not have them):

| Field | Type | Description |
|---|---|---|
| `verdict` | `str` | The overall verdict: `"HIGH"`, `"MEDIUM"`, `"LOW"` or `"UNKNOWN"`. A verdict SES does not return is `"UNKNOWN"`. |
| `checks` | `EmailValidationChecks` | Six checks, each with its own verdict (see below). |
| `validatedAt` | `str` | When SES checked the address (ISO 8601). `None` when the address was rejected without a check. |
| `reused` | `bool` | `True` when the result is a saved check from the last 30 days, instead of a new one. |

`metadata["error"]` says why an address was rejected or could not be checked, for example `"Invalid email format"`.

| Check | Meaning | Good value |
|---|---|---|
| `hasValidSyntax` | The address follows RFC format rules | `HIGH` |
| `hasValidDnsRecords` | The domain exists and has DNS/MX records to receive mail | `HIGH` |
| `mailboxExists` | The mailbox exists and can receive messages | `HIGH` |
| `isRoleAddress` | A role address such as `admin@`, `support@` or `info@` | `LOW` |
| `isDisposable` | A disposable or temporary email provider | `LOW` |
| `isRandomInput` | The address looks randomly generated | `LOW` |

`status` follows from the verdicts: `LOW` is `invalid`; `MEDIUM`, an unknown verdict, or a disposable address is `risky`; `HIGH` is `valid`. `safe_to_send` is `True` only for `valid`, and `ai_verdict` repeats `status`.

```python
result = ccai.contact_validator.validate_email("user@example.com")
print(result.verdict)               # "HIGH"
print(result.checks.isDisposable)   # "LOW"
print(result.validatedAt)           # "2026-11-13T15:02:11Z"
print(result.reused)                # False
```

The fields are optional: they are missing when the address was not checked, and then `error` in the metadata says why (an address that is obviously wrong is rejected without asking SES, and in a bulk request SES may fail to check one of them). An account without Email Address Validation gets a 403 instead (see Errors below). A saved result is reused for 30 days, so asking again for the same address inside that time is free and does not count toward the quota. Bulk email requests accept up to 10 addresses.

#### Errors

A failed request raises `APIError`, with the HTTP status in `status_code` and the response body in `message`:

| Status | When |
|---|---|
| `400` | The request has no body, or more than 10 emails. |
| `403` | Email validation is not enabled for the account. Ask CloudContactAI to turn it on. |
| `429` | The account used its quota of SES checks (10 per minute). Retry after the time in the message. |
| `502` | SES rejected the check. The message has the AWS message. If your account uses its own AWS keys for email, the IAM user needs the `ses:GetEmailAddressInsights` permission. Single email endpoint only: in a bulk request an address that SES fails to check comes back as `invalid`, with the reason in `metadata["error"]`. |

```python
from ccai_python.ccai import APIError

try:
    ccai.contact_validator.validate_email("user@example.com")
except APIError as error:
    if error.status_code == 403:
        ...  # Email validation is not enabled for this account
```

### Webhooks

```python
from ccai_python import CCAI, WebhookConfig, WebhookEventType

# Initialize the client
ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Example 1: Register a webhook with auto-generated secret
# If secret is not provided, the server will auto-generate one
config = WebhookConfig(
    url="https://your-domain.com/api/ccai-webhook",
    events=[WebhookEventType.MESSAGE_SENT, WebhookEventType.MESSAGE_RECEIVED]
    # secret not provided - server will auto-generate and return it
)

webhook = ccai.webhook.register(config)
print(f"Webhook registered with ID: {webhook.id}")
print(f"Auto-generated Secret: {webhook.secretKey}")

# Example 2: Register a webhook with a custom secret
config_custom = WebhookConfig(
    url="https://your-domain.com/api/ccai-webhook-v2",
    events=[WebhookEventType.MESSAGE_SENT, WebhookEventType.MESSAGE_RECEIVED],
    secret="your-custom-secret-key"
)

webhook_custom = ccai.webhook.register(config_custom)
print(f"Webhook with custom secret registered: {webhook_custom.id}")

# List all webhooks
webhooks = ccai.webhook.list()
print(f"Found {len(webhooks)} webhooks")

# Update a webhook
updated_webhook = ccai.webhook.update(webhook.id, {
    "url": "https://your-domain.com/api/ccai-webhook-v3"
})
print(f"Webhook updated: {updated_webhook.url}")

# Delete a webhook
result = ccai.webhook.delete(webhook.id)
print(f"Webhook deleted: {result}")

# Verify webhook signature in your handler
def verify_and_handle_webhook(signature, client_id, event_hash, secret):
    if ccai.webhook.verify_signature(signature, client_id, event_hash, secret):
        print(f"Valid webhook signature verified")
    else:
        print("Invalid signature")

# Create a webhook handler for web frameworks
def handle_event(event):
    if event.event_type == WebhookEventType.MESSAGE_SENT:
        print(f"Message sent: {event.data.get('Message')} to {event.data.get('To')}")
    elif event.event_type == WebhookEventType.MESSAGE_RECEIVED:
        print(f"Message received: {event.data.get('Message')} from {event.data.get('From')}")

webhook_handler = ccai.webhook.create_handler({'on_event': handle_event})

# Use with Flask
import os
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/api/ccai-webhook', methods=['POST'])
def handle_webhook():
    signature = request.headers.get('X-CCAI-Signature', '')
    body = request.get_data(as_text=True)
    secret = 'your-webhook-secret-key'  # Use the secret from webhook registration
    
    # Parse payload to get client_id and event_hash
    payload = json.loads(body)
    client_id = os.getenv('CCAI_CLIENT_ID')
    event_hash = payload.get('eventHash', '')
    
    # Verify signature
    if not ccai.webhook.verify_signature(signature, client_id, event_hash, secret):
        return jsonify({"error": "Invalid signature"}), 401
    
    # Process webhook
    result = webhook_handler(payload)
    return jsonify(result)
```

### Brands

Register and manage brands for TCR (The Campaign Registry) business verification.

```python
from ccai_python import CCAI

ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Create a brand
brand = ccai.brands.create({
    "legalCompanyName": "Collect.org Inc.",
    "dba": "Collect",
    "entityType": "NON_PROFIT",
    "taxId": "123456789",
    "taxIdCountry": "US",
    "country": "US",
    "verticalType": "NON_PROFIT",
    "websiteUrl": "https://www.collect.org",
    "street": "123 Main Street",
    "city": "San Francisco",
    "state": "CA",
    "postalCode": "94105",
    "contactFirstName": "Jane",
    "contactLastName": "Doe",
    "contactEmail": "jane@collect.org",
    "contactPhone": "+14155551234",
})
print(f"Brand created with ID: {brand['id']}")

# Get a brand by ID
fetched = ccai.brands.get(brand["id"])
print(f"Website match score: {fetched.get('websiteMatchScore')}")

# List all brands for the account
brands = ccai.brands.list()
print(f"Found {len(brands)} brand(s)")

# Update a brand (partial update)
updated = ccai.brands.update(brand["id"], {
    "street": "456 Oak Avenue",
    "city": "Los Angeles",
})

# Delete a brand
ccai.brands.delete(brand["id"])
```

#### Entity Types

`PRIVATE_PROFIT`, `PUBLIC_PROFIT`, `NON_PROFIT`, `GOVERNMENT`, `SOLE_PROPRIETOR`

> Note: `PUBLIC_PROFIT` entities require `stockSymbol` and `stockExchange` fields.

#### Vertical Types

`AUTOMOTIVE`, `AGRICULTURE`, `BANKING`, `COMMUNICATION`, `CONSTRUCTION`, `EDUCATION`, `ENERGY`, `ENTERTAINMENT`, `GOVERNMENT`, `HEALTHCARE`, `HOSPITALITY`, `INSURANCE`, `LEGAL`, `MANUFACTURING`, `NON_PROFIT`, `PROFESSIONAL`, `REAL_ESTATE`, `RETAIL`, `TECHNOLOGY`, `TRANSPORTATION`

### Campaigns

Register and manage campaigns for TCR (The Campaign Registry) carrier vetting. Each campaign must be linked to a verified brand.

```python
from ccai_python import CCAI

ccai = CCAI(
    client_id="YOUR-CLIENT-ID",
    api_key="YOUR-API-KEY"
)

# Create a campaign
campaign = ccai.campaigns.create({
    "brandId": 1,
    "useCase": "MIXED",
    "subUseCases": ["CUSTOMER_CARE", "TWO_FACTOR_AUTHENTICATION", "ACCOUNT_NOTIFICATION"],
    "description": "Security codes and support messaging.",
    "messageFlow": "Users opt-in via signup form at https://example.com/signup",
    "termsLink": "https://example.com/terms",
    "privacyLink": "https://example.com/privacy",
    "hasEmbeddedLinks": True,
    "hasEmbeddedPhone": False,
    "isAgeGated": False,
    "isDirectLending": False,
    "optInKeywords": ["START"],
    "optInMessage": "Welcome! Reply STOP to cancel.",
    "optInProofUrl": "https://example.com/opt-in-proof.png",
    "helpKeywords": ["HELP"],
    "helpMessage": "For HELP email support@example.com.",
    "optOutKeywords": ["STOP"],
    "optOutMessage": "STOP received. You are unsubscribed.",
    "sampleMessages": [
        "Your code is 554321. Reply STOP to cancel.",
        "Your ticket has been updated. Reply HELP for info."
    ]
})
print(f"Campaign created with ID: {campaign['id']}")

# Get a campaign by ID
fetched = ccai.campaigns.get(campaign["id"])

# List all campaigns for the account
campaigns = ccai.campaigns.list()
print(f"Found {len(campaigns)} campaign(s)")

# Update a campaign (partial update)
updated = ccai.campaigns.update(campaign["id"], {
    "description": "Updated description."
})

# Delete a campaign
ccai.campaigns.delete(campaign["id"])
```

#### Use Cases

`TWO_FACTOR_AUTHENTICATION`, `ACCOUNT_NOTIFICATION`, `CUSTOMER_CARE`, `DELIVERY_NOTIFICATION`, `FRAUD_ALERT`, `HIGHER_EDUCATION`, `LOW_VOLUME_MIXED`, `MARKETING`, `MIXED`, `POLLING_VOTING`, `PUBLIC_SERVICE_ANNOUNCEMENT`, `SECURITY_ALERT`

> Note: `MIXED` and `LOW_VOLUME_MIXED` campaigns require 2–3 `subUseCases`.

> `termsLink` and `privacyLink` are optional fields on the campaign dict.

#### Sub-Use Cases

`TWO_FACTOR_AUTHENTICATION`, `ACCOUNT_NOTIFICATION`, `CUSTOMER_CARE`, `DELIVERY_NOTIFICATION`, `FRAUD_ALERT`, `MARKETING`, `POLLING_VOTING`

## Features

- Send SMS messages to single or multiple recipients
- Send MMS messages with images
- Send Email campaigns with HTML content
- Send one SMS, MMS or email to an existing contact without a campaign (`send_to_contact`), and list the client's email senders (`get_senders`)
- Schedule emails for future delivery
- Brand registration and management for TCR verification
- Campaign registration and management for TCR carrier vetting
- Webhook management (register, update, list, delete)
- Webhook event handling for web frameworks
- Validate email addresses (valid/invalid/risky) and phone numbers (valid/invalid/landline)
- Upload images to S3 with signed URLs
- Variable substitution in messages
- Progress tracking callbacks
- Type hints for better IDE integration
- Comprehensive error handling

## Requirements

- Python 3.10 or higher
- `requests` library
- `pydantic` library

## License

MIT
