import unittest

from utilities import validate_handshake_payload


class TestUtilities(unittest.TestCase):
    def test_validate_handshake_payload_valid(self):
        payload = {
            "type": "handshake",
            "clientId": "client-01",
            "token": "secret-token",
            "capabilities": ["ws", "http"],
            "sessionMetadata": {"app": "iot-gateway-client"},
        }

        valid, error = validate_handshake_payload(payload)

        self.assertTrue(valid)
        self.assertEqual(error, "")

    def test_validate_handshake_payload_missing_required_fields(self):
        payload = {
            "type": "handshake",
            "clientId": "client-01",
            "capabilities": ["ws"],
        }

        valid, error = validate_handshake_payload(payload)

        self.assertFalse(valid)
        self.assertIn("token", error)

    def test_validate_handshake_payload_invalid_capabilities(self):
        payload = {
            "type": "handshake",
            "clientId": "client-01",
            "token": "secret-token",
            "capabilities": "not-a-list",
        }

        valid, error = validate_handshake_payload(payload)

        self.assertFalse(valid)
        self.assertIn("capabilities", error)

    def test_validate_handshake_payload_bad_type(self):
        payload = {
            "type": "ping",
            "clientId": "client-01",
            "token": "secret-token",
            "capabilities": ["ws"],
        }

        valid, error = validate_handshake_payload(payload)

        self.assertFalse(valid)
        self.assertIn("type\": \"handshake\"", error)


if __name__ == "__main__":
    unittest.main()
