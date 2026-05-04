# ?? Tkinter WebSocket + HTTP Client

A lightweight Python 3 desktop client built with `tkinter` for testing
and interacting with servers via **WebSocket** and **HTTP**.

This tool is designed for developers who need a simple UI to send
JSON-based commands, debug APIs, and monitor responses in real time.

------------------------------------------------------------------------

## ? Features

-   ?? **User-friendly GUI (Tkinter)**
-   ? **WebSocket support**
    -   Connect / Disconnect
    -   Send JSON messages
    -   Real-time response logging
    -   Automatic handshake support when a handshake payload is selected
-   ?? **HTTP support**
    -   Send request objects with method, path, headers, body
-   ?? **Default commands** for faster testing

## ?? Requirements

-   Python **3.10+**
-   tkinter (included with Python, Linux may need python3-tk)

------------------------------------------------------------------------

## ?? Installation

```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

------------------------------------------------------------------------

## ? Run

```bash
python main.py
```

------------------------------------------------------------------------

## ?? Usage

### WebSocket

-   Enter URL: ws://localhost:8765/ws
-   Click Connect ? Send ? Disconnect
-   When a handshake payload is selected in the command box, the client will automatically send it after connecting.
-   You can also use the `Handshake` button to resend a handshake after the connection is established.

Example handshake JSON:

```json
{
  "type": "handshake",
  "clientId": "demo-client",
  "token": "replace-with-token",
  "capabilities": ["ws", "http"],
  "sessionMetadata": {
    "app": "iot-gateway-client",
    "version": "1.0"
  }
}
```

### HTTP

```json
{
  "method": "POST",
  "path": "/api/commands",
  "headers": {"Content-Type": "application/json"},
  "body": {"action": "status"},
  "timeout": 10
}
```

------------------------------------------------------------------------

## ?? Tech Stack

-   Python
-   Tkinter
-   requests
-   websocket-client

------------------------------------------------------------------------

## ?? License

Free to use and modify.
