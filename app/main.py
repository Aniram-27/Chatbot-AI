"""Milestone 5: serve the RAG pipeline behind a FastAPI endpoint."""
import sys 
from pathlib import Path
import chromadb
from fastapi import FastAPI
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from ingest import CHROMA_PATH, COLLECTION_NAME, load_docs, store_in_vector_db

app = FastAPI(title="RAG Q&A", version="0.1.0")

chroma_client = chromadb.PersistentClient(path=CHROMA_PATH)

def get_or_create_vector_store():
    
    try:
        # Intenta recuperar la colección creada previamente por ingest.py
        collection = chroma_client.get_collection(name=COLLECTION_NAME)
    except Exception:
        chunks = load_docs()
        store_in_vector_db(chunks)
        collection = chroma_client.get_collection(name=COLLECTION_NAME)

    return collection


class Ask(BaseModel):
    question: str


@app.post("/ask")
def ask(body: Ask):
    # TODO milestone 2: embed chunks into a vector store
    collection = get_or_create_vector_store()
    total_vectors = collection.count()
    # TODO milestone 3: retrieve top-k chunks for body.question
    # TODO milestone 4: prompt an LLM to answer ONLY from those chunks
    return {"answer": "TODO: wire up retrieval + LLM", "sources": []}
