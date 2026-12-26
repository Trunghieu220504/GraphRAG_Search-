import json
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .common import ROOT, RESULTS, rows
from .graph import Graph
from .qa import ask
from .store import load

app = FastAPI()
demo = os.getenv("QA_DEMO") == "1"
graph = Graph(rows(ROOT/"examples/demo.jsonl"), {"tthcm":"Tư tưởng Hồ Chí Minh"}) if demo else load()


class Query(BaseModel):
    question: str
    seeds: list[str] | None = None
    relations: list[str] | None = None
    filtered: bool = False
    depth: int = Field(default=2, ge=1, le=4)
    generate: bool = False


@app.get("/overview")
def overview():
    path = RESULTS/"metrics.json"
    return dict(demo=demo, stats=graph.stats(), edges=graph.facts[:50],
                metrics=json.loads(path.read_text(encoding="utf8")) if path.exists() and not demo else {})


@app.post("/ask")
def query(q: Query):
    if demo and (q.seeds is None or q.generate):
        raise HTTPException(400,"Demo cần seeds và generate=false")
    return ask(graph, **q.model_dump())
