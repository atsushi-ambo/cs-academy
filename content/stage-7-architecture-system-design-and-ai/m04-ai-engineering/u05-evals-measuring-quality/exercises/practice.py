def grade_case(output, rule):
    raise NotImplementedError


def classification_metrics(predictions, labels):
    raise NotImplementedError


def compare_versions(baseline, candidate):
    raise NotImplementedError


def parse_judge_verdict(raw_text, min_score=4):
    raise NotImplementedError
