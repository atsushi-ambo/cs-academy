def set_label(labels, element_id, text):
    if element_id not in labels:
        return False
    labels[element_id] = text
    return True


def reply_text(code, data):
    if code is None:
        return "Offline"
    if code < 200 or code >= 300:
        return "HTTP " + str(code)
    return data.get("status", "No status")


def refresh_trace(labels, element_id, result_text):
    if element_id not in labels:
        return []
    labels[element_id] = "Loading"
    history = [labels[element_id]]
    labels[element_id] = result_text
    history.append(labels[element_id])
    return history
