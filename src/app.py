# -*- coding: utf-8 -*-
"""Webová RAG aplikácia (FastAPI + Ollama).

Postup pri otázke:
  1. otázku premeníme na embedding (bge-m3)
  2. kosínusovou podobnosťou nájdeme TOP_K najpodobnejších kúskov textu
  3. kúsky vložíme ako kontext do promptu a lokálny model vygeneruje odpoveď

Spustenie:  uvicorn app:app --app-dir src --port 8000
"""
import json
from pathlib import Path

import numpy as np
import requests
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent.parent
OLLAMA_URL = "http://localhost:11434"
EMBED_MODEL = "bge-m3"
CHAT_MODEL = "gemma3:4b"
TEMPERATURE = 0.2
TOP_K = 6
MIN_ONTO = 2   # v kontexte vždy aspoň 2 kúsky z ontológie
MIN_PDF = 2    # a aspoň 2 kúsky z PDF

SYSTEM_PROMPT = (
    "Si asistent pre starostlivosť o izbové rastliny. Odpovedaj po slovensky, "
    "stručne a vecne, v krátkych jednoduchých vetách. "
    "Odpovedaj VÝLUČNE na základe poskytnutého kontextu. "
    "Ak odpoveď v kontexte nie je, povedz, že túto informáciu v dokumentoch nemáš. "
    "Kontext môže byť aj v angličtine, odpovedaj vždy po slovensky. "
    "Identifikátory s číslom na konci (napr. polotien1, araceae1) sú interné názvy, "
    "v odpovedi ich píš prirodzene bez čísla (polotieň, Araceae)."
)

app = FastAPI(title="RAG – izbové rastliny")

chunks = json.loads((BASE / "data" / "chunks.json").read_text(encoding="utf-8"))
embeddings = np.load(BASE / "data" / "index.npz")["embeddings"]
catalog = json.loads((BASE / "data" / "plants.json").read_text(encoding="utf-8"))
is_onto = np.array([c["source"].startswith("ontológia") for c in chunks])


class Question(BaseModel):
    question: str


def embed_query(text: str) -> np.ndarray:
    r = requests.post(f"{OLLAMA_URL}/api/embed",
                      json={"model": EMBED_MODEL, "input": [text]}, timeout=120)
    r.raise_for_status()
    v = np.array(r.json()["embeddings"][0], dtype=np.float32)
    return v / np.linalg.norm(v)


def retrieve(question: str) -> list[dict]:
    """Vráti TOP_K najpodobnejších kúskov (kosínusová podobnosť).

    Kontext vždy obsahuje aspoň MIN_ONTO kúskov z ontológie a MIN_PDF z PDF,
    aby jeden druh zdroja nevytlačil druhý.
    """
    scores = embeddings @ embed_query(question)
    order = np.argsort(scores)[::-1]
    best = list(order[:TOP_K])
    for onto, minimum in ((True, MIN_ONTO), (False, MIN_PDF)):
        have = [i for i in best if is_onto[i] == onto]
        missing = minimum - len(have)
        if missing > 0:
            extra = [i for i in order if is_onto[i] == onto and i not in best][:missing]
            removable = [i for i in reversed(best) if is_onto[i] != onto]
            for e, r in zip(extra, removable):
                best.remove(r)
                best.append(e)
    best.sort(key=lambda i: -scores[i])
    return [{**chunks[i], "score": float(scores[i])} for i in best]


def generate_answer(question: str, context: list[dict]) -> str:
    context_text = "\n\n".join(
        f"[{c['source']}" + (f", str. {c['page']}" if c["page"] else "") + f"]\n{c['text']}"
        for c in context
    )
    r = requests.post(f"{OLLAMA_URL}/api/chat", json={
        "model": CHAT_MODEL,
        "stream": False,
        "options": {"temperature": TEMPERATURE},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"KONTEXT:\n{context_text}\n\nOTÁZKA: {question}"},
        ],
    }, timeout=600)
    r.raise_for_status()
    return r.json()["message"]["content"].strip()


@app.get("/api/plants")
def get_plants():
    return catalog


@app.get("/api/stav")
def get_stav():
    return {
        "chat_model": CHAT_MODEL,
        "embed_model": EMBED_MODEL,
        "kusky_spolu": len(chunks),
        "kusky_pdf": int((~is_onto).sum()),
        "kusky_ontologia": int(is_onto.sum()),
        "pocet_pdf": len({c["source"] for c in chunks if not c["source"].startswith("ontológia")}),
        "pocet_rastlin": len(catalog["rastliny"]),
    }


@app.post("/api/ask")
def ask(q: Question):
    context = retrieve(q.question)
    answer = generate_answer(q.question, context)
    return {"answer": answer, "sources": context}


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
