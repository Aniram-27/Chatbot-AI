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

def retrieve_top_k(collection,question: str, top_k: int = 4) -> list[dict]:
 total_docs = collection.count()
 if total_docs == 0:
    return[]
 n_results = min(top_k, total_docs)

#Chroma transforma 'question' en un vector y calcula la distancia contra
# todos los chunks guardados
 results=collection.query(query_texts=[question],n_results=n_results)

#extrae listas devueltas por chromadb
 documents= results.get("documents", [[]])[0]
 metadates= results.get("metadates",[[]])[0]
 distances = results.get("distances",[[]])[0]

#empaqueta cada fragmento recuperado en un formato limpio
 retrieved_chunks = []
 for doc_text,meta,dist in zip(documents,metadates,distances):
    retrieved_chunks.append({
        "source": meta.get("source", "desconocido"), #etiqueta
        "file" : meta.get("file", "desconocido"), #nombre archivo
        "page" : meta.get("page", 1), #numero pagina
        "distance" : round(float(dist), 4), #distancia vectorial
        "text" : doc_text, #texto del fragmento encontrado
    })
    print(f"\n================ RETRIEVAL (Milestone 3) ================")
    print(f"Pregunta: '{question}' | Top-{n_results} chunks recuperados:")
    for idx, chunk in enumerate(retrieved_chunks, start=1):
        print(f"\n[{idx}] Fuente: {chunk['source']} | Distancia: {chunk['distance']}")
        print(f"    Texto: {chunk['text'][:200]}...")
    print("=========================================================\n")

    return retrieved_chunks

class Ask(BaseModel):
    question: str
    top_k: int = 4

@app.post("/ask")
def ask(body: Ask):
    # TODO milestone 2: embed chunks into a vector store
    collection = get_or_create_vector_store()
    total_vectors = collection.count()
    # TODO milestone 3: retrieve top-k chunks for body.question
    chunks = retrieve_top_k(collection, body.question, top_k=body.top_k)
    # TODO milestone 4: prompt an LLM to answer ONLY from those chunks
    return {"answer": "TODO: wire up retrieval + LLM", "sources": []}
