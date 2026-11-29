# Association, aggregation, and composition

## Why

Real programs are many objects that work together. A service uses a notifier, a team holds servers, and a service owns its retry counter.
If you do not decide who creates a part, who may share it, and who ends it, bugs appear: two services silently share one counter, or a deleted team takes shared servers with it.

## Diagram

```text
dependency    Deploy ..uses..> Notifier        (argument of one call, then let go)
aggregation   Team  o-------> Server           (shared; Server outlives Team)
composition   Service *-----> HealthCheck      (owned; dies with Service)
```

Read each line as: the arrow points to the part. A dotted arrow means a short use. An open diamond means the whole holds a shared part. A filled star means the whole owns the part.

## Example

```python
class Service:
    def __init__(self, name, check, notifier):
        self.name = name
        self._check = check          # injected part
        self._notifier = notifier    # may be shared with other services

    def poll(self):
        if not self._check.run():
            self._notifier.send(self.name + " is down")
```

The service delegates the work. In a test, pass small fakes that have `run` and `send`.

## Common mistakes

- Using a default argument such as `check=Check()`. It is built once and shared by every call.
- Keeping the caller's list instead of copying it, so two objects share one container.
- Handing out an owned part, so it can outlive its whole.
- Comparing shared parts with `==` when you mean "the same object". Use `is`.
- Making `Service` inherit from `HealthCheck` just to reuse code. Then a service is a check and exposes all its methods.

## At work

Alert managers, deploy jobs, and monitors are all built from parts: probes, notifiers, schedulers.
Passing the parts in makes each one testable on its own and easy to swap.

## Summary

Ask who creates the part, who may share it, and who ends it. A short call can create a dependency. An association describes a relationship between objects. This lesson uses aggregation for shared parts and composition for owned parts.
Prefer has-a with delegation over inheritance unless the relation is truly is-a.

## Model explanation

A team holds servers that exist on their own, so two teams can share one server and the server outlives the team. A service owns its health check. It creates the check, nobody else holds it, and it goes away with the service. With composition I choose what to show and I can swap the part.
