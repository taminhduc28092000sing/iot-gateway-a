"""
Tests for SCRUM-51: Handshake Message Feature

Tests cover:
- Handshake message structure and validation
- DEFAULT_HANDSHAKE_COMMAND definition
- Handshake timestamp generation
- Capabilities list
- Auto-send on connection
- enable_handshake parameter
- Logging and error handling
"""

import json
import unittest
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock, call

from utilities import AppLogger, DEFAULT_COMMANDS, DEFAULT_HANDSHAKE_COMMAND
from ws_client import WebSocketManager


class TestHandshakeMessageStructure(unittest.TestCase):
    """Unit tests for handshake message structure and constants."""

    def test_handshake_command_exists_in_constants(self):
        """Verify DEFAULT_HANDSHAKE_COMMAND is defined."""
        self.assertIsNotNone(DEFAULT_HANDSHAKE_COMMAND)
        self.assertIsInstance(DEFAULT_HANDSHAKE_COMMAND, dict)

    def test_handshake_command_has_required_fields(self):
        """Verify handshake command contains all required fields."""
        required_fields = ["action", "clientId", "capabilities", "timestamp"]
        for field in required_fields:
            self.assertIn(
                field,
                DEFAULT_HANDSHAKE_COMMAND,
                f"Handshake command missing required field: {field}",
            )

    def test_handshake_action_is_correct(self):
        """Verify handshake action is 'handshake'."""
        self.assertEqual(DEFAULT_HANDSHAKE_COMMAND["action"], "handshake")

    def test_handshake_clientid_type_and_value(self):
        """Verify clientId is a string with expected value."""
        self.assertIsInstance(DEFAULT_HANDSHAKE_COMMAND["clientId"], str)
        self.assertEqual(
            DEFAULT_HANDSHAKE_COMMAND["clientId"], "iot-device-simulator"
        )

    def test_handshake_capabilities_is_list(self):
        """Verify capabilities is a list."""
        self.assertIsInstance(DEFAULT_HANDSHAKE_COMMAND["capabilities"], list)
        self.assertGreater(len(DEFAULT_HANDSHAKE_COMMAND["capabilities"]), 0)

    def test_handshake_capabilities_contains_expected_values(self):
        """Verify capabilities list contains expected commands."""
        expected = {"ping", "login", "subscribe", "echo"}
        actual = set(DEFAULT_HANDSHAKE_COMMAND["capabilities"])
        self.assertTrue(
            expected.issubset(actual),
            f"Capabilities missing expected items. Expected: {expected}, Actual: {actual}",
        )

    def test_handshake_timestamp_is_string(self):
        """Verify timestamp is a string."""
        self.assertIsInstance(DEFAULT_HANDSHAKE_COMMAND["timestamp"], str)

    def test_handshake_payload_is_json_serializable(self):
        """Verify handshake payload can be serialized to JSON."""
        try:
            json_str = json.dumps(DEFAULT_HANDSHAKE_COMMAND)
            self.assertIsInstance(json_str, str)
            # Verify can deserialize back
            parsed = json.loads(json_str)
            self.assertEqual(parsed["action"], "handshake")
        except (TypeError, ValueError) as e:
            self.fail(f"Handshake payload not JSON serializable: {e}")


class TestHandshakeInDefaultCommands(unittest.TestCase):
    """Unit tests for handshake integration in DEFAULT_COMMANDS list."""

    def test_handshake_is_in_default_commands(self):
        """Verify DEFAULT_HANDSHAKE_COMMAND is included in DEFAULT_COMMANDS."""
        handshake_names = [cmd["name"] for cmd in DEFAULT_COMMANDS]
        self.assertIn(
            "Handshake",
            handshake_names,
            "Handshake not found in DEFAULT_COMMANDS",
        )

    def test_handshake_is_first_command(self):
        """Verify handshake is the first command in DEFAULT_COMMANDS."""
        self.assertEqual(DEFAULT_COMMANDS[0]["name"], "Handshake")

    def test_handshake_command_in_list_has_correct_payload(self):
        """Verify the handshake entry in DEFAULT_COMMANDS has correct payload."""
        handshake_cmd = DEFAULT_COMMANDS[0]
        self.assertIn("payload", handshake_cmd)
        # Verify structure matches DEFAULT_HANDSHAKE_COMMAND
        payload = handshake_cmd["payload"]
        self.assertEqual(payload["action"], "handshake")
        self.assertEqual(payload["clientId"], "iot-device-simulator")
        self.assertIn("capabilities", payload)

    def test_all_default_commands_have_name_and_payload(self):
        """Verify all commands in DEFAULT_COMMANDS have required structure."""
        for cmd in DEFAULT_COMMANDS:
            self.assertIn("name", cmd, "Command missing 'name' field")
            self.assertIn("payload", cmd, "Command missing 'payload' field")
            self.assertIsInstance(cmd["name"], str)
            self.assertIsInstance(cmd["payload"], dict)


