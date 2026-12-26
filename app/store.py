import hashlib
import json
import os

from .common import DATA, NAME, RELATIONS, lookup, norm, rows
from .graph import Graph


def driver():
    from neo4j import GraphDatabase
    uri = os.environ["NEO4J_URI"].strip()
    if not uri.startswith("neo4j+s://"):
        raise ValueError("Dùng URI neo4j+s:// do Aura cấp")
    return GraphDatabase.driver(uri, auth=(os.environ["NEO4J_USERNAME"], os.environ["NEO4J_PASSWORD"]))


def database():
    return os.getenv("NEO4J_DATABASE", "neo4j")


def prepare():
    aliases = lookup()
    sentences = {s["id"]:s for s in rows(DATA/"sentences.jsonl")}
    facts = []
    seen = set()
    for f in rows(DATA/"facts.jsonl"):
        if f["r"] not in RELATIONS or not f["refs"]:
            raise ValueError(f)
        refs = sorted(set(f["refs"]))
        source = [sentences[x] for x in refs]
        s, o = [aliases.get(norm(f[k]), f[k].strip()) for k in ("s","o")]
        key = norm(s), f["r"], norm(o), tuple(refs), norm(f["statement"])
        if key in seen:
            continue
        seen.add(key)
        facts.append(dict(id=f"F{len(facts)+1:06}", s=s, o=o, r=f["r"], refs=refs,
                          statement=f["statement"], quote=" ".join(x["text"] for x in source),
                          pages=sorted({p for x in source for p in x["pages"]}),
                          a=norm(s), b=norm(o), doc="TTHCM_2021.pdf"))
    if not facts:
        raise ValueError("Chưa có bộ ba")
    return facts, aliases


def write(tx, facts, aliases):
    digest = hashlib.sha256(json.dumps([facts,aliases],sort_keys=True).encode()).hexdigest()
    g = tx.run("""MERGE (g:QAIndex {name:$name})
                  ON CREATE SET g.digest=$digest, g.aliases=$aliases
                  RETURN g.digest AS digest""", name=NAME, digest=digest,
               aliases=json.dumps(aliases)).single()
    if g["digest"] != digest:
        raise ValueError("Đã có dữ liệu khác. Tạo GRAPH_NAME mới.")
    for i in range(0,len(facts),250):
        tx.run("""UNWIND $batch AS row
            MERGE (a:Entity {graph:$name, key:row.a}) SET a.name=row.s
            MERGE (b:Entity {graph:$name, key:row.b}) SET b.name=row.o
            MERGE (a)-[e:FACT {id:row.id}]->(b)
            SET e += row""", name=NAME,batch=facts[i:i+250]).consume()
    n = tx.run("""MATCH (:Entity {graph:$name})-[e:FACT]->()
                  RETURN count(e) AS n""",name=NAME).single()["n"]
    if n != len(facts):
        raise ValueError("Sai số lượng cạnh")
    return n


def load():
    with driver() as db, db.session(database=database()) as session:
        meta = session.run("MATCH (g:QAIndex {name:$n}) RETURN g.aliases AS a",n=NAME).single()
        if not meta:
            raise ValueError("Chưa nhập đồ thị "+NAME)
        facts = [r["f"] for r in session.run(
            "MATCH (:Entity {graph:$n})-[e:FACT]->() RETURN properties(e) AS f",n=NAME)]
        return Graph(facts,json.loads(meta["a"]))


if __name__ == "__main__":
    import sys
    with driver() as db, db.session(database=database()) as session:
        db.verify_connectivity()
        print("Aura OK", NAME)
        if "--import" in sys.argv:
            facts, aliases = prepare()
            for statement in [
                "CREATE CONSTRAINT IF NOT EXISTS FOR (a:Entity) REQUIRE (a.graph,a.key) IS UNIQUE",
                "CREATE CONSTRAINT IF NOT EXISTS FOR (g:QAIndex) REQUIRE g.name IS UNIQUE"
            ]:
                session.run(statement).consume()
            print("FACT:",session.execute_write(write, facts, aliases))
