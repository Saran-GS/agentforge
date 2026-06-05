import os
import chromadb
from sentence_transformers import SentenceTransformer
from config import CHROMA_DB_PATH

# ─────────────────────────────────────────
# 1. SETUP — load model and ChromaDB
# ─────────────────────────────────────────

# Free local embedding model — runs on CPU
EMBED_MODEL = SentenceTransformer("all-MiniLM-L6-v2")

def init_chroma():
    """
    Initializes ChromaDB client and returns
    the main collection for code embeddings.
    """
    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    collection = client.get_or_create_collection(
        name="codebase",
        metadata={"hnsw:space": "cosine"}
    )
    return collection


# ─────────────────────────────────────────
# 2. EMBED a single text chunk
# ─────────────────────────────────────────
def embed_text(text: str, doc_id: str) -> None:
    """
    Embeds a single piece of text and stores
    it in ChromaDB with the given doc_id.
    text: the text to embed
    doc_id: unique identifier for this chunk
    """
    try:
        collection = init_chroma()
        embedding = EMBED_MODEL.encode(text).tolist()
        collection.upsert(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[text]
        )
        print(f"✅ Embedded doc: {doc_id}")
    except Exception as e:
        print(f"❌ Error embedding text: {e}")


# ─────────────────────────────────────────
# 3. EMBED a single file
# ─────────────────────────────────────────
def embed_file(filepath: str) -> None:
    """
    Reads a file and embeds its content.
    Uses the filepath as the doc_id.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        if content.strip():
            embed_text(content, doc_id=filepath)
            print(f"✅ Embedded file: {filepath}")
        else:
            print(f"⚠️  Skipping empty file: {filepath}")
    except Exception as e:
        print(f"❌ Error embedding file {filepath}: {e}")


# ─────────────────────────────────────────
# 4. EMBED entire codebase folder
# ─────────────────────────────────────────
def embed_codebase(folder_path: str) -> None:
    """
    Walks through a folder and embeds all
    Python files it finds into ChromaDB.
    folder_path: root folder to scan
    """
    print(f"\n📂 Scanning codebase: {folder_path}")
    embedded = 0
    for root, dirs, files in os.walk(folder_path):
        # Skip hidden folders and pycache
        dirs[:] = [d for d in dirs if not d.startswith(".") 
                   and d != "__pycache__"]
        for file in files:
            if file.endswith(".py"):
                filepath = os.path.join(root, file)
                embed_file(filepath)
                embedded += 1
    print(f"\n✅ Embedded {embedded} files from {folder_path}")