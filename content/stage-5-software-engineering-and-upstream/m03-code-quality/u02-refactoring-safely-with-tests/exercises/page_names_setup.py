def page_required(minutes, acknowledged):
    return minutes >= 5 and not acknowledged
