"""
Tests for the email service

:license: MIT
:copyright: 2025 CloudContactAI LLC
"""

import unittest
from unittest.mock import patch, MagicMock

from ccai_python import CCAI
from ccai_python.email_service import Email, EmailCampaign, EmailAccount


class TestEmail(unittest.TestCase):
    """Test cases for the Email service"""

    def setUp(self):
        """Set up test fixtures"""
        self.client_id = "test-client-id"
        self.api_key = "test-api-key"
        self.ccai = CCAI(client_id=self.client_id, api_key=self.api_key)

    @patch('requests.request')
    def test_send_single_uses_client_email_url(self, mock_request):
        """Test that email uses the client's email_base_url, not hardcoded"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"id": 123, "status": "PENDING"}
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        self.ccai.email.send_single(
            first_name="John",
            last_name="Doe",
            email="john@example.com",
            subject="Test Subject",
            message="<p>Test</p>",
            sender_email="sender@example.com",
            reply_email="reply@example.com",
            sender_name="Test Sender",
            title="Test Campaign"
        )

        # Verify the URL uses client's email_base_url, not hardcoded test URL
        call_url = mock_request.call_args.kwargs.get('url') or mock_request.call_args[1].get('url')
        self.assertIn("email-campaigns.cloudcontactai.com/api/v1", call_url)
        # Verify headers use client_id, not hardcoded 1223
        call_headers = mock_request.call_args.kwargs.get('headers') or mock_request.call_args[1].get('headers')
        self.assertEqual(call_headers.get('AccountId'), 'test-client-id')
        self.assertEqual(call_headers.get('ClientId'), 'test-client-id')
        self.assertNotEqual(call_headers.get('AccountId'), '1223')

    @patch('requests.request')
    def test_send_single_test_environment(self, mock_request):
        """Test email URL in test environment"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"id": 456, "status": "PENDING"}
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        ccai = CCAI(client_id=self.client_id, api_key=self.api_key, use_test=True)
        ccai.email.send_single(
            first_name="John", last_name="Doe", email="john@example.com",
            subject="Test", message="<p>Test</p>",
            sender_email="s@e.com", reply_email="r@e.com",
            sender_name="Sender", title="Title"
        )

        call_url = mock_request.call_args.kwargs.get('url') or mock_request.call_args[1].get('url')
        self.assertIn("email-campaigns-test-cloudcontactai.allcode.com/api/v1", call_url)

    def test_send_validation_empty_accounts(self):
        """Test validation for empty accounts"""
        campaign = EmailCampaign(
            subject="Test", title="Test", message="<p>Test</p>",
            sender_email="s@e.com", reply_email="r@e.com", sender_name="Sender",
            accounts=[]
        )
        with self.assertRaises(ValueError) as ctx:
            self.ccai.email.send_campaign(campaign)
        self.assertIn("At least one account is required", str(ctx.exception))

    def test_send_validation_missing_fields(self):
        """Test validation for missing required fields"""
        with self.assertRaises(ValueError):
            self.ccai.email.send_single(
                first_name="John", last_name="Doe", email="john@example.com",
                subject="", message="<p>Test</p>",
                sender_email="s@e.com", reply_email="r@e.com",
                sender_name="Sender", title="Title"
            )


    @patch('requests.request')
    def test_email_account_custom_fields_and_id(self, mock_request):
        """Test that customAccountId and data are sent in the request"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "id": 123,
            "status": "PENDING",
            "message": "Email campaign sent successfully",
            "responseId": "resp-email-xyz",
        }
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        campaign = EmailCampaign(
            subject="Test", title="Test", message="<p>Test</p>",
            sender_email="s@e.com", reply_email="r@e.com", sender_name="Sender",
            accounts=[EmailAccount(
                first_name="John", last_name="Doe", email="john@example.com",
                custom_account_id="ext-id-123",
                data={"tier": "gold", "locale": "en-US"},
            )]
        )
        result = self.ccai.email.send_campaign(campaign)

        # Verify request body contains the custom fields
        call_json = mock_request.call_args.kwargs.get("json") or mock_request.call_args[1].get("json")
        account_in_payload = call_json["accounts"][0]
        self.assertEqual(account_in_payload.get("customAccountId"), "ext-id-123")
        self.assertEqual(account_in_payload.get("data"), {"tier": "gold", "locale": "en-US"})
        # Verify wire format uses camelCase for campaign fields
        self.assertIn("senderEmail", call_json)
        self.assertIn("replyEmail", call_json)
        self.assertNotIn("sender_email", call_json)
        self.assertNotIn("reply_email", call_json)

        # Verify response fields
        self.assertEqual(result.message, "Email campaign sent successfully")
        self.assertEqual(result.response_id, "resp-email-xyz")

    @patch('requests.request')
    def test_send_to_contact(self, mock_request):
        """Test sending one email to an existing contact"""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "messageId": 98231, "campaignId": 4410, "contactId": "c7f1", "email": "jane@example.com",
            "subject": "Your appointment on Friday", "senderEmail": "support@acme.com",
            "senderName": "Acme Support", "replyEmail": "help@acme.com", "status": "PENDING",
        }
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        result = self.ccai.email.send_to_contact("c7f1", "Your appointment on Friday", "<p>Hi ${firstName}</p>")

        mock_request.assert_called_once()
        kwargs = mock_request.call_args.kwargs
        self.assertEqual(kwargs["method"], "POST")
        self.assertEqual(kwargs["url"], "https://email-campaigns.cloudcontactai.com/api/v1/contacts/c7f1/send")
        self.assertEqual(kwargs["json"], {"subject": "Your appointment on Friday", "message": "<p>Hi ${firstName}</p>"})
        self.assertEqual(kwargs["headers"]["AccountId"], "test-client-id")
        self.assertEqual(kwargs["headers"]["ClientId"], "test-client-id")
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-api-key")
        self.assertEqual(result.message_id, 98231)
        self.assertEqual(result.campaign_id, 4410)
        self.assertEqual(result.contact_id, "c7f1")
        self.assertEqual(result.email, "jane@example.com")
        self.assertEqual(result.sender_email, "support@acme.com")
        self.assertEqual(result.sender_name, "Acme Support")
        self.assertEqual(result.reply_email, "help@acme.com")
        self.assertEqual(result.status, "PENDING")

    @patch('requests.request')
    def test_send_to_contact_sends_the_sender_name_and_reply_to_when_given(self, mock_request):
        """Test the optional sender fields go in the body with the API's camelCase names"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"messageId": 1, "status": "PENDING"}
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        self.ccai.email.send_to_contact(
            "c7f1", "Subject", "<p>Hi</p>",
            sender_email="support@acme.com", sender_name="Acme Support", reply_email="help@acme.com"
        )

        self.assertEqual(mock_request.call_args.kwargs["json"], {
            "subject": "Subject", "message": "<p>Hi</p>", "senderEmail": "support@acme.com",
            "senderName": "Acme Support", "replyEmail": "help@acme.com",
        })

    @patch('requests.request')
    def test_send_to_contact_encodes_the_contact_id(self, mock_request):
        """Test that the contact id is encoded in the path"""
        mock_response = MagicMock()
        mock_response.json.return_value = {"messageId": 1}
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        self.ccai.email.send_to_contact("a b/c", "Subject", "<p>Hi</p>")

        self.assertTrue(mock_request.call_args.kwargs["url"].endswith("/contacts/a%20b%2Fc/send"))

    @patch('requests.request')
    def test_send_to_contact_needs_a_contact_a_subject_and_a_message(self, mock_request):
        """Test that nothing is sent without them"""
        with self.assertRaisesRegex(ValueError, "Contact ID is required"):
            self.ccai.email.send_to_contact("", "Subject", "<p>Hi</p>")
        with self.assertRaisesRegex(ValueError, "Subject is required"):
            self.ccai.email.send_to_contact("c7f1", "", "<p>Hi</p>")
        with self.assertRaisesRegex(ValueError, "Message content is required"):
            self.ccai.email.send_to_contact("c7f1", "Subject", "")

        mock_request.assert_not_called()

    @patch('requests.request')
    def test_send_to_contact_raises_what_the_api_refuses_with(self, mock_request):
        """Test that the API's refusal is raised with its status and message"""
        import requests

        response = MagicMock()
        response.status_code = 400
        response.json.return_value = {"message": "This contact unsubscribed from emails."}
        response.raise_for_status.side_effect = requests.HTTPError(response=response)
        mock_request.return_value = response

        with self.assertRaises(Exception) as raised:
            self.ccai.email.send_to_contact("c7f1", "Subject", "<p>Hi</p>")

        self.assertIn("API Error: 400", str(raised.exception))
        self.assertIn("This contact unsubscribed from emails.", str(raised.exception))

    @patch('requests.request')
    def test_get_senders(self, mock_request):
        """Test getting the client's senders"""
        mock_response = MagicMock()
        mock_response.json.return_value = [
            {"senderEmail": "support@acme.com", "senderName": "Acme Support", "replyEmail": "help@acme.com", "default": True},
            {"senderEmail": "sales@acme.com", "senderName": None, "replyEmail": "sales@acme.com", "default": False},
        ]
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        senders = self.ccai.email.get_senders()

        kwargs = mock_request.call_args.kwargs
        self.assertEqual(kwargs["method"], "GET")
        self.assertEqual(kwargs["url"], "https://email-campaigns.cloudcontactai.com/api/v1/contacts/senders")
        self.assertEqual(kwargs["headers"]["AccountId"], "test-client-id")
        self.assertEqual([s.sender_email for s in senders], ["support@acme.com", "sales@acme.com"])
        self.assertTrue(senders[0].default)
        self.assertFalse(senders[1].default)
        self.assertEqual(senders[0].sender_name, "Acme Support")
        self.assertIsNone(senders[1].sender_name)
        self.assertEqual(senders[1].reply_email, "sales@acme.com")

    @patch('requests.request')
    def test_get_senders_of_a_client_without_an_email_provider_is_empty(self, mock_request):
        """Test an empty list"""
        mock_response = MagicMock()
        mock_response.json.return_value = []
        mock_response.raise_for_status.return_value = None
        mock_request.return_value = mock_response

        self.assertEqual(self.ccai.email.get_senders(), [])

    @patch('requests.request')
    def test_get_senders_raises_what_the_api_refuses_with(self, mock_request):
        """Test that an error is raised"""
        import requests

        response = MagicMock()
        response.status_code = 401
        response.json.return_value = {"message": "Unauthorized"}
        response.raise_for_status.side_effect = requests.HTTPError(response=response)
        mock_request.return_value = response

        with self.assertRaisesRegex(Exception, "API Error: 401"):
            self.ccai.email.get_senders()


if __name__ == '__main__':
    unittest.main()