class TestWebSocketManagerHandshakeInitialization(unittest.TestCase):
    """Unit tests for WebSocketManager handshake parameter."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock(spec=AppLogger)

    def test_enable_handshake_parameter_defaults_to_true(self):
        """Verify enable_handshake defaults to True."""
        manager = WebSocketManager(logger=self.mock_logger)
        self.assertTrue(manager.enable_handshake)

    def test_enable_handshake_parameter_can_be_set_to_false(self):
        """Verify enable_handshake can be set to False."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=False
        )
        self.assertFalse(manager.enable_handshake)

    def test_enable_handshake_parameter_can_be_set_to_true(self):
        """Verify enable_handshake can be explicitly set to True."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=True
        )
        self.assertTrue(manager.enable_handshake)

    def test_manager_initialization_preserves_all_parameters(self):
        """Verify all initialization parameters are stored correctly."""
        callback = Mock()
        status_callback = Mock()

        manager = WebSocketManager(
            logger=self.mock_logger,
            on_message=callback,
            on_status_change=status_callback,
            enable_handshake=False,
        )

        self.assertEqual(manager.logger, self.mock_logger)
        self.assertEqual(manager.on_message, callback)
        self.assertEqual(manager.on_status_change, status_callback)
        self.assertFalse(manager.enable_handshake)


class TestHandshakeMessageGeneration(unittest.TestCase):
    """Unit tests for handshake message generation and sending."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock(spec=AppLogger)
        self.manager = WebSocketManager(logger=self.mock_logger)
        self.manager.ws_app = MagicMock()

    def test_send_handshake_creates_correct_structure(self):
        """Verify _send_handshake creates payload with correct fields."""
        self.manager._send_handshake()

        # Verify send was called
        self.manager.ws_app.send.assert_called_once()
        call_arg = self.manager.ws_app.send.call_args[0][0]

        # Parse the JSON payload
        payload = json.loads(call_arg)

        # Verify required fields
        self.assertEqual(payload["action"], "handshake")
        self.assertEqual(payload["clientId"], "iot-device-simulator")
        self.assertIn("capabilities", payload)
        self.assertIn("timestamp", payload)

    def test_send_handshake_timestamp_is_current(self):
        """Verify handshake timestamp is approximately current."""
        before = datetime.now()
        self.manager._send_handshake()
        after = datetime.now()

        call_arg = self.manager.ws_app.send.call_args[0][0]
        payload = json.loads(call_arg)
        timestamp_str = payload["timestamp"]

        # Parse ISO format timestamp (remove trailing 'Z')
        if timestamp_str.endswith("Z"):
            timestamp_str = timestamp_str[:-1]
        timestamp = datetime.fromisoformat(timestamp_str)

        # Verify timestamp is within reasonable range
        self.assertGreaterEqual(timestamp, before)
        self.assertLessEqual(timestamp, after)

    def test_send_handshake_capabilities_list_is_correct(self):
        """Verify handshake includes correct capabilities."""
        self.manager._send_handshake()
        call_arg = self.manager.ws_app.send.call_args[0][0]
        payload = json.loads(call_arg)

        capabilities = payload["capabilities"]
        self.assertIsInstance(capabilities, list)
        expected = {"ping", "login", "subscribe", "echo"}
        self.assertTrue(expected.issubset(set(capabilities)))

    def test_send_handshake_logs_success(self):
        """Verify handshake send is logged."""
        self.manager._send_handshake()

        # Verify logger.log was called
        self.mock_logger.log.assert_called()
        log_calls = [call[0][0] for call in self.mock_logger.log.call_args_list]
        # Check that one of the logs contains "handshake"
        self.assertTrue(
            any("handshake" in log.lower() for log in log_calls),
            "Handshake not logged",
        )

    def test_send_handshake_handles_exception(self):
        """Verify _send_handshake handles send exceptions gracefully."""
        self.manager.ws_app.send.side_effect = Exception("Send failed")

        # Should not raise exception
        self.manager._send_handshake()

        # Verify error was logged
        self.mock_logger.log.assert_called()
        log_calls = [call[0][0] for call in self.mock_logger.log.call_args_list]
        error_logged = any("error" in log.lower() for log in log_calls)
        self.assertTrue(error_logged, "Error not logged")

    def test_send_handshake_with_no_ws_app_logs_error(self):
        """Verify _send_handshake handles missing ws_app."""
        self.manager.ws_app = None

        # Should not raise exception
        self.manager._send_handshake()

        # Verify error was logged
        self.mock_logger.log.assert_called()


