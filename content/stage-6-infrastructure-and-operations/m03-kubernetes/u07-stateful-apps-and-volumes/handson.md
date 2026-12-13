# Inspect a PVC and StatefulSet in kind

These optional commands run in your own terminal against a local `kind` cluster. They are not graded.

## 1. Check the cluster's StorageClass

```sh
kubectl get storageclass
```

In `kind`, you will typically see `standard (default)` using `rancher.io/local-path`.

## 2. Create a minimal StatefulSet with a headless Service

```sh
cat <<'EOF' | kubectl apply -f -
apiVersion: v1
kind: Service
metadata:
  name: web-hs
spec:
  clusterIP: None
  selector:
    app: web-sts
  ports:
  - port: 80
---
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: web
spec:
  serviceName: web-hs
  replicas: 2
  selector:
    matchLabels:
      app: web-sts
  template:
    metadata:
      labels:
        app: web-sts
    spec:
      containers:
      - name: nginx
        image: nginx:1.27
        volumeMounts:
        - name: data
          mountPath: /usr/share/nginx/html
  volumeClaimTemplates:
  - metadata:
      name: data
    spec:
      accessModes: ["ReadWriteOnce"]
      resources:
        requests:
          storage: 1Gi
EOF
```

## 3. Inspect Pods and PVCs, then clean up

```sh
kubectl get pods -l app=web-sts
kubectl get pvc
kubectl delete statefulset web
kubectl delete service web-hs
kubectl delete pvc data-web-0 data-web-1
```

## Check your notes
- Notice the Pod names `web-0` and `web-1` and matching PVCs `data-web-0` and `data-web-1`.
- Notice that deleting the StatefulSet left the PVCs intact until you deleted them explicitly.
