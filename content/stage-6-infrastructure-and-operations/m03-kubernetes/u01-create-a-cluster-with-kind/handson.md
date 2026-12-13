# Create a local Kubernetes cluster with kind

These optional commands require `docker`, `kind`, and `kubectl` locally (not graded).

## 1. Create a cluster

```sh
kind create cluster --name cs-lab
```

## 2. Verify context and nodes

```sh
kubectl config current-context
kubectl cluster-info
kubectl get nodes
```

Confirm `current-context` is `kind-cs-lab` and the node status is `Ready`.

## 3. Inspect control-plane Pods

```sh
kubectl get pods -n kube-system
```

Look for `kube-apiserver`, `etcd`, `kube-scheduler`, and `kube-controller-manager`.

## 4. Clean up when finished

```sh
kind delete cluster --name cs-lab
```
