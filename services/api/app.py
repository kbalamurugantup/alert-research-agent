from fastapi import FastAPI, Body
from typing import Dict

app = FastAPI(title="Fraud POC (Step 1)")

@app.get("/health")
def health():
    return {"ok": True}

def toy_score(txn: Dict) -> float:
    amt = float(txn.get("amount", 0))
    base = 0.30 + (amt / 1000.0)
    return max(0.0, min(0.99, round(base, 3)))

def toy_rules(score: float) -> Dict:
    if score >= 0.95:
        return {"decision": "DECLINE", "reasons": [f"MODEL:score={score:.2f}>=0.95"]}
    if score >= 0.85:
        return {"decision": "ALERT", "reasons": [f"MODEL:score={score:.2f}>=0.85"]}
    return {"decision": "APPROVE", "reasons": [f"MODEL:score={score:.2f}<0.85"]}

@app.post("/decide")
def decide(txn: Dict = Body(...)):
    score = toy_score(txn)
    pol = toy_rules(score)
    return {
        "txn_id": txn.get("txn_id"),
        "score": score,
        "decision": pol["decision"],
        "reasons": pol["reasons"],
        "policy_version": "step1-toy-0.1",
        "model_version": "toy-heuristic-0.1",
    }
