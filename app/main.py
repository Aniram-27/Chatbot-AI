"""Milestone 5: serve the RAG pipeline behind a FastAPI endpoint."""
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="RAG Q&A", version="0.1.0")


class Ask(BaseModel):
    question: str


@app.post("/ask")
def ask(body: Ask):
    # TODO milestone 2: embed chunks into a vector store
    # TODO milestone 3: retrieve top-k chunks for body.question
    # TODO milestone 4: prompt an LLM to answer ONLY from those chunks
    return {"answer": "TODO: wire up retrieval + LLM", "sources": []}
