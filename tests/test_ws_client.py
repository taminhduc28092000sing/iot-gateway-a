import json
import unittest
from unittest.mock import MagicMock, patch

from ws_client import WebSocketManager


class TestWebSocketManager(unittest.TestCase):
    @patch("ws_client.WebSocketApp")
    def test_send_handshake_valid_payload(self, mock_ws_app_cls):
        logger = MagicMock()
        sender = WebSocketManager(logger)
        sender.ws_app = MagicMock()
        sender.connected = True

        payload = {
            "type": "handshake",
            "clientId": "client-01",
            "token": "secret-token",
            "capabilities": ["ws", "http"],
        }

        sender.send_handshake(payload)

        sender.ws_app.send.assert_called_once_with(json.dumps(payload))
        logger.log.assert_any_call("Sending WebSocket handshake...")

    @patch("ws_client.WebSocketApp")
    def test_send_handshake_invalid_payload(self, mock_ws_app_cls):
        logger = MagicMock()
        sender = WebSocketManager(logger)
        sender.ws_app = MagicMock()
        sender.connected = True

        payload = {
            "type": "handshake",
            "clientId": "client-01",
            "capabilities": ["ws"],
        }

        sender.send_handshake(payload)

        sender.ws_app.send.assert_not_called()
        logger.log.assert_any_call(
            "Handshake validation failed: Handshake payload missing required fields: token"
        )

    def test_connect_stores_handshake_payload(self):
        logger = MagicMock()
        sender = WebSocketManager(logger)

        sender.ws_app = MagicMock()
        sender.ws_app.run_forever = MagicMock()

        handshake = {
            "type": "handshake",
            "clientId": "client-01",
            "token": "secret-token",
            "capabilities": ["ws", "http"],
        }

        sender.connect("ws://example.com", handshake_payload=handshake)

        self.assertEqual(sender.handshake_payload, handshake)

    def test_on_open_sends_handshake(self):
        logger = MagicMock()
        sender = WebSocketManager(logger)
        sender.ws_app = MagicMock()
        sender.ws_app.send = MagicMock()

        sender.handshake_payload = {
            "type": "handshake",
            "clientId": "client-01",
            "token": "secret-token",
            "capabilities": ["ws", "http"],
        }

        sender._on_open(None)

        sender.ws_app.send.assert_called_once_with(
            json.dumps(sender.handshake_payload)
        )
        logger.log.assert_any_call("Sending WebSocket handshake...")


if __name__ == "__main__":
    unittest.main()
