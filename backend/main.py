"""
Vivu AI Assistant – FastAPI Backend
Serves a WebSocket endpoint at ws://localhost:8000/ws
and a REST POST endpoint at http://localhost:8000/command
"""

import asyncio
import json
import threading
from contextlib import asynccontextmanager
from typing import Set

import uvicorn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from core.brain import get_response, clear_memory
from core.controller import execute_command
from core.listener import VoiceListener, WAKE_WORD
from core.speaker import speak_async

# ---------------------------------------------------------------------------
# WebSocket connection manager
# ---------------------------------------------------------------------------

class ConnectionManager:
    def __init__(self):
        self.active: Set[WebSocket] = set()

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.active.add(ws)

    def disconnect(self, ws: WebSocket):
        self.active.discard(ws)

    async def broadcast(self, data: dict):
        dead = set()
        for ws in self.active:
            try:
                await ws.send_json(data)
            except Exception:
                dead.add(ws)
        self.active -= dead


manager = ConnectionManager()

# ---------------------------------------------------------------------------
# Global event loop reference (set on startup)
# ---------------------------------------------------------------------------
_loop: asyncio.AbstractEventLoop | None = None


def _fire(data: dict):
    """Thread-safe: schedule a broadcast on the event loop."""
    if _loop and not _loop.is_closed():
        asyncio.run_coroutine_threadsafe(manager.broadcast(data), _loop)


# ---------------------------------------------------------------------------
# Core pipeline: text → controller → brain → speaker → UI
# ---------------------------------------------------------------------------

def process_text(text: str):
    """Run in a background thread. Returns after speaking."""

    # Check wake word first
    if WAKE_WORD in text.lower():
        reply = "Hello, how can I assist you?"
        _fire({"type": "transcript", "role": "user", "text": text})
        _fire({"type": "status", "value": "speaking"})
        _fire({"type": "transcript", "role": "vivu", "text": reply})
        speak_async(reply)
        _fire({"type": "status", "value": "listening"})
        return

    _fire({"type": "transcript", "role": "user", "text": text})
    _fire({"type": "status", "value": "thinking"})

    # Try system command first
    system_reply = execute_command(text)

    if system_reply:
        reply = system_reply
    else:
        reply = get_response(text)

    _fire({"type": "status", "value": "speaking"})
    _fire({"type": "transcript", "role": "vivu", "text": reply})
    speak_async(reply)
    _fire({"type": "status", "value": "listening"})


# ---------------------------------------------------------------------------
# Voice listener callbacks
# ---------------------------------------------------------------------------

def on_transcript(role: str, text: str):
    if role == "user":
        threading.Thread(target=process_text, args=(text,), daemon=True).start()


def on_status(status: str):
    _fire({"type": "status", "value": status})


listener = VoiceListener(on_transcript=on_transcript, on_status=on_status)

# ---------------------------------------------------------------------------
# App lifespan
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    global _loop
    _loop = asyncio.get_running_loop()

    # Start listening
    listener.start()

    # Startup announcement
    startup_msg = "Vivu online. All systems operational."
    _fire({"type": "transcript", "role": "vivu", "text": startup_msg})
    _fire({"type": "status", "value": "speaking"})
    speak_async(startup_msg)
    await asyncio.sleep(2)
    _fire({"type": "status", "value": "listening"})

    yield

    listener.stop()


app = FastAPI(title="Vivu AI Assistant", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive; client can also send text commands via WS
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                if msg.get("type") == "text_command":
                    threading.Thread(
                        target=process_text,
                        args=(msg.get("text", ""),),
                        daemon=True,
                    ).start()
                elif msg.get("type") == "clear_memory":
                    clear_memory()
                    await websocket.send_json({"type": "status", "value": "memory_cleared"})
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@app.post("/command")
async def text_command(payload: dict):
    """REST fallback for sending a text command."""
    text = payload.get("text", "").strip()
    if not text:
        return {"error": "No text provided"}
    threading.Thread(target=process_text, args=(text,), daemon=True).start()
    return {"status": "processing"}


@app.get("/health")
async def health():
    return {"status": "ok", "assistant": "Vivu"}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
