from typing import Tuple, List, Dict
POLICY_VERSION = "simple-rules-0.1"

def decide(score: float, feats: Dict) -> Tuple[str, List[str]]:
    reasons = []
    if score >= 0.90:
        reasons.append(f"MODEL:score>={score:.2f}")
        return "DECLINE", reasons
    if score >= 0.75:
        reasons.append(f"MODEL:score>={score:.2f}")
        if feats.get("is_new_device", 0) == 1 or feats.get("velocity_5m", 0) >= 5:
            reasons.append("RULE:high_risk_context")
            return "ALERT", reasons
        return "ALERT", reasons
    if score >= 0.40:
        reasons.append(f"MODEL:score>={score:.2f}")
        if feats.get("velocity_5m", 0) >= 7:
            reasons.append("RULE:velocity_spike")
            return "ALERT", reasons
        return "APPROVE", reasons
    reasons.append(f"MODEL:score<{score:.2f}")
    return "APPROVE", reasons
