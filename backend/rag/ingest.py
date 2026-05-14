"""
ingest.py
---------
Loads agriculture knowledge base documents, splits them into chunks,
embeds them using HuggingFace sentence-transformers, and persists
a ChromaDB vector store to disk.

Usage:
    python -m backend.rag.ingest          # from project root
    python rag/ingest.py                  # from backend/
"""

import os
import sys
from pathlib import Path

# Prevent TF/Keras conflicts with sentence-transformers
os.environ.setdefault("TF_USE_LEGACY_KERAS", "1")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

# ---------------------------------------------------------------------------
# Resolve paths
# ---------------------------------------------------------------------------
BACKEND_DIR = Path(__file__).resolve().parent.parent       # backend/
DATA_DIR = os.environ.get("DATA_DIR", str(BACKEND_DIR / "data"))
CHROMA_DB_PATH = os.environ.get("CHROMA_DB_PATH", str(BACKEND_DIR / "chroma_db"))

# ---------------------------------------------------------------------------
# Imports (lazy so --help is fast even without deps)
# ---------------------------------------------------------------------------

def build_vector_store(data_dir: str = DATA_DIR) -> "Chroma":
    """
    Loads all .txt files from data_dir, splits into chunks, embeds with
    HuggingFace MiniLM, and persists a ChromaDB vector store.

    Args:
        data_dir: Path to the knowledge base directory.

    Returns:
        A ChromaDB Chroma vector store instance.
    """
    from langchain_community.document_loaders import DirectoryLoader, TextLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_community.vectorstores import Chroma

    print(f"[Ingest] Loading documents from: {data_dir}")

    # Load all .txt files recursively
    loader = DirectoryLoader(
        data_dir,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        show_progress=True,
    )
    documents = loader.load()
    print(f"[Ingest] Loaded {len(documents)} documents.")

    if not documents:
        print("[Ingest] [!] No documents found. Check the data directory.")
        return None

    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(documents)
    print(f"[Ingest] Split into {len(chunks)} chunks.")

    # Create embeddings
    print("[Ingest] Loading embedding model (sentence-transformers/all-MiniLM-L6-v2)...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
    )

    # Build and persist ChromaDB
    print(f"[Ingest] Building ChromaDB vector store at: {CHROMA_DB_PATH}")
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_PATH,
    )

    print(f"[Ingest] [OK] Vector store created with {len(chunks)} chunks.")
    return vector_store


def load_vector_store() -> "Chroma":
    """
    Loads an existing ChromaDB vector store from disk.

    Returns:
        A ChromaDB Chroma vector store instance, or None if not found.
    """
    from langchain_huggingface import HuggingFaceEmbeddings
    from langchain_community.vectorstores import Chroma

    if not Path(CHROMA_DB_PATH).exists():
        print(f"[Ingest] [!] Vector store not found at {CHROMA_DB_PATH}. Run ingest first.")
        return None

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
    )

    vector_store = Chroma(
        persist_directory=CHROMA_DB_PATH,
        embedding_function=embeddings,
    )

    count = vector_store._collection.count()
    print(f"[Ingest] [OK] Loaded vector store with {count} chunks.")
    return vector_store


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("  AgriAssist — Knowledge Base Ingestion")
    print("=" * 60)
    vs = build_vector_store()
    if vs:
        # Quick sanity check
        results = vs.similarity_search("rice blast treatment", k=2)
        print(f"\n[Test] Query: 'rice blast treatment' → {len(results)} results:")
        for i, doc in enumerate(results):
            preview = doc.page_content[:120].replace("\n", " ")
            print(f"  [{i+1}] {preview}...")
    print("\n[Done] Ingestion complete.")
