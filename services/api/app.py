from fastapi import FastAPI, Body
from typing import Dict, List
from pathlib import Path
import json

from services.core.model import score_txn
from services.core.rules import decide, POLICY_VERSION
from services.agent.agent import build_research

app = FastAPI(title="Fraud POC (Step 3 – agent)")

@app.get("/health")
def health():
    return {"ok": True}

@app.post("/score")
def score(txn: Dict = Body(...)):
    return score_txn(txn)

@app.post("/decide")
def decide_endpoint(txn: Dict = Body(...), sync_agent: bool = False):
    s = score_txn(txn)
    decision, reasons = decide(s["score"], s["feature_vector"])
    out = {
        "txn_id": txn["txn_id"],
        "decision": decision,
        "reasons": reasons,
        "policy_version": POLICY_VERSION,
        "model_version": s["model_version"],
        "score": s["score"],
    }
    if decision in ("ALERT", "DECLINE"):
        out["case_id"] = f"CASE-{txn['txn_id']}"
        if sync_agent:
            out["research"] = build_research(txn, s, out)
    return out

@app.post("/batch/decide")
def batch_decide(files: List[str] = Body(...), sync_agent: bool = True):
    results = []
    Path("data/output").mkdir(parents=True, exist_ok=True)
    for fname in files:
        p = Path("data/input") / fname
        txn = json.loads(p.read_text())
        s = score_txn(txn)
        decision, reasons = decide(s["score"], s["feature_vector"])
        out = {
            "txn_id": txn["txn_id"],
            "decision": decision,
            "reasons": reasons,
            "policy_version": POLICY_VERSION,
            "model_version": s["model_version"],
            "score": s["score"],
        }
        if decision in ("ALERT","DECLINE"):
            out["case_id"] = f"CASE-{txn['txn_id']}"
            if sync_agent:
                out["research"] = build_research(txn, s, out)
        results.append(out)
    outp = Path("data/output/decisions.jsonl")
    with outp.open("w") as f:
        for r in results:
            f.write(json.dumps(r) + "\n")
    return {"ok": True, "count": len(results), "output_file": str(outp)}

# --- Helper: decide one txn (reuse logic) ---
def _decide_one(txn: Dict, sync_agent: bool = True) -> Dict:
    s = score_txn(txn)
    decision, reasons = decide(s["score"], s["feature_vector"])
    out = {
        "txn_id": txn["txn_id"],
        "decision": decision,
        "reasons": reasons,
        "policy_version": POLICY_VERSION,
        "model_version": s["model_version"],
        "score": s["score"],
    }
    if decision in ("ALERT", "DECLINE"):
        out["case_id"] = f"CASE-{txn['txn_id']}"
        if sync_agent:
            out["research"] = build_research(txn, s, out)
    return out

# --- New: batch all *.json in a directory and return a summary ---
from glob import glob
from collections import Counter

@app.post("/batch/decide_dir")
def batch_decide_dir(
    directory: str = Body(default="data/input"),
    pattern: str = Body(default="*.json"),
    sync_agent: bool = True
):
    Path("data/output").mkdir(parents=True, exist_ok=True)
    files = sorted(glob(str(Path(directory) / pattern)))
    results = []
    for f in files:
        try:
            txn = json.loads(Path(f).read_text())
            res = _decide_one(txn, sync_agent=sync_agent)
            res["_file"] = Path(f).name  # keep source file for traceability
            results.append(res)
        except Exception as e:
            results.append({"_file": Path(f).name, "error": str(e)})

    # write LDJSON for detailed review
    outp = Path("data/output/decisions.jsonl")
    with outp.open("w") as fh:
        for r in results:
            fh.write(json.dumps(r) + "\n")

    # summary: APPROVE / DECLINE / REFER (map ALERT -> REFER)
    map_dec = lambda d: ("REFER" if d == "ALERT" else d)
    counts = Counter(map_dec(r.get("decision", "ERROR")) for r in results)
    total = sum(counts.values())

    # simple metrics
    summary = {
        "total": total,
        "by_decision": dict(counts),
        "output_file": str(outp),
        "tested_files": [Path(f).name for f in files],
    }
    return {"ok": True, "summary": summary, "results": results[:5]}  # preview 1st 5
