import uuid
import json
from datetime import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List

from agents.orchestrator import run_pipeline
from memory.memory_store import (
    init_db, save_session,
    load_session, list_sessions, delete_session
)

# ─────────────────────────────────────────
# 1. APP SETUP
# ─────────────────────────────────────────
app = FastAPI(
    title="AgentForge API",
    description="Multi-Agent Software Development Team",
    version="1.0.0"
)

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
async def startup():
    init_db()
    print("🚀 AgentForge API started!")


# ─────────────────────────────────────────
# 2. WEBSOCKET MANAGER
# Handles real-time streaming to frontend
# ─────────────────────────────────────────
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ WebSocket connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"🔌 WebSocket disconnected.")

    async def broadcast(self, message: dict):
        """Send message to all connected clients."""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass


manager = ConnectionManager()


# ─────────────────────────────────────────
# 3. HELPER — send agent update to frontend
# ─────────────────────────────────────────
async def stream_update(agent: str, status: str, output: str = ""):
    """Broadcasts an agent status update to all WebSocket clients."""
    await manager.broadcast({
        "agent": agent,
        "status": status,
        "output": output,
        "timestamp": datetime.utcnow().isoformat()
    })


# ─────────────────────────────────────────
# 4. REQUEST MODELS
# ─────────────────────────────────────────
class RunRequest(BaseModel):
    task: str


# ─────────────────────────────────────────
# 5. ROUTES
# ─────────────────────────────────────────

@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "message": "AgentForge API is running!",
        "status": "healthy",
        "version": "1.0.0"
    }


@app.post("/run")
async def run_agent_pipeline(request: RunRequest):
    """
    Triggers the full multi-agent pipeline.
    Streams updates via WebSocket as agents complete.
    Returns final state when done.
    """
    session_id = str(uuid.uuid4())
    task = request.task

    print(f"\n🚀 New pipeline run: {session_id[:8]}...")
    print(f"📋 Task: {task}")

    # Notify frontend pipeline is starting
    await stream_update("orchestrator", "thinking",
                        f"Starting pipeline for: {task}")

    try:
        # Stream each agent status as pipeline runs
        await stream_update("pm", "thinking", "Breaking down requirements...")
        
        # Run the full pipeline
        result = run_pipeline(task)

        # Stream completion updates for each agent
        await stream_update("pm", "done", result.get("pm_output", ""))
        await stream_update("architect", "done", result.get("arch_output", ""))
        await stream_update("developer", "done", result.get("dev_output", ""))
        await stream_update("reviewer", "done", result.get("review_output", ""))
        await stream_update("tester", "done", result.get("test_output", ""))
        await stream_update("orchestrator", "done", "Pipeline completed!")

        # Save to memory
        save_session(session_id, {
            "task": task,
            "pm_output": result.get("pm_output", ""),
            "arch_output": result.get("arch_output", ""),
            "dev_output": result.get("dev_output", ""),
            "review_output": result.get("review_output", ""),
            "test_output": result.get("test_output", ""),
            "status": "completed"
        })

        return {
            "session_id": session_id,
            "status": "completed",
            "task": task,
            "result": result
        }

    except Exception as e:
        await stream_update("orchestrator", "error", str(e))
        save_session(session_id, {
            "task": task,
            "status": "error"
        })
        return {
            "session_id": session_id,
            "status": "error",
            "error": str(e)
        }


@app.get("/sessions")
async def get_sessions():
    """Returns list of all past pipeline sessions."""
    sessions = list_sessions()
    return {
        "total": len(sessions),
        "sessions": sessions
    }


@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Returns full data for a single session."""
    session = load_session(session_id)
    if not session:
        return {"error": "Session not found"}
    return session


@app.delete("/sessions/{session_id}")
async def remove_session(session_id: str):
    """Deletes a session from memory."""
    delete_session(session_id)
    return {"message": f"Session {session_id} deleted"}


# ─────────────────────────────────────────
# 6. WEBSOCKET ENDPOINT
# Frontend connects here for live updates
# ─────────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket connection for real-time
    agent output streaming to frontend.
    """
    await manager.connect(websocket)
    try:
        # Send welcome message
        await websocket.send_json({
            "agent": "system",
            "status": "connected",
            "output": "Connected to AgentForge!",
            "timestamp": datetime.utcnow().isoformat()
        })
        # Keep connection alive
        while True:
            data = await websocket.receive_text()
            # Echo back any messages from client
            await websocket.send_json({
                "agent": "system",
                "status": "received",
                "output": data,
                "timestamp": datetime.utcnow().isoformat()
            })
    except WebSocketDisconnect:
        manager.disconnect(websocket)