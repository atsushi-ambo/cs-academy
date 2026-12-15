def missing_sections(markdown_text, required):
    present = set()
    for line in markdown_text.splitlines():
        if line.startswith("## "):
            present.add(line[3:].strip().lower())
    return [sec for sec in required if sec.lower() not in present]


def rank_alternatives(weights, alternatives):
    scored = []
    for name, ratings in alternatives.items():
        score = sum(weights[c] * ratings[c] for c in weights)
        scored.append((name, score))
    return sorted(scored, key=lambda item: (-item[1], item[0]))


def review_blockers(goals, non_goals, risks):
    conflicts = sorted(set(goals) & set(non_goals))
    unmitigated = sorted(
        r["name"]
        for r in risks
        if r.get("severity") == "high" and not r.get("mitigation", "").strip()
    )
    return {
        "scope_conflicts": conflicts,
        "unmitigated_high_risks": unmitigated,
    }
