def validate_talk_timing(sections, max_seconds=300):
    issues = []
    total = sum(sec for _, sec in sections)
    if not sections:
        issues.append("empty_talk")
    if any(sec <= 0 for _, sec in sections):
        issues.append("non_positive_duration")
    if total > max_seconds:
        issues.append("over_time_limit")
    tradeoff_secs = sum(sec for name, sec in sections if name == "tradeoffs")
    has_tradeoffs = any(name == "tradeoffs" for name, _ in sections)
    if not has_tradeoffs or (total > 0 and tradeoff_secs < 0.2 * total):
        issues.append("under_weighted_tradeoffs")
    issues.sort()
    return (len(issues) == 0, total, issues)


def format_tradeoff_card(decision, chosen, alternative, benefit, cost, mitigation):
    fields = (decision, chosen, alternative, benefit, cost, mitigation)
    if not all(isinstance(f, str) and f.strip() for f in fields):
        raise ValueError("incomplete tradeoff")
    d, ch, alt, ben, cst, mit = (f.strip() for f in fields)
    return "\n".join(
        [
            f"Decision: {d} ({ch} over {alt})",
            f"Benefit: {ben}",
            f"Cost: {cst}",
            f"Mitigation: {mit}",
        ]
    )


def score_presentation_deck(slides):
    total_seconds = sum(s["seconds"] for s in slides)
    issues = []
    if len(slides) < 4 or len(slides) > 7:
        issues.append("slide_count")
    dense = False
    for slide in slides:
        bullets = slide["bullets"]
        if len(bullets) > 4 or any(len(b.split()) > 14 for b in bullets):
            dense = True
            break
    if dense:
        issues.append("dense_slide")
    if total_seconds < 240 or total_seconds > 300:
        issues.append("timing_out_of_range")
    issues.sort()
    return {"ok": len(issues) == 0, "total_seconds": total_seconds, "issues": issues}
