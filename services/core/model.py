from joblib import load
import numpy as np

_model = None
MODEL_VERSION = "sklr-logreg-synth-0.1"

def load_model():
    global _model
    if _model is None:
        _model = load("services/core/model.joblib")
    return _model

def featureize(txn: dict) -> dict:
    amt = float(txn.get("amount", 0))
    is_new_device = 1 if txn.get("device_is_new", False) else 0
    vel = int(txn.get("features", {}).get("txn_count_last_5m", 0))
    mcc = txn.get("merchant_category", "0000")
    mcc_risky = 1 if mcc in {"4829","5947","5967","5999"} else 0
    return {"amount": amt, "is_new_device": is_new_device, "velocity_5m": vel, "mcc_risk": mcc_risky}

def score_txn(txn: dict) -> dict:
    m = load_model()
    feats = featureize(txn)
    X = np.array([[feats["amount"], feats["is_new_device"], feats["velocity_5m"], feats["mcc_risk"]]])
    proba = float(m.predict_proba(X)[0,1])
    return {
        "txn_id": txn["txn_id"],
        "model_version": MODEL_VERSION,
        "score": round(proba, 4),
        "feature_vector": feats,
        "feature_contrib": ["amount","is_new_device","velocity_5m","mcc_risk"]
    }
