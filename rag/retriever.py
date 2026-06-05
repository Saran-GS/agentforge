from sentence_transformers import SentenceTransformer
from rag.embedder import init_chroma

# Same model used for embedding
EMBED_MODEL = SentenceTransformer("all-MiniLM-L6-v2")


# ─────────────────────────────────────────
# 1. RETRIEVE top-k relevant chunks
# ─────────────────────────────────────────
def retrieve(query: str, k: int = 5) -> list:
    """
    Searches ChromaDB for the most relevant
    code chunks matching the query.
    query: what you're looking for
    k: number of results to return
    Returns: list of matching text chunks
    """
    try:
        collection = init_chroma()
        # Check if collection has any documents
        if collection.count() == 0:
            print("⚠️  ChromaDB is empty — no context available.")
            return []
        embedding = EMBED_MODEL.encode(query).tolist()
        results = collection.query(
            query_embeddings=[embedding],
            n_results=min(k, collection.count())
        )
        documents = results.get("documents", [[]])[0]
        print(f"✅ Retrieved {len(documents)} chunks for query.")
        return documents
    except Exception as e:
        print(f"❌ Error retrieving: {e}")
        return []


# ─────────────────────────────────────────
# 2. RETRIEVE with similarity scores
# ─────────────────────────────────────────
def retrieve_with_scores(query: str, k: int = 5) -> list:
    """
    Same as retrieve() but also returns
    similarity scores for each result.
    Returns: list of (text, score) tuples
    """
    try:
        collection = init_chroma()
        if collection.count() == 0:
            print("⚠️  ChromaDB is empty.")
            return []
        embedding = EMBED_MODEL.encode(query).tolist()
        results = collection.query(
            query_embeddings=[embedding],
            n_results=min(k, collection.count()),
            include=["documents", "distances"]
        )
        documents = results.get("documents", [[]])[0]
        distances = results.get("distances", [[]])[0]
        return list(zip(documents, distances))
    except Exception as e:
        print(f"❌ Error retrieving with scores: {e}")
        return []