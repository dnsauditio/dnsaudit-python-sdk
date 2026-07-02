import unittest
from unittest.mock import patch, MagicMock
from dnsaudit import Client, DNSAuditError, AuthenticationError

class TestClient(unittest.TestCase):
    
    def test_missing_api_key(self):
        with patch("os.getenv", return_value=None):
            with self.assertRaises(AuthenticationError):
                Client()
                
    @patch("httpx.Client")
    def test_scan_success(self, mock_httpx):
        # Setup mock
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {"domain": "example.com", "grade": {"grade": "A"}}
        
        mock_client_instance = MagicMock()
        mock_client_instance.get.return_value = mock_resp
        mock_httpx.return_value = mock_client_instance
        
        # Run test
        client = Client(api_key="test-key")
        res = client.scan("example.com")
        
        self.assertEqual(res["domain"], "example.com")
        self.assertEqual(res["grade"]["grade"], "A")
        mock_client_instance.get.assert_called_once()

    @patch("httpx.Client")
    def test_api_error_handling(self, mock_httpx):
        mock_resp = MagicMock()
        mock_resp.status_code = 403
        mock_resp.json.return_value = {"error": "Forbidden", "message": "Invalid API key"}
        
        mock_client_instance = MagicMock()
        mock_client_instance.get.return_value = mock_resp
        mock_httpx.return_value = mock_client_instance
        
        client = Client(api_key="test-key")
        with self.assertRaises(DNSAuditError) as context:
            client.scan("example.com")
            
        self.assertIn("Forbidden", str(context.exception))

if __name__ == "__main__":
    unittest.main()
