"""Chuẩn bị phiên bản mới từ gói dữ liệu sạch đã tải về."""
import argparse
import json
from zipfile import ZipFile

from .common import DATA, ROOT

cli=argparse.ArgumentParser()
cli.add_argument("archive")
cli.add_argument("--full",action="store_true")
args=cli.parse_args()
with ZipFile(args.archive) as z:
    content=z.read("chunks.jsonl" if args.full else "pilot_chunks.jsonl")
records=[json.loads(line) for line in content.splitlines() if line.strip()]
if not records or len({c["id"] for c in records})!=len(records):
    raise ValueError("Dữ liệu trống hoặc trùng mã")
DATA.mkdir(exist_ok=False,parents=True)
(DATA/"source.jsonl").write_bytes(content)
(DATA/"aliases.json").write_text(json.dumps({"tthcm":"Tư tưởng Hồ Chí Minh",
    "chủ tịch hồ chí minh":"Hồ Chí Minh","chủ nghĩa mác-lênin":"Chủ nghĩa Mác - Lênin"},
    ensure_ascii=False,indent=2),encoding="utf8")
print(DATA,len(records))