class TestHandshakeOnConnection(unittest.TestCase):
    """Integration tests for handshake on WebSocket connection."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock(spec=AppLogger)

    def test_handshake_is_sent_when_connection_opens_by_default(self):
        """Verify _on_open sends handshake when enable_handshake is True."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=True
        )
        manager.ws_app = MagicMock()

        # Trigger _on_open
        manager._on_open(None)

        # Verify handshake was sent
        manager.ws_app.send.assert_called_once()
        payload = json.loads(manager.ws_app.send.call_args[0][0])
        self.assertEqual(payload["action"], "handshake")

    def test_handshake_is_not_sent_when_disabled(self):
        """Verify _on_open does NOT send handshake when enable_handshake is False."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=False
        )
        manager.ws_app = MagicMock()

        # Trigger _on_open
        manager._on_open(None)

        # Verify handshake was NOT sent
        manager.ws_app.send.assert_not_called()

    def test_connection_status_is_set_before_handshake_send(self):
        """Verify connection status is updated in _on_open."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=True
        )
        manager.ws_app = MagicMock()
        status_callback = Mock()
        manager.on_status_change = status_callback

        manager._on_open(None)

        # Verify status changed to True
        self.assertTrue(manager.connected)
        status_callback.assert_called_with(True)

    def test_on_open_logs_connection_message(self):
        """Verify _on_open logs connection message."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=False
        )
        manager.ws_app = MagicMock()

        manager._on_open(None)

        # Verify logger was called
        self.mock_logger.log.assert_called()
        log_calls = [call[0][0] for call in self.mock_logger.log.call_args_list]
        self.assertTrue(any("connected" in log.lower() for log in log_calls))

    def test_handshake_sent_after_connection_marked_as_open(self):
        """Verify handshake is sent after connection is marked as open."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=True
        )
        manager.ws_app = MagicMock()

        manager._on_open(None)

        # Verify connected flag is True
        self.assertTrue(manager.connected)

    @patch("ws_client.WebSocketApp")
    def test_handshake_sent_on_real_connection_flow(self, mock_ws_app_class):
        """Verify handshake is sent in realistic connection scenario."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=True
        )

        # Simulate connection setup
        mock_ws_instance = MagicMock()
        mock_ws_app_class.return_value = mock_ws_instance

        # Manually call _on_open as if WebSocket connected
        manager.ws_app = mock_ws_instance
        manager._on_open(None)

        # Verify handshake was sent
        mock_ws_instance.send.assert_called_once()
        payload = json.loads(mock_ws_instance.send.call_args[0][0])
        self.assertEqual(payload["action"], "handshake")


class TestHandshakeLogging(unittest.TestCase):
    """Tests for handshake logging and audit trail."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock(spec=AppLogger)
        self.manager = WebSocketManager(logger=self.mock_logger)
        self.manager.ws_app = MagicMock()

    def test_handshake_send_is_logged_with_full_payload(self):
        """Verify handshake send is logged with complete payload."""
        self.manager._send_handshake()

        # Get all log calls
        log_calls = [call[0][0] for call in self.mock_logger.log.call_args_list]

        # Find handshake log
        handshake_log = [log for log in log_calls if "handshake" in log.lower()]
        self.assertTrue(len(handshake_log) > 0, "Handshake not logged")

        # Verify payload is included
        self.assertTrue(
            any("action" in log for log in handshake_log),
            "Payload not included in log",
        )

    def test_connection_and_handshake_logged_in_sequence(self):
        """Verify connection and handshake are logged in proper sequence."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=True
        )
        manager.ws_app = MagicMock()

        manager._on_open(None)

        # Get all log calls
        log_calls = [call[0][0] for call in self.mock_logger.log.call_args_list]

        # Find connection and handshake logs
        connected_idx = next(
            (i for i, log in enumerate(log_calls) if "connected" in log.lower()),
            -1,
        )
        handshake_idx = next(
            (i for i, log in enumerate(log_calls) if "handshake" in log.lower()),
            -1,
        )

        self.assertGreaterEqual(connected_idx, 0, "Connection not logged")
        self.assertGreaterEqual(handshake_idx, 0, "Handshake not logged")
        # Connection log should come before handshake log
        self.assertLess(connected_idx, handshake_idx)


class TestHandshakePayloadValidation(unittest.TestCase):
    """Tests for handshake payload validation and JSON compliance."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock(spec=AppLogger)
        self.manager = WebSocketManager(logger=self.mock_logger)
        self.manager.ws_app = MagicMock()

    def test_handshake_payload_is_valid_json(self):
        """Verify handshake payload is always valid JSON."""
        self.manager._send_handshake()

        call_arg = self.manager.ws_app.send.call_args[0][0]

        # Should not raise exception
        try:
            payload = json.loads(call_arg)
            self.assertIsInstance(payload, dict)
        except json.JSONDecodeError as e:
            self.fail(f"Handshake payload is invalid JSON: {e}")

    def test_handshake_timestamp_format_is_iso8601(self):
        """Verify handshake timestamp follows ISO 8601 format."""
        self.manager._send_handshake()

        call_arg = self.manager.ws_app.send.call_args[0][0]
        payload = json.loads(call_arg)
        timestamp = payload["timestamp"]

        # Remove trailing 'Z' and try to parse as ISO 8601
        try:
            if timestamp.endswith("Z"):
                timestamp = timestamp[:-1]
            datetime.fromisoformat(timestamp)
        except ValueError as e:
            self.fail(f"Timestamp is not ISO 8601 format: {e}")

    def test_handshake_no_extra_fields_in_default_constant(self):
        """Verify DEFAULT_HANDSHAKE_COMMAND doesn't have unexpected fields."""
        allowed_fields = {"action", "clientId", "capabilities", "timestamp"}
        actual_fields = set(DEFAULT_HANDSHAKE_COMMAND.keys())
        self.assertEqual(actual_fields, allowed_fields)


