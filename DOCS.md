# P2P Chat Application — Project Documentation

This document explains how the project is structured, what components are used, how they work together, how to run the project, and troubleshooting tips.

## Overview

This is a simple peer-to-peer (P2P) chat application built with Python (Flask) serving a WebRTC-based client. The server's responsibility is static file serving and (optionally) simple chat-history file access. The actual chat messages flow directly between browsers over a WebRTC data channel — there is no server relay for messages once the P2P connection is established.

Components:
- `simple_app.py` — Flask application that serves the client pages and provides chat-history file access.
- `templates/webrtc.html` — The main client-side single-page application. It creates WebRTC peer connections, generates offers/answers, and manages a DataChannel for chat text messages.
- `templates/index.html` — (may exist) previous template; the active entrypoint is currently `webrtc.html`.
- `templates/*.html`, `static/` — static assets and templates used by Flask.
- `requirements_simple.txt` — minimal Python dependencies for running the Flask server.

## Architecture (high level)

- Client (browser):
  - Creates an RTCPeerConnection and a data channel named `chat`.
  - One peer (initiator) generates an SDP `offer` and copies the session description into a text area.
  - The other peer pastes the offer into their browser, sets it as the remote description, generates an `answer`, and pastes the answer back to the initiator.
  - Once both sides set remote descriptions and finish ICE candidate gathering, the DataChannel opens and messages can be exchanged directly between peers.

- Server (Flask):
  - Serves the `webrtc.html` client page and other static files.
  - Optionally serves chat history files from the `chat_history` directory.

## Key files and responsibilities

- `simple_app.py`:
  - Uses Flask to serve templates and static files.
  - Creates `chat_history` directory if not present.
  - Entry route (`/`) returns `webrtc.html` by default.

- `templates/webrtc.html`:
  - Uses modern WebRTC APIs: `RTCPeerConnection`, `createOffer()`, `createAnswer()`, and `RTCSessionDescription`.
  - Creates a `DataChannel` for sending/receiving plain text messages.
  - Uses a manual copy-paste flow for exchanging SDP offer/answer strings (this avoids the need for a signaling server or WebSocket). The user copy/pastes the JSONified SDP blobs between browser instances.
  - ICE servers: the client includes a STUN server (`stun:stun.l.google.com:19302`) to assist with NAT traversal. No TURN server is provided — if both peers are behind symmetric NATs or restrictive firewalls, direct connection may fail.

## Dependencies

- Python 3.8+ (project has been developed on various Python 3.x versions; 3.10+ recommended)
- Flask (2.x)
- (Optional) Flask-SocketIO and socket libraries were used previously; this simplified version uses no Socket.IO signaling.

Install dependencies with pip (example virtualenv recommended):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements_simple.txt
```

`requirements_simple.txt` should include at least:

- Flask==2.0.3

If you need websocket-based signaling later, add `flask-socketio` and related packages.

## How to run locally

1. Activate your Python virtual environment.
2. Start the Flask server:

```powershell
python simple_app.py
```

3. Open two browser windows and navigate to `http://localhost:5000`.
4. In the first window click `Create Connection`. The local SDP (offer) will appear in the textarea.
5. Copy that SDP JSON text into the other browser instance's textarea and click `Connect` (this sets the remote description and generates an answer).
6. Copy the generated answer back into the first browser's textarea and click `Connect`.
7. When the DataChannel state becomes `open`, you can exchange messages.

Notes:
- If the DataChannel doesn't open, check the browser console in both windows for errors.
- The manual copy/paste flow is intentionally simple for offline testing and avoids requiring a dedicated signaling server. For a better UX, add a signaling server (WebSocket) to exchange offers/answers and ICE candidates automatically.

## Troubleshooting tips

- No offer created / Offer textarea empty:
  - Open the browser DevTools console and check for JavaScript exceptions.
  - Confirm that `createOffer()` completed and that `peerConnection.localDescription` is valid.

- Error parsing SessionDescription (Failed to parse SessionDescription: Expect line: v=):
  - Ensure you JSON.parse() the SDP string into an object before passing to `setRemoteDescription`.
  - Use `new RTCSessionDescription(desc)` when calling `setRemoteDescription()` if necessary.

- Connection fails to establish (ICE candidate / NAT issues):
  - The app uses only a STUN server. If peers sit behind restrictive NATs, use a TURN server so browsers can relay media.
  - Consider using a public TURN service or set up your own coturn server.

- Various 404s for `/socket.io` in the server log:
  - These are leftover requests from a previous Socket.IO-based UI. The simplified WebRTC-only client doesn't use Socket.IO; remove the Socket.IO client script from templates to stop these 404s.

## Possible improvements / next steps

- Add a proper signaling server (WebSocket or HTTP-based) so users don't need to copy/paste SDP blobs.
- Add TURN server support for robust connectivity.
- Implement message persistence in the server with per-room chat-history (JSON files or a small database).
- Add authentication and user management.
- Improve UI and UX: real-time connection progress, automatic ICE candidate exchange, friend lists, and avatars.

## How the main WebRTC flow works (detailed)

1. Peer A (initiator):
   - Create RTCPeerConnection with an ICE server configuration.
   - Create a DataChannel using `createDataChannel('chat')`.
   - Create an offer via `createOffer()` and `setLocalDescription(offer)`.
   - The browser begins ICE candidate gathering in the background.
   - The code serializes `peerConnection.localDescription` to JSON and shares it with Peer B.

2. Peer B (responder):
   - Create RTCPeerConnection with same ICE config.
   - When Peer B receives the offer JSON, parse it and call `setRemoteDescription(new RTCSessionDescription(offer))`.
   - Create an answer via `createAnswer()` and `setLocalDescription(answer)`.
   - Serialize `peerConnection.localDescription` (the answer) and send it back to Peer A.

3. Peer A finalizes:
   - Peer A receives Peer B's answer JSON, parses it, and calls `setRemoteDescription(new RTCSessionDescription(answer))`.
   - Once the remote description is set on both sides and ICE has discovered connectivity, the DataChannel `onopen` event fires and the peers can exchange messages.

## Where to look for logs and errors

- Server logs: terminal where you ran `python simple_app.py` (Flask)
- Client logs: open browser DevTools console (F12) in each browser window

## Contact / contribution notes

If you'd like, I can:
- Convert the manual copy/paste signaling into a small WebSocket-based signaling endpoint in `simple_app.py`.
- Add a small `README.md` (or update the existing one) with these instructions.
- Add tests or minimal E2E verification steps.

---

Generated by the project maintainers to help developers and testers understand and run the simplified P2P chat.
