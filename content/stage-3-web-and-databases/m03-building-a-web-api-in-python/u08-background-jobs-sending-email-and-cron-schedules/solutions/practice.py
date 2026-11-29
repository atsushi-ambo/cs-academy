def enqueue_once(queue, seen, job_id, address):
    if job_id in seen:
        return False
    queue.append((job_id, address))
    seen.add(job_id)
    return True


def cron_matches(schedule, hour, minute):
    minute_field, hour_field, day, month, weekday = schedule.split()
    if hour_field != "*" and hour != int(hour_field):
        return False
    if minute_field == "*":
        return True
    if minute_field.startswith("*/"):
        return minute % int(minute_field[2:]) == 0
    return minute == int(minute_field)


def work_once(queue, send):
    if not queue:
        return "idle"
    if send(queue[0]):
        queue.pop(0)
        return "accepted"
    return "retry"
