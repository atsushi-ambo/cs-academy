# Infrastructure as code: the idea

## Why
Clicking through cloud consoles works once, until you need a staging environment, an audit trail, or disaster recovery. Infrastructure as Code (IaC) stores your network, servers, and databases as version-controlled files so changes are peer-reviewed, repeatable, and testable.

## Desired state, plan, and apply

```text
desired (Git code)   vs   current (state / live cloud)
         \                    /
          v                  v
              plan (diff)
    + create  ~ update  - delete  = noop
                  |
                  v
                apply  --> new_state == desired
```

- **Declarative IaC** (Terraform, OpenTofu, Kubernetes manifests) describes *what* should exist; the engine computes the minimal diff to reach that state.
- **Idempotency** means applying the same configuration a second time performs zero changes (`noop` for every resource).
- **Configuration drift** occurs when someone edits a resource manually in the console so the live cloud no longer matches the recorded state file.

## Example

```python
current = {"vpc": {"cidr": "10.0.0.0/16"}, "old-sg": {"port": 22}}
desired = {"vpc": {"cidr": "10.0.0.0/16"}, "db": {"size": "small"}}
to_create = sorted(set(desired) - set(current))
to_delete = sorted(set(current) - set(desired))
print(to_create, to_delete)
```

Expected output:

```text
['db'] ['old-sg']
```

## Common mistakes
- Making "quick manual fixes" in the AWS console without updating IaC—this creates drift that gets overwritten on the next apply.
- Storing a shared state file only on one engineer's laptop instead of remote state with locking.
- Skipping the `plan` review before `apply`, accidentally deleting a stateful resource like a database.

## Real-world use
Run `terraform plan` in CI on every pull request so teammates review exact `create`, `update`, and `delete` actions before merging. Keep state in an encrypted remote backend with locking, and reconcile drift through code rather than console edits.

## Model explanation
Declarative IaC compares your desired configuration in Git against the current state to produce a plan of creates, updates, and deletes. Because apply is idempotent, running it again when nothing changed results in all no-ops. If someone edits a setting manually in the console, it creates configuration drift that a plan detects so you can bring code and reality back in sync.

## Summary
Describe desired infrastructure in version-controlled code, review plans before applying, rely on idempotency, and eliminate manual drift.
