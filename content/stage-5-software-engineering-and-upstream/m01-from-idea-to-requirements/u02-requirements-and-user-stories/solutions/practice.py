def find_vague_words(text, vague_words):
    targets = {w.lower() for w in vague_words}
    found = set()
    for token in text.split():
        cleaned = token.strip(".,!?;:").lower()
        if cleaned in targets:
            found.add(cleaned)
    return sorted(found)


def valid_acceptance_criteria(criteria):
    if not criteria:
        return False
    for line in criteria:
        low = line.lower()
        g = low.find("given")
        w = low.find("when")
        t = low.find("then")
        if not (0 <= g < w < t):
            return False
    return True


def ready_stories(stories, vague_words):
    targets = {w.lower() for w in vague_words}
    ready = []
    for story in stories:
        if not all(story.get(k, "").strip() for k in ("role", "goal", "benefit")):
            continue
        criteria = story.get("criteria", [])
        if not criteria:
            continue
        valid_criteria = True
        for line in criteria:
            low = line.lower()
            g, w, t = low.find("given"), low.find("when"), low.find("then")
            if not (0 <= g < w < t):
                valid_criteria = False
                break
        if not valid_criteria:
            continue
        texts = [story["goal"], *criteria]
        has_vague = any(
            token.strip(".,!?;:").lower() in targets
            for text in texts
            for token in text.split()
        )
        if not has_vague:
            ready.append(story["id"])
    return ready
