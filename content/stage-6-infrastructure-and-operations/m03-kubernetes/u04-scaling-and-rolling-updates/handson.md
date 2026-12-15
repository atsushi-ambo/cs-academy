# Scale and update a Deployment in kind

These optional commands run in your own terminal against a local `kind` cluster. They are not graded.

## 1. Create a Deployment and scale it

```sh
kubectl create deployment web --image=nginx:1.25 --replicas=2
kubectl scale deployment/web --replicas=4
kubectl get deployment web
```

Confirm `READY` reaches `4/4`.

## 2. Trigger a rolling update

```sh
kubectl set image deployment/web nginx=nginx:1.27
kubectl rollout status deployment/web
kubectl get rs -l app=web
```

You should see two ReplicaSets: the old one scaled down to `0` and the new one at `4`.

## 3. Roll back to the previous revision

```sh
kubectl rollout history deployment/web
kubectl rollout undo deployment/web
kubectl rollout status deployment/web
```

## Check your notes
- Record the `READY` and `UP-TO-DATE` counts before and after scaling.
- Note how many ReplicaSets remain after the update and why Kubernetes keeps old ones.
- Clean up when finished: `kubectl delete deployment web`.
