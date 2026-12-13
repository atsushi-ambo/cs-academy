# Stateful apps and volumes

## Why
A container's local filesystem disappears when its Pod is deleted or rescheduled. Databases, queues, and search indexes need storage that survives Pod restarts and predictable network identities so replicas can find each other.

## PV, PVC, and StatefulSet

```text
StatefulSet "db" (replicas=2)
  db-0  --> PVC data-db-0 --> PV pv-01 (Retain)
  db-1  --> PVC data-db-1 --> PV pv-02 (Retain)

Headless Service "db" in namespace "prod":
  db-0.db.prod.svc.cluster.local
  db-1.db.prod.svc.cluster.local
```

- A **PersistentVolume (PV)** represents a piece of durable storage in the cluster.
- A **PersistentVolumeClaim (PVC)** is a Pod's request for storage (`storageClassName`, `accessMode`, and minimum `capacity`).
- A **StatefulSet** gives each replica a stable ordinal name (`db-0`, `db-1`), its own PVC via `volumeClaimTemplates`, and stable DNS via a **headless Service** (`clusterIP: None`).
- **Reclaim policy**: `Retain` keeps the PV and its data (`Released`) after a PVC is deleted so an operator can back it up; `Delete` removes the backing storage automatically.

## Example

```python
sts = "db"
ordinal = 0
svc = "db-headless"
ns = "prod"
print(f"{sts}-{ordinal}.{svc}.{ns}.svc.cluster.local")
```

Expected output:

```text
db-0.db-headless.prod.svc.cluster.local
```

## Common mistakes
- Using a Deployment with a shared `ReadWriteOnce` PVC for a database: multiple Pods on different nodes cannot mount the same `ReadWriteOnce` volume simultaneously.
- Leaving `reclaimPolicy: Delete` on production database volumes, risking accidental data loss when a PVC is deleted.
- Expecting `StatefulSet` deletion to delete PVCs automatically: Kubernetes keeps PVCs by default to protect data.

## Real-world use
Use managed databases (like RDS) when possible; when running stateful workloads on Kubernetes, use a StatefulSet with `volumeClaimTemplates`, a headless Service, `reclaimPolicy: Retain`, and regular automated backups.

## Model explanation
A Deployment treats Pods as interchangeable with random names and shared templates, whereas a StatefulSet gives each Pod a stable ordinal identity (such as `db-0`), stable headless DNS, and its own PVC that reattaches if the Pod restarts. Setting `reclaimPolicy: Retain` ensures the volume moves to `Released` instead of deleting data if a PVC is removed.

## Summary
Separate storage lifecycle from Pod lifecycle with PVs and PVCs, use StatefulSets for stable identity and per-pod volumes, and protect production data with `Retain` and backups.
