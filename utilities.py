from datetime import datetime
from typing import Any, Dict, Tuple


DEFAULT_COMMANDS = [
    {
        "name": "Ping",
        "payload": {
            "action": "ping",
            "timestamp": "2026-03-27T12:00:00Z",
        },
    },
    {
        "name": "Login",
        "payload": {
            "action": "login",
            "username": "demo_user",
            "token": "replace-me",
        },
    },
    {
        "name": "Subscribe",
        "payload": {
            "action": "subscribe",
            "channel": "events",
        },
    },
    {
        "name": "Echo",
        "payload": {
            "action": "echo",
            "message": "hello from tkinter client",
        },
    },
    {
        "name": "Handshake",
        "payload": {
            "type": "handshake",
            "clientId": "demo-client",
            "token": "replace-with-token",
            "capabilities": ["ws", "http"],
            "sessionMetadata": {
                "app": "iot-gateway-client",
                "version": "1.0",
            },
        },
    },
    {
        "name": "HTTP POST sample",
        "payload": {
            "method": "POST",
            "path": "/api/commands",
            "headers": {
                "Content-Type": "application/json",
            },
            "body": {
                "action": "status",
            },
            "timeout": 10,
        },
    },
]


class AppLogger:
    def __init__(self, callback) -> None:
        self.callback = callback

    def log(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.callback(f"[{timestamp}] {message}\n")


def validate_handshake_payload(payload: Any) -> Tuple[bool, str]:
    if not isinstance(payload, dict):
        return False, "Handshake payload must be a JSON object."

    if payload.get("type") != "handshake":
        return False, "Handshake payload must include \"type\": \"handshake\"."

    required_fields = ["clientId", "token", "capabilities"]
    missing = [
        field
        for field in required_fields
        if field not in payload or payload[field] in (None, "")
    ]
    if missing:
        return False, f"Handshake payload missing required fields: {', '.join(missing)}"

    if not isinstance(payload["capabilities"], (list, dict)):
        return False, "Handshake payload field \"capabilities\" must be a list or object."

    return True, ""
