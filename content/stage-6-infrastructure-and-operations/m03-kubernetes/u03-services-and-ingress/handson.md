# Expose a Deployment with a Service

These optional commands run against your local `kind` cluster (not graded).

## 1. Create a Deployment and ClusterIP Service

```sh
kubectl create deployment demo-web --image=nginx:1.27-alpine --replicas=2
kubectl expose deployment demo-web --port=80 --target-port=80
```

## 2. Inspect Service and Endpoints

```sh
kubectl get svc demo-web
kubectl get endpoints demo-web
```

Confirm `ENDPOINTS` lists two Pod IP addresses (`<pod-ip>:80`).

## 3. Test through port-forward

```sh
kubectl port-forward svc/demo-web 8080:80
```

In another terminal, run `curl -I http://127.0.0.1:8080`, then stop port-forward and clean up:

```sh
kubectl delete svc demo-web
kubectl delete deployment demo-web
```
