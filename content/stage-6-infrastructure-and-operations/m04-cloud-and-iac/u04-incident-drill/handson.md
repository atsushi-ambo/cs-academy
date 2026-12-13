# Run a local incident drill in kind

These optional commands run in your own terminal against a local `kind` cluster. They are not graded.

## 1. Deploy a healthy app, then break it with a bad image tag

```sh
kubectl create deployment drill --image=nginx:1.27 --replicas=2
kubectl rollout status deployment/drill
kubectl set image deployment/drill nginx=nginx:does-not-exist-999
```

## 2. Triage the broken rollout

```sh
kubectl get pods -l app=drill
kubectl describe pod -l app=drill | tail -n 25
```

Look for `ImagePullBackOff` / `ErrImagePull` in the Pod status and events. Notice that at least one old `nginx:1.27` Pod stays Ready because of `maxUnavailable`.

## 3. Mitigate with a rollback and verify recovery

```sh
kubectl rollout undo deployment/drill
kubectl rollout status deployment/drill
kubectl get pods -l app=drill
```

## 4. Clean up

```sh
kubectl delete deployment drill
```

## Check your notes
- Record the exact event message that revealed the bad image tag.
- Write a 3-line blameless timeline (broken deploy -> triage -> rollback verified) and one CI guardrail to prevent it.
