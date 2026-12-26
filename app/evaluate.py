"""Chấm trên tập đã khóa. Giữ nhãn chuẩn tách khỏi đầu vào của mô hình."""
import argparse
import json
import statistics
from pathlib import Path

from .common import DATA, RESULTS, norm, rows,save
from .qa import ask
from .store import load,prepare


def prf(pred, gold):
    hit=len(pred & gold)
    return dict(tp=hit, fp=len(pred-gold), fn=len(gold-pred),
                precision=hit/max(1,len(pred)), recall=hit/max(1,len(gold)),
                f1=2*hit/max(1,len(pred)+len(gold)))


def index():
    gold=rows(DATA/"gold.jsonl")
    scope=set(json.loads((DATA/"scope.json").read_text(encoding="utf-8-sig"))["core"])
    chunks={c["id"]:set(c["core"]) for c in rows(DATA/"chunks.jsonl")}
    if not scope or not scope<=set().union(*chunks.values()):
        raise ValueError("Kiểm tra scope.json")
    pred=[f for f in rows(DATA/"facts.jsonl") if set(f["refs"]) & chunks[f["cid"]] & scope]
    if not gold or any(not set(f["refs"]) & scope for f in gold):
        raise ValueError("Gold phải nằm trong phạm vi gán nhãn")
    def triples(items):
        return {(norm(x["s"]),x["r"],norm(x["o"])) for x in items}
    def nodes(items):
        return {norm(x[k]) for x in items for k in ("s","o")}
    return dict(entity=prf(nodes(pred),nodes(gold)),triplet=prf(triples(pred),triples(gold)))


def predict(args):
    graph=load()
    questions=rows(DATA/"questions.jsonl")
    if len({q["id"] for q in questions})!=len(questions):
        raise ValueError("Trùng ID câu")
    dest=RESULTS/args.tag
    dest.mkdir(parents=True,exist_ok=False)
    with (dest/"predictions.jsonl").open("w",encoding="utf8") as out:
        for q in questions:
            try:
                result=ask(graph,q["question"],filtered=args.filtered,depth=args.depth)
            except Exception as e:
                result=dict(error=str(e))
            print(json.dumps(dict(id=q["id"],depth=args.depth,filtered=args.filtered,**result),
                             ensure_ascii=False),file=out,flush=True)
            print(q["id"],result.get("error","OK"))


def report(args):
    metrics=index()
    dest=RESULTS/args.tag
    if (dest/"predictions.jsonl").exists():
        predictions=rows(dest/"predictions.jsonl")
        expected={x["id"] for x in rows(DATA/"questions.jsonl")}
        gold={x["id"]:x for x in rows(DATA/"answers_gold.jsonl")}
        if {x["id"] for x in predictions}!=expected or expected!=set(gold):
            raise ValueError("Thiếu câu hoặc ID không khớp")
        recalls=[]
        for p in predictions:
            found={s for e in p.get("evidence",[]) for s in e["refs"]}
            required=set(gold[p["id"]]["refs"])
            if required:
                recalls.append(len(found & required)/len(required))
        ok=[p for p in predictions if "error" not in p]
        metrics["query"]=dict(total=len(predictions),errors=len(predictions)-len(ok))
        if recalls: metrics["query"]["evidence_recall"]=statistics.mean(recalls)
        if ok:
            metrics["query"]["bfs_ms"]=statistics.mean(p["bfs_ms"] for p in ok)
            metrics["query"]["seconds"]=statistics.mean(p["seconds"] for p in ok)
        if (dest/"grades.jsonl").exists():
            grades=rows(dest/"grades.jsonl")
            if len(grades)!=len(expected) or {g["id"] for g in grades}!=expected or any(g["score"] not in (0,0.5,1) for g in grades):
                raise ValueError("Kiểm tra lại bảng chấm")
            metrics["query"]["accuracy"]=statistics.mean(g["score"]==1 for g in grades)
            metrics["query"]["mean_score"]=statistics.mean(g["score"] for g in grades)
    dest.mkdir(parents=True,exist_ok=True)
    text=json.dumps(metrics,indent=2)
    print(text)
    for folder in (RESULTS,dest):
        (folder/"metrics.json").write_text(text,encoding="utf8")
    import matplotlib.pyplot as plt
    labels={k:metrics[k]["f1"] for k in ("entity","triplet")}
    labels.update({k:v for k,v in metrics.get("query",{}).items() if k in ("accuracy","evidence_recall")})
    fig,ax=plt.subplots(figsize=(8,4))
    ax.bar([k+" F1" if k in ("entity","triplet") else k for k in labels],labels.values(),color="#09766e")
    ax.set_ylim(0,1)
    ax.set_title(args.tag)
    fig.tight_layout()
    fig.savefig(dest/"metrics.png",dpi=300)


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("action",choices=["predict","report"])
    cli.add_argument("--tag",default="index")
    cli.add_argument("--depth",type=int,choices=range(1,5),default=2)
    cli.add_argument("--filtered",action="store_true")
    args=cli.parse_args()
    if not args.tag.replace("_","").isalnum():cli.error("Tag không hợp lệ")
    (predict if args.action=="predict" else report)(args)
