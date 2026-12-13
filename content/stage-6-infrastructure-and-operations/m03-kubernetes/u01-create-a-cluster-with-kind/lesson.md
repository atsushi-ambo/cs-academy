# Create a cluster with kind

## Why
Kubernetes lets you run, heal, and scale containerized apps declaratively. `kind` (Kubernetes IN Docker) gives you a real local cluster in seconds without cloud costs.

## Cluster architecture

```text
kubectl ---> kube-apiserver <---> etcd (desired & actual state)
                  ^  ^
                  |  |
     kube-scheduler  kube-controller-manager   (Control Plane)
                  |
        +---------+---------+
        |                   |
   Worker Node 1       Worker Node 2
   kubelet + runtime   kubelet + runtime
```

## kubeconfig & contexts
`~/.kube/config` stores:
- **clusters**: API server URLs and CA certs
- **users**: authentication credentials
- **contexts**: a named tuple of `(cluster, user, namespace)`
- **current-context**: which context `kubectl` targets right now

Always check `kubectl config current-context` before applying changes.

## Declarative reconciliation
Instead of telling Kubernetes step-by-step how to fix a crash, you declare the **desired state**. Controllers continuously compare desired state against actual state and reconcile the difference.

## Summary
A Kubernetes cluster pairs a control plane with worker nodes; `kind` runs them in Docker containers, and `kubectl` talks to the API server selected by `current-context`.
