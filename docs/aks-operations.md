# AKS operations runbook

The deployment uses two Flask replicas, HTTP probes on `/health`, resource requests/limits and a rolling update with zero unavailable replicas. Resource values are initial estimates; tune using measured utilization. A rollout may need capacity for a third pod.

## Read-only checks

```sh
kubectl config current-context
kubectl -n flask-app get pods,svc,ingress
kubectl -n flask-app describe deployment flask-app
kubectl -n flask-app rollout status deployment/flask-app --timeout=5m
kubectl -n flask-app get events --sort-by=.lastTimestamp
kubectl -n flask-app logs -l app=flask-app --tail=100
```

Check events for failed scheduling, image pull errors or failed probes. For OOMKilled, inspect memory usage before changing limits. For readiness failures, verify the application listens on port 5000 and returns HTTP 200 at `/health`.

## Deployment safety

Both Azure pipeline YAML files disable YAML CI and PR triggers. Check Azure DevOps UI trigger overrides, branch policies and external integrations before merging; they can still initiate a run. Run the deployment manually only after confirming subscription, cluster, registry, cost and permissions. No cloud deployment is required to review this PR.

## Rollback

After explicit operator approval and verification of the target cluster, use `kubectl -n flask-app rollout undo deployment/flask-app` and monitor rollout status. Rollback changes live infrastructure and is not an automatic step.

## Service has no traffic

Compare the Service selector with pod labels and inspect EndpointSlices before restarting anything:

```sh
kubectl -n flask-app get pods -l app=flask-app --show-labels
kubectl -n flask-app describe service flask-service
kubectl -n flask-app get endpointslices -l kubernetes.io/service-name=flask-service -o wide
````

No ready endpoints usually means a selector mismatch or failing readiness probes. If endpoints exist, confirm Service port and targetPort are both 5000. Check ingress routing separately. Do not expose the internal Service publicly as a troubleshooting shortcut.
