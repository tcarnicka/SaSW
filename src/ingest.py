# -*- coding: utf-8 -*-
"""Vytvorenie vektorového indexu pre RAG.

Načíta PDF dokumenty z data/pdfs a ontologické fakty z data/ontology_facts.txt,
rozseká ich na kúsky (chunky), každý kúsok premení na embedding cez Ollama
(model bge-m3) a výsledok uloží:
  - data/chunks.json  – texty kúskov + zdroj + strana
  - data/index.npz    – matica embeddingov (normalizovaná)
"""
import json
from pathlib import Path

import numpy as np
import requests
from pypdf import PdfReader

BASE = Path(__file__).resolve().parent.parent
PDF_DIR = BASE / "data" / "pdfs"
FACTS_FILE = BASE / "data" / "ontology_facts.txt"
CHUNKS_FILE = BASE / "data" / "chunks.json"
INDEX_FILE = BASE / "data" / "index.npz"

OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "bge-m3"
CHUNK_SIZE = 800      # cieľová dĺžka kúska v znakoch
OVERLAP = 150         # prekryv medzi kúskami
BATCH = 16            # koľko textov embedujeme naraz


def split_text(text: str) -> list[str]:
    """Rozseká text na kúsky dlhé ~CHUNK_SIZE znakov s prekryvom."""
    text = " ".join(text.split())
    if len(text) <= CHUNK_SIZE:
        return [text] if text else []
    chunks = []
    start = 0
    while start < len(text):
        end = start + CHUNK_SIZE
        if end < len(text):
            space = text.rfind(" ", start, end)
            if space > start:
                end = space
        chunks.append(text[start:end].strip())
        start = end - OVERLAP
    return [c for c in chunks if len(c) > 50]


def collect_chunks() -> list[dict]:
    chunks = []
    for pdf_path in sorted(PDF_DIR.glob("*.pdf")):
        reader = PdfReader(pdf_path)
        for page_no, page in enumerate(reader.pages, start=1):
            for piece in split_text(page.extract_text() or ""):
                chunks.append({"text": piece, "source": pdf_path.name, "page": page_no})
        print(f"{pdf_path.name}: {len(reader.pages)} strán")

    # ontologické fakty – jeden blok = jeden chunk
    for block in FACTS_FILE.read_text(encoding="utf-8").split("\n\n"):
        if block.strip():
            chunks.append({"text": block.strip(), "source": "ontológia (zadanie 1)", "page": None})
    return chunks


def embed(texts: list[str]) -> list[list[float]]:
    r = requests.post(f"{OLLAMA_URL}/api/embed",
                      json={"model": EMBED_MODEL, "input": texts}, timeout=300)
    r.raise_for_status()
    return r.json()["embeddings"]


def main():
    chunks = collect_chunks()
    print(f"Spolu {len(chunks)} kúskov, počítam embeddingy...")

    vectors = []
    for i in range(0, len(chunks), BATCH):
        vectors.extend(embed([c["text"] for c in chunks[i:i + BATCH]]))
        print(f"  {min(i + BATCH, len(chunks))}/{len(chunks)}")

    matrix = np.array(vectors, dtype=np.float32)
    matrix /= np.linalg.norm(matrix, axis=1, keepdims=True)   # normalizácia pre kosínusovú podobnosť

    CHUNKS_FILE.write_text(json.dumps(chunks, ensure_ascii=False, indent=1), encoding="utf-8")
    np.savez_compressed(INDEX_FILE, embeddings=matrix)
    print(f"Hotovo: {CHUNKS_FILE.name}, {INDEX_FILE.name} (matica {matrix.shape})")


if __name__ == "__main__":
    main()
