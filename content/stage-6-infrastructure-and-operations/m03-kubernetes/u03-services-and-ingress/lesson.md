# Services and Ingress

## Why
Pods come and go, and their IPs change every time. **Services** give internal callers a stable name and IP, while **Ingress** routes external HTTP/HTTPS requests to the right Service by host and path.

## Traffic flow

```text
Internet -> Ingress (app.example/api -> notes-api:80)
               |
               v
        Service notes-api (ClusterIP, port 80 -> targetPort 8000)
               |
        +------+------+
        v             v
    Pod A:8000    Pod B:8000   (Ready Endpoints only)
```

## Service types
- **ClusterIP**: internal-only virtual IP + DNS (`<svc>.<ns>.svc.cluster.local`).
- **NodePort**: exposes the Service on `<NodeIP>:<30000-32767>`.
- **LoadBalancer**: provisions a cloud load balancer pointing at the Service.

## Ingress path matching
Ingress controllers route by hostname and longest matching path prefix on segment boundaries (`/api` matches `/api/notes`, not `/apiv2`).

## Summary
Point internal traffic at ClusterIP Services (backed automatically by Ready Pod Endpoints), and use Ingress for external HTTP/HTTPS host and path routing.
