"""Milestone 1: load documents and split them into overlapping chunks."""
from pathlib import Path


def chunk_text(text: str, size: int = 500, overlap: int = 50) -> list[str]:
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunks.append(" ".join(words[i:i + size]))
        i += size - overlap
    return chunks


def load_docs(folder: str = "docs") -> list[dict]:
    out = []
    for p in Path(folder).glob("**/*.txt"):   # TODO: also handle .pdf, .md
        for j, c in enumerate(chunk_text(p.read_text(encoding="utf-8", errors="ignore"))):
            out.append({"source": f"{p.name}#{j}", "text": c})
    return out


if __name__ == "__main__":
    print(f"{len(load_docs())} chunks")
