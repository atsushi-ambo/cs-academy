# Inject ConfigMaps and Secrets in kind

These optional commands run in your own terminal against a local `kind` cluster. They are not graded.

## 1. Create a ConfigMap and a Secret

```sh
kubectl create configmap app-config --from-literal=LOG_LEVEL=info --from-literal=APP_ENV=staging
kubectl create secret generic app-secret --from-literal=API_TOKEN=demo-token-123
```

## 2. Inspect how Kubernetes stores them

```sh
kubectl get configmap app-config -o yaml
kubectl get secret app-secret -o yaml
```

Notice `app-secret` shows a base64 string under `data.API_TOKEN`. Decode it locally:

```sh
kubectl get secret app-secret -o jsonpath='{.data.API_TOKEN}' | base64 -d; echo
```

## 3. Clean up

```sh
kubectl delete configmap app-config
kubectl delete secret app-secret
```

## Check your notes
- Confirm that decoding `data.API_TOKEN` returns `demo-token-123`.
- Note two controls needed to actually protect Secrets (RBAC and encryption at rest).
