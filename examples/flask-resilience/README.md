# Flask resilience policy examples

Optional policies for the existing `flask-app` Deployment (2 replicas) in the `flask-app` namespace.

- **PodDisruptionBudget:** requires at least one matching pod to remain available during voluntary disruptions. It does not protect against involuntary node failure.
- **NetworkPolicy:** allows TCP/5000 traffic from pods in any namespace and denies other ingress to selected Flask pods **only if the cluster networking plugin enforces NetworkPolicy**. This is not a production least-privilege policy; restrict `namespaceSelector` for real deployments. Verify the ingress controller's network placement before applying.

These optional manifests are intentionally outside the root manifests referenced by the Azure DevOps deployment. Applying a NetworkPolicy may interrupt traffic if your cluster uses a different ingress flow.

## Validate before changing a cluster

```bash
kubectl config current-context
kubectl apply --dry-run=client -f examples/flask-resilience/poddisruptionbudget.yaml
kubectl apply --dry-run=client -f examples/flask-resilience/networkpolicy.yaml
```

Only apply manually after reviewing traffic and disruption requirements:

```bash
kubectl apply -f examples/flask-resilience/poddisruptionbudget.yaml
kubectl apply -f examples/flask-resilience/networkpolicy.yaml
kubectl get pdb,networkpolicy -n flask-app
```

No CI/CD pipeline, image reference, or active deployment is modified in this example.
