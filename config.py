from dotenv import load_dotenv
import os

# Load all variables from .env file
load_dotenv()

# Groq API
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ChromaDB path for RAG
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./rag/chroma_db")

# SQLite memory path
MEMORY_DB_PATH = os.getenv("MEMORY_DB_PATH", "./memory/memory.db")

# API settings
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))

# Groq model names
PRIMARY_MODEL = "llama-3.3-70b-versatile"   # main agent brain
FAST_MODEL    = "llama-3.1-8b-instant"       # fast routing decisions