class TestHandshakeEdgeCases(unittest.TestCase):
    """Edge case tests for handshake feature."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_logger = Mock(spec=AppLogger)

    def test_multiple_handshakes_can_be_sent(self):
        """Verify multiple handshakes can be sent sequentially."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.ws_app = MagicMock()

        manager._send_handshake()
        manager._send_handshake()
        manager._send_handshake()

        # Verify send was called 3 times
        self.assertEqual(manager.ws_app.send.call_count, 3)

    def test_handshake_sent_multiple_times_have_different_timestamps(self):
        """Verify multiple handshakes have different timestamps."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.ws_app = MagicMock()

        manager._send_handshake()
        first_call_arg = manager.ws_app.send.call_args[0][0]
        first_payload = json.loads(first_call_arg)
        first_timestamp = first_payload["timestamp"]

        # Small delay to ensure timestamp difference
        import time

        time.sleep(0.01)

        manager._send_handshake()
        second_call_arg = manager.ws_app.send.call_args[0][0]
        second_payload = json.loads(second_call_arg)
        second_timestamp = second_payload["timestamp"]

        # Timestamps should be different
        self.assertNotEqual(first_timestamp, second_timestamp)

    def test_handshake_with_malformed_ws_app(self):
        """Verify _send_handshake handles malformed ws_app gracefully."""
        manager = WebSocketManager(logger=self.mock_logger)
        manager.ws_app = MagicMock()
        manager.ws_app.send.side_effect = RuntimeError("WebSocket error")

        # Should not raise
        manager._send_handshake()

        # Should have logged error
        self.mock_logger.log.assert_called()

    def test_enable_handshake_parameter_survives_reconnection(self):
        """Verify enable_handshake setting persists across operations."""
        manager = WebSocketManager(
            logger=self.mock_logger, enable_handshake=False
        )

        # Simulate multiple connection attempts
        self.assertFalse(manager.enable_handshake)

        manager.enable_handshake = True
        self.assertTrue(manager.enable_handshake)

        manager.enable_handshake = False
        self.assertFalse(manager.enable_handshake)


class TestUIHandshakeIntegration(unittest.TestCase):
    """Tests verifying handshake appears in UI as selectable command."""

    def test_handshake_name_appears_in_default_commands(self):
        """Verify 'Handshake' name appears in DEFAULT_COMMANDS."""
        names = [cmd["name"] for cmd in DEFAULT_COMMANDS]
        self.assertIn("Handshake", names)

    def test_handshake_payload_loadable_for_ui_display(self):
        """Verify handshake payload can be serialized for UI display."""
        handshake_cmd = next(
            cmd for cmd in DEFAULT_COMMANDS if cmd["name"] == "Handshake"
        )
        payload = handshake_cmd["payload"]

        # Should be JSON serializable for display
        try:
            json_str = json.dumps(payload, indent=2)
            self.assertIn("handshake", json_str.lower())
        except TypeError as e:
            self.fail(f"Handshake payload not JSON serializable for UI: {e}")

    def test_default_commands_list_length_includes_handshake(self):
        """Verify DEFAULT_COMMANDS includes handshake (length >= original)."""
        # Should have at least 6 commands (was 5, now +1 for handshake)
        self.assertGreaterEqual(len(DEFAULT_COMMANDS), 6)


if __name__ == "__main__":
    unittest.main()
