# Background jobs and cron

An email request can return quickly while a worker handles slow delivery.

## Schedule work and process it later

```text
HTTP request --------> enqueue job ---> queue ---> worker ---> email provider
HTTP 202 <------------ acceptance         ^           |
cron at chosen times -> enqueue job       +---- retry if needed
```

A request or a clock can add work to the same queue. The worker tries to send it later.
A queue may keep a job if the worker fails.

## Example

```python
def due(hour, minute):
    return hour == 9 and minute % 15 == 0

print(due(9, 45), due(10, 0))
```

The line is True False. This checks the schedule */15 9 * * * using a 24-hour clock.

## Common mistakes

Read minute before hour. Check the scheduler's time zone. Local clock changes may affect which times run.
Keep an accepted job in durable storage if a restart must preserve it.
A timeout can leave the send result unknown. Retrying may cause a duplicate.

## Real-world use

A small app can use FastAPI background tasks after a response for work it can afford to lose on restart.
A durable queue and a worker are better when a repair alert must survive a restart.
Cron can trigger a job at set times. It does not track whether the email reached a mailbox.

## Summary

A scheduler decides when. A queue holds work. A worker tries it and records what the provider accepted.
