# Deploy an app and watch self-healing

These optional commands run against your local `kind` cluster (not graded).

## 1. Create a Deployment with 2 replicas

```sh
kubectl create deployment demo-web --image=nginx:1.27-alpine --replicas=2
kubectl get deployments,rs,pods -l app=demo-web
```

## 2. Inspect a Pod and its logs

```sh
kubectl describe deployment demo-web
kubectl logs -l app=demo-web --tail=20
```

## 3. Trigger self-healing

Delete one Pod and immediately watch Kubernetes recreate it:

```sh
kubectl delete pod <pod-name>
kubectl get pods -l app=demo-web
```

Notice a brand-new Pod name appears so the replica count stays at 2.

## 4. Clean up

```sh
kubectl delete deployment demo-web
```
