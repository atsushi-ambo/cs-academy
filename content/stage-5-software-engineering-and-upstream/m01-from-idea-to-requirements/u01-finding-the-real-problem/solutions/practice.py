def count_incidents(notes, target):
    incident_ids = set()
    for incident, task, failed in notes:
        if task == target and failed:
            incident_ids.add(incident)
    return len(incident_ids)


def trial_status(outcomes, min_attempts, min_successes):
    if len(outcomes) < min_attempts:
        return "too little data"
    if sum(outcomes) >= min_successes:
        return "met"
    return "missed"


def needs_more_evidence(groups, minimum):
    names = []
    for task, outcomes in groups:
        if len(outcomes) < minimum:
            names.append(task)
    return names
