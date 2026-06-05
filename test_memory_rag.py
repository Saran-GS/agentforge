import uuid
from memory.memory_store import (
    init_db, save_session, 
    load_session, list_sessions
)
from rag.embedder import embed_text, embed_codebase
from rag.retriever import retrieve

print("\n" + "="*60)
print("TESTING MEMORY + RAG")
print("="*60)

# ── MEMORY TEST ──
print("\n📦 MEMORY TESTS")
print("-"*40)

# Initialize database
init_db()

# Save a test session
session_id = str(uuid.uuid4())
save_session(session_id, {
    "task": "Build a todo app",
    "pm_output": "Task breakdown: 1. Setup, 2. Auth, 3. CRUD",
    "arch_output": "Use FastAPI + SQLite",
    "dev_output": "def create_todo(): pass",
    "review_output": "PASS - Code looks good",
    "test_output": "All 5 tests passed",
    "status": "completed"
})

# Load it back
loaded = load_session(session_id)
print(f"\n✅ Loaded session task: {loaded['task']}")
print(f"✅ Status: {loaded['status']}")

# List all sessions
sessions = list_sessions()
print(f"✅ Total sessions in DB: {len(sessions)}")

# ── RAG TEST ──
print("\n🔍 RAG TESTS")
print("-"*40)

# Embed some test code
embed_text(
    "def create_todo(title: str, user_id: int): pass",
    doc_id="test_todo_1"
)
embed_text(
    "def authenticate_user(username: str, password: str): pass",
    doc_id="test_auth_1"
)

# Embed your actual codebase
embed_codebase("./agents")

# Retrieve relevant chunks
results = retrieve("user authentication function", k=3)
print(f"\n✅ Retrieved {len(results)} chunks")
for i, chunk in enumerate(results):
    print(f"\nChunk {i+1}:\n{chunk[:150]}...")

print("\n" + "="*60)
print("✅ MEMORY + RAG WORKING!")
print("="*60)