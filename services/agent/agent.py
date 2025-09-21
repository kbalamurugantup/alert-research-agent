from jinja2 import Template

TEMPLATE = Template("""## Customer & Account
- Customer: {{customer_id}} | Account: {{account_id}}
- Channel: {{channel}} | Device: {{device_id}} | NewDevice: {{is_new_device}}
- Geo: {{geo}}

## Transaction Context
- Amount: £{{amount}} {{currency}} | MCC: {{merchant_category}} | Merchant: {{merchant_id}}
- Velocity(5m): {{velocity_5m}} | MCC Risk: {{mcc_risk}}

## History (synthetic for POC)
- Disputes last 30d: {{disputes_30d}} | Alerts last 30d: {{alerts_30d}}

## Model & Rules
- Score: {{score}} ({{model_version}})
- Top drivers: {{top_drivers}}
- Reasons: {{reasons}}

## External Intel (mock)
- Merchant website: {{merchant_site}} ({{merchant_age}} days old)
- Companies registry: {{company_record}}

## Recommendation
**{{recommendation}}** — {{rec_why}}
""")

def build_research(txn: dict, scoring: dict, decision: dict) -> dict:
    feats = scoring["feature_vector"]
    ctx = {
        "customer_id": txn.get("customer_id"),
        "account_id": txn.get("account_id"),
        "channel": txn.get("channel"),
        "device_id": txn.get("device_id"),
        "is_new_device": bool(txn.get("device_is_new", False)),
        "geo": txn.get("geo", {}),
        "amount": txn.get("amount"),
        "currency": txn.get("currency", "GBP"),
        "merchant_category": txn.get("merchant_category"),
        "merchant_id": txn.get("merchant_id"),
        "velocity_5m": feats.get("velocity_5m", 0),
        "mcc_risk": feats.get("mcc_risk", 0),
        "disputes_30d": 1 if feats.get("is_new_device",0)==1 else 0,
        "alerts_30d": 0,
        "score": scoring["score"],
        "model_version": scoring["model_version"],
        "top_drivers": ", ".join(scoring.get("feature_contrib", [])),
        "reasons": ", ".join(decision.get("reasons", [])),
        "merchant_site": f"https://example.com/{txn.get('merchant_id','')}",
        "merchant_age": 21,
        "company_record": "Not found (POC mock)",
    }
    action = decision["decision"]
    if action == "DECLINE":
        rec = ("DECLINE", "very high model score; risky context")
    elif action == "ALERT":
        rec = ("ESCALATE", "needs analyst review due to features & rules")
    else:
        rec = ("APPROVE", "low to moderate risk and no blocking rules")
    ctx["recommendation"], ctx["rec_why"] = rec
    summary_md = TEMPLATE.render(**ctx)
    return {
        "case_id": f"CASE-{txn['txn_id']}",
        "txn_id": txn["txn_id"],
        "summary_md": summary_md,
        "recommendation": ctx["recommendation"],
        "confidence": round(0.65 if action=="ALERT" else 0.8, 2),
        "sources": {"db": [], "search": [], "web": [ctx["merchant_site"]]},
    }
