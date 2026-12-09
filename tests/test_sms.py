"""
Tests for the SMS service

:license: MIT
:copyright: 2025 CloudContactAI LLC
"""

import unittest
from unittest.mock import patch, MagicMock

from ccai_python import CCAI, Account, SMSOptions



class TestSMS(unittest.TestCase):
    """Test cases for the SMS service"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.client_id = "2682"
        self.api_key = "eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiJpbmZvQGFsbGNvZGUuY29tIiwiaXNzIjoiY2xvdWRjb250YWN0IiwibmJmIjoxNzE5NDQwMjM2LCJpYXQiOjE3MTk0NDAyMzYsInJvbGUiOiJVU0VSIiwiY2xpZW50SWQiOjI2ODIsImlkIjoyNzY0LCJ0eXBlIjoiQVBJX0tFWSIsImtleV9yYW5kb21faWQiOiI1MGRiOTUzZC1hMjUxLTRmZjMtODI5Yi01NjIyOGRhOGE1YTAifQ.PKVjXYHdjBMum9cTgLzFeY2KIb9b2tjawJ0WXalsb8Bckw1RuxeiYKS1bw5Cc36_Rfmivze0T7r-Zy0PVj2omDLq65io0zkBzIEJRNGDn3gx_AqmBrJ3yGnz9s0WTMr2-F1TFPUByzbj1eSOASIKeI7DGufTA5LDrRclVkz32Oo"
        self.ccai = CCAI(client_id=self.client_id, api_key=self.api_key)
        
        # Sample account
        self.account = Account(
            first_name="John",
            last_name="Doe",
            phone="+14156961732"
        )
        
        # Sample message and title
        self.message = "Hello ${first_name}, this is a test message!"
        self.title = "Test Campaign"
    
    @patch.object(CCAI, 'request')
    def test_send(self, mock_request):
        """Test sending SMS to multiple recipients"""
        # Mock response
        mock_request.return_value = {
            "id": "msg-123",
            "status": "sent",
            "campaign_id": "camp-456",
            "messages_sent": 1,
            "timestamp": "2025-06-06T12:00:00Z"
        }
        
        # Send SMS
        response = self.ccai.sms.send(
            accounts=[self.account],
            message=self.message,
            title=self.title
        )
        
        # Verify response
        self.assertEqual(response.id, "msg-123")
        self.assertEqual(response.status, "sent")
        self.assertEqual(response.campaign_id, "camp-456")
        self.assertEqual(response.messages_sent, 1)
        self.assertEqual(response.timestamp, "2025-06-06T12:00:00Z")
        
        # Verify request was made correctly
        mock_request.assert_called_with(
            method="post",
            endpoint=f"/clients/{self.client_id}/campaigns/direct",
            data={
                "accounts": [
                    {
                        "firstName": "John",
                        "lastName": "Doe",
                        "phone": "+14156961732"
                    }
                ],
                "message": self.message,
                "title": self.title
            },
            timeout=30
        )
    
    @patch.object(CCAI, 'request')
    def test_send_with_dict_accounts(self, mock_request):
        """Test sending SMS with dictionary accounts"""
        # Mock response
        mock_request.return_value = {"id": "msg-123", "status": "sent"}
        
        # Send SMS with dictionary accounts
        response = self.ccai.sms.send(
            accounts=[{
                "first_name": "John",
                "last_name": "Doe",
                "phone": "+14156961732"
            }],
            message=self.message,
            title=self.title
        )
        
        # Verify response
        self.assertEqual(response.id, "msg-123")
        self.assertEqual(response.status, "sent")
        
        # Verify request was made correctly
        mock_request.assert_called_with(
            method="post",
            endpoint=f"/clients/{self.client_id}/campaigns/direct",
            data={
                "accounts": [
                    {
                        "firstName": "John",
                        "lastName": "Doe",
                        "phone": "+14156961732"
                    }
                ],
                "message": self.message,
                "title": self.title
            },
            timeout=30
        )
    
    @patch.object(CCAI, 'request')
    def test_send_single(self, mock_request):
        """Test sending SMS to a single recipient"""
        # Mock response
        mock_request.return_value = {"id": "msg-123", "status": "sent"}
        
        # Send SMS to a single recipient
        response = self.ccai.sms.send_single(
            first_name="Jane",
            last_name="Smith",
            phone="+14156961732",
            message="Hi ${first_name}, thanks for your interest!",
            title="Single Message Test"
        )
        
        # Verify response
        self.assertEqual(response.id, "msg-123")
        self.assertEqual(response.status, "sent")
        
        # Verify request was made correctly
        mock_request.assert_called_with(
            method="post",
            endpoint=f"/clients/{self.client_id}/campaigns/direct",
            data={
                "accounts": [
                    {
                        "firstName": "Jane",
                        "lastName": "Smith",
                        "phone": "+14156961732"
                    }
                ],
                "message": "Hi ${first_name}, thanks for your interest!",
                "title": "Single Message Test"
            },
            timeout=30
        )
    
    @patch.object(CCAI, 'request')
    def test_send_with_options(self, mock_request):
        """Test sending SMS with options"""
        # Mock response
        mock_request.return_value = {"id": "msg-123", "status": "sent"}
        
        # Create progress tracking callback
        progress_updates = []
        def track_progress(status: str):
            progress_updates.append(status)
        
        # Create options
        options = SMSOptions(
            timeout=60,
            retries=3,
            on_progress=track_progress
        )
        
        # Send SMS with options
        response = self.ccai.sms.send(
            accounts=[self.account],
            message=self.message,
            title=self.title,
            options=options
        )
        
        # Verify response
        self.assertEqual(response.id, "msg-123")
        self.assertEqual(response.status, "sent")
        
        # Verify progress updates
        self.assertEqual(progress_updates, [
            "Preparing to send SMS",
            "Sending SMS",
            "SMS sent successfully"
        ])
        
        # Verify request was made correctly
        mock_request.assert_called_with(
            method="post",
            endpoint=f"/clients/{self.client_id}/campaigns/direct",
            data={
                "accounts": [
                    {
                        "firstName": "John",
                        "lastName": "Doe",
                        "phone": "+14156961732"
                    }
                ],
                "message": self.message,
                "title": self.title
            },
            timeout=60
        )
    
    @patch.object(CCAI, 'request')
    def test_send_with_data_and_message_data(self, mock_request):
        """Test that data and messageData are included in the request payload"""
        mock_request.return_value = {
            "id": "msg-cf-123",
            "status": "sent",
            "message": "SMS sent successfully",
            "responseId": "resp-abc-456",
        }

        account = Account(
            first_name="John",
            last_name="Doe",
            phone="+14156961732",
            data={"city": "Miami", "country": "USA", "plan": "premium"},
            message_data='{"source":"python-sdk-test"}',
        )

        response = self.ccai.sms.send(
            accounts=[account],
            message="Hello ${firstName} from ${city}!",
            title="Test data fields"
        )

        # Verify payload contains "data" and "messageData" keys (wire format)
        call_args = mock_request.call_args
        payload = call_args.kwargs.get("data") or call_args[1].get("data")
        sent_account = payload["accounts"][0]
        self.assertEqual(sent_account["data"], {"city": "Miami", "country": "USA", "plan": "premium"})
        self.assertEqual(sent_account["messageData"], '{"source":"python-sdk-test"}')
        self.assertNotIn("message_data", sent_account)

        # Verify response fields
        self.assertEqual(response.message, "SMS sent successfully")
        self.assertEqual(response.response_id, "resp-abc-456")

    @patch.object(CCAI, 'request')
    def test_response_message_and_response_id(self, mock_request):
        """Test that message and response_id are returned from API response"""
        mock_request.return_value = {
            "id": "msg-123",
            "status": "sent",
            "message": "SMS sent successfully",
            "responseId": "resp-id-xyz",
        }

        response = self.ccai.sms.send(
            accounts=[self.account],
            message=self.message,
            title=self.title
        )

        self.assertEqual(response.message, "SMS sent successfully")
        self.assertEqual(response.response_id, "resp-id-xyz")

    def test_validation(self):
        """Test input validation"""
        # Test empty accounts
        with self.assertRaises(ValueError):
            self.ccai.sms.send(
                accounts=[],
                message=self.message,
                title=self.title
            )
        
        # Test empty message
        with self.assertRaises(ValueError):
            self.ccai.sms.send(
                accounts=[self.account],
                message="",
                title=self.title
            )
        
        # Test empty title
        with self.assertRaises(ValueError):
            self.ccai.sms.send(
                accounts=[self.account],
                message=self.message,
                title=""
            )


    @patch.object(CCAI, 'request')
    def test_send_with_template_id(self, mock_request):
        """Test sending SMS with a template ID"""
        mock_request.return_value = {
            "id": "msg-tpl-1",
            "status": "sent",
            "campaign_id": "camp-tpl-1"
        }

        response = self.ccai.sms.send_with_template(
            accounts=[self.account],
            template_id=12345,
            title="Template Campaign"
        )

        self.assertEqual(response.id, "msg-tpl-1")

        call_args = mock_request.call_args
        payload = call_args.kwargs.get("data") or call_args[1].get("data")
        self.assertEqual(payload["templateId"], 12345)
        self.assertEqual(payload["message"], "")

    @patch.object(CCAI, 'request')
    def test_send_single_with_template_id(self, mock_request):
        """Test sending SMS to a single recipient with a template ID"""
        mock_request.return_value = {"id": "msg-tpl-2", "status": "sent"}

        response = self.ccai.sms.send_single_with_template(
            first_name="Jane",
            last_name="Smith",
            phone="+14156961732",
            template_id=99,
            title="Single Template Campaign"
        )

        self.assertEqual(response.id, "msg-tpl-2")

        call_args = mock_request.call_args
        payload = call_args.kwargs.get("data") or call_args[1].get("data")
        self.assertEqual(payload["templateId"], 99)

    @patch.object(CCAI, 'request')
    def test_send_to_contact(self, mock_request):
        """Test sending one SMS to an existing contact"""
        mock_request.return_value = {"id": 98231, "status": "PENDING", "message": "Hi Jane", "segments": 1}

        result = self.ccai.sms.send_to_contact("c7f1", "Hi Jane")

        mock_request.assert_called_once()
        kwargs = mock_request.call_args.kwargs
        self.assertEqual(kwargs["method"], "post")
        self.assertEqual(kwargs["endpoint"], "/v2/messages/contact/c7f1/send")
        self.assertEqual(kwargs["data"], {"message": "Hi Jane"})
        self.assertEqual(result.id, 98231)
        self.assertEqual(result.status, "PENDING")
        self.assertEqual(result.message, "Hi Jane")
        self.assertEqual(result.segments, 1)

    @patch.object(CCAI, 'request')
    def test_send_to_contact_with_picture_sends_an_mms(self, mock_request):
        """Test that a picture file key is sent with the message"""
        mock_request.return_value = {"id": 1, "status": "PENDING"}

        self.ccai.sms.send_to_contact("c7f1", "Look", "clients/1/cat.png")

        self.assertEqual(
            mock_request.call_args.kwargs["data"],
            {"message": "Look", "pictureFileKey": "clients/1/cat.png"},
        )

    @patch.object(CCAI, 'request')
    def test_send_to_contact_encodes_the_contact_id(self, mock_request):
        """Test that the contact id is encoded in the path"""
        mock_request.return_value = {"id": 1, "status": "PENDING"}

        self.ccai.sms.send_to_contact("a b/c", "Hi")

        self.assertEqual(mock_request.call_args.kwargs["endpoint"], "/v2/messages/contact/a%20b%2Fc/send")

    @patch.object(CCAI, 'request')
    def test_send_to_contact_needs_a_contact_and_a_message(self, mock_request):
        """Test that nothing is sent without a contact id or a message"""
        with self.assertRaisesRegex(ValueError, "Contact ID is required"):
            self.ccai.sms.send_to_contact("", "Hi")
        with self.assertRaisesRegex(ValueError, "Message is required"):
            self.ccai.sms.send_to_contact("c7f1", "")

        mock_request.assert_not_called()

    @patch('requests.request')
    def test_send_to_contact_raises_what_the_api_refuses_with(self, mock_request):
        """Test that the API's refusal (unknown contact, no phone, plan limit) is raised"""
        import requests
        from ccai_python.ccai import APIError

        response = MagicMock()
        response.status_code = 404
        response.json.return_value = {"message": "Contact not found."}
        response.raise_for_status.side_effect = requests.HTTPError(response=response)
        mock_request.return_value = response

        with self.assertRaises(APIError) as raised:
            self.ccai.sms.send_to_contact("missing", "Hi")

        self.assertEqual(raised.exception.status_code, 404)
        self.assertIn("Contact not found.", str(raised.exception))
        called_url = mock_request.call_args.kwargs["url"]
        self.assertTrue(called_url.endswith("/v2/messages/contact/missing/send"))


if __name__ == '__main__':
    unittest.main()
