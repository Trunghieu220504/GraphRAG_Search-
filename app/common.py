import json
import os
import unicodedata
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
NAME = os.getenv("GRAPH_NAME", "tthcm_pilot_v1")
if not NAME or not NAME.replace("_", "").isalnum():
    raise ValueError("GRAPH_NAME chỉ gồm chữ, số và dấu gạch dưới")
DATA = ROOT / "data" / NAME
RESULTS = ROOT / "results" / NAME
RELATIONS = "HAS_BASIS CONSISTS_OF HAS_ROLE HAS_CONTENT REQUIRES INHERITS_FROM INFLUENCED_BY AUTHORED_BY OCCURRED_IN HAS_GOAL EXPRESSES".split()


def norm(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()
            if line.strip()]


def save(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf8") as out:
        for item in records:
            print(json.dumps(item, ensure_ascii=False), file=out)


def lookup():
    return {norm(k): v for k, v in json.loads((DATA / "aliases.json").read_text(encoding="utf-8-sig")).items()}
