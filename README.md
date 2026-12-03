# Resume Project — RAG Q&A App (Python)

Build a retrieval-augmented-generation (RAG) Q&A app that answers questions about **your own documents**: chunk → embed → store in a vector DB → retrieve → answer with an LLM, with source citations.

**📘 Full step-by-step guide:** https://alignresume.com/projects/ai-rag-qa-app/

> Fork or clone this, then build it under **your own GitHub account**, committing at each milestone so your history shows real progress.

## Stack
Python · FastAPI · embeddings · a vector store (pgvector / Chroma / FAISS) · an LLM

## Suggested structure
```
ingest.py        # load + chunk documents
embed.py         # embed chunks, store vectors
retrieve.py      # top-k semantic search
app/main.py      # FastAPI endpoint: question -> grounded answer + sources
requirements.txt
```

## Build it (milestones — commit each)
- [ ] Ingest documents and split into ~500-token overlapping chunks
- [ ] Embed chunks and store them in a vector store with their source text
- [ ] Retrieve the top-k chunks for a question (print them to verify)
- [ ] Answer using only the retrieved chunks (say "I don't know" otherwise)
- [ ] Wrap it in a FastAPI endpoint + a minimal UI
- [ ] Return source citations and deploy to a free host

## Stretch goals
- [ ] Hybrid (keyword + vector) retrieval and re-ranking
- [ ] An evaluation script scoring answer accuracy on test questions

## Put it on your resume
- Built and deployed a retrieval-augmented-generation (RAG) Q&A app in Python/FastAPI — chunking, embeddings, a pgvector store, and grounded LLM answers with citations.
- Implemented top-k semantic retrieval and an evaluation harness measuring answer accuracy.

Then score your updated resume free: https://alignresume.com/ats-score
