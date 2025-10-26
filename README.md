# P2P Web Chat — Quick Start

This repository contains a simplified peer-to-peer (P2P) chat demo. The server is a small Flask app that serves a WebRTC-based client (`templates/webrtc.html`). Peers exchange SDP offers/answers via copy/paste (manual signaling) and then communicate directly over a WebRTC DataChannel.

For full project documentation (architecture, troubleshooting, and improvement ideas), see `DOCS.md` in the repository root.

## Quick features

- WebRTC data-channel based P2P chat (no server relay for messages)
- Simple manual signaling flow (copy/paste offer & answer)
- Flask serves the client and optionally chat-history files

## Requirements

- Python 3.8+ (3.10+ recommended)
- Modern web browser with WebRTC support (Chrome, Edge, Firefox)

## Setup (Windows / PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements_simple.txt
```

## Run the server

```powershell
python simple_app.py
```

Open two browser windows and go to `http://localhost:5000`.

## Manual signaling flow (for testing locally)

1. In Window A click "Create Connection"; an SDP offer JSON will appear in the textarea.
2. Copy that offer into Window B's textarea and click "Connect" — Window B will generate an SDP answer.
3. Copy the answer from Window B back into Window A's textarea and click "Connect" on Window A.
4. When the DataChannel opens both windows will show the chat UI and you can exchange messages.

Notes:
- If you see parsing errors like "Failed to parse SessionDescription", make sure the textarea contains valid JSON (no extra characters). Use the browser console to inspect any errors.
- If peers can't connect, NAT/firewall traversal may be an issue; a TURN server is required in restrictive networks.

## Where to look for help

- Server logs: terminal running `simple_app.py`
- Client logs: browser DevTools console (F12)
- Full documentation: `DOCS.md`

## Next steps (suggestions)

- Add a small WebSocket-based signaling endpoint so users don't need to copy/paste SDP blobs.
- Add TURN server support for better NAT traversal.
- Implement message persistence and per-user chat windows.

---

If you'd like, I can add a simple signaling endpoint next so the app becomes copy/paste-free—tell me and I'll implement it.
# P2P Web Chat Application

A modern peer-to-peer web chat application built with Python Flask and WebSocket technology.

## Features

- Modern web-based user interface
- Real-time messaging using WebSocket
- Multiple chat sessions support
- Message persistence
- Typing indicators
- Emoji support
- Desktop notifications
- Responsive design

## Requirements

- Python 3.x
- Flask
- Flask-SocketIO
- Modern web browser

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://localhost:5000
```

## Usage

1. Enter your display name, IP address and port
2. Click "Connect" to join the chat
3. Click on other users to start chatting
4. Enjoy real-time messaging with a modern interface!

