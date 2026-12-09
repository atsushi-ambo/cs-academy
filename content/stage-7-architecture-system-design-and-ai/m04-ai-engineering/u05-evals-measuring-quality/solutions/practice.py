def grade_case(output, rule):
    import json

    kind = rule["kind"]
    if kind == "exact":
        return output.strip() == rule["expected"].strip()
    if kind == "contains":
        return rule["expected"].lower() in output.lower()
    if kind == "json_keys":
        try:
            parsed = json.loads(output)
        except json.JSONDecodeError:
            return False
        if not isinstance(parsed, dict):
            return False
        return all(key in parsed for key in rule["required"])
    raise ValueError("unknown grader kind")


def classification_metrics(predictions, labels):
    if len(predictions) != len(labels):
        raise ValueError("length mismatch")
    tp = fp = fn = matches = 0
    for pred, label in zip(predictions, labels):
        if pred == label:
            matches += 1
        if pred and label:
            tp += 1
        elif pred and not label:
            fp += 1
        elif not pred and label:
            fn += 1
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    pass_rate = matches / len(labels) if labels else 0.0
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "pass_rate": round(pass_rate, 4),
    }


def compare_versions(baseline, candidate):
    if set(baseline) != set(candidate):
        raise ValueError("mismatched cases")
    regressions = sorted(cid for cid in baseline if baseline[cid] and not candidate[cid])
    improvements = sorted(cid for cid in baseline if not baseline[cid] and candidate[cid])
    return {
        "regressions": regressions,
        "improvements": improvements,
        "net_change": len(improvements) - len(regressions),
    }


def parse_judge_verdict(raw_text, min_score=4):
    import json

    invalid = {"valid": False, "passed": False, "score": None}
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        return invalid
    if not isinstance(data, dict):
        return invalid
    score = data.get("score")
    reason = data.get("reason")
    if type(score) is not int or not (1 <= score <= 5):
        return invalid
    if not isinstance(reason, str) or not reason.strip():
        return invalid
    return {"valid": True, "passed": score >= min_score, "score": score}
