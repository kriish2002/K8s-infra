# Kubernetes Infrastructure & Azure DevOps CI/CD Lab

> A practical DevOps repository for learning Kubernetes resources and deploying a containerized Python Flask application to **Azure Kubernetes Service (AKS)** using **Azure DevOps Pipelines** and **Azure Container Registry (ACR)**.

![Kubernetes](https://img.shields.io/badge/Kubernetes-Manifests-326CE5?logo=kubernetes&logoColor=white) ![Azure](https://img.shields.io/badge/Azure-AKS%20%7C%20ACR-0078D4?logo=microsoftazure&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?logo=docker&logoColor=white)

## Overview

This repository contains hands-on examples for Kubernetes Pods, ReplicaSets, Deployments, Services, Namespaces, Ingress, node affinity, taints and tolerations, plus an Azure DevOps pipeline that builds a Docker image, pushes it to ACR and deploys it to AKS.

The main application is a Python Flask service in `app/`. The deployment, service and ingress manifests at the root are configured for the `flask-app` namespace.

**Note:** This is a learning/demo repository. Azure resource names, agent pool and registry references in the pipeline are environment-specific. Do not assume they exist in another subscription. Running its CI/CD pipeline can push images and change live Kubernetes workloads.

## Architecture

```text
Source code (app/)
       |
       v
Azure DevOps Pipeline (azure-pipelines.yml)
       |
       +--> Docker build --> Azure Container Registry (ACR)
       |
       +--> AKS: Namespace -> Deployment (2 Flask replicas)
                               |
                               v
                         ClusterIP Service
                               ^
                               |
                         NGINX Ingress
                               ^
                               |
                       HTTP client / user
```

## Repository structure

```text
K8s-infra/
├── app/                    # Python Flask application and Dockerfile
├── Axion/                  # Separate NGINX-based Kubernetes examples
├── ngnix/                  # NGINX ConfigMap, Deployment and Service examples
├── namespace.yaml          # flask-app and nginx namespaces
├── deployment.yaml         # Flask Deployment (2 replicas)
├── services.yaml           # Flask ClusterIP Service
├── ingress.yaml            # NGINX Ingress routing to Flask Service
├── pod.yaml                # Standalone NGINX Pod example
├── Replica.yaml            # ReplicaSet practice
├── Nordport.yaml           # NodePort Service example (port 30080)
├── taint.yaml              # Toleration + node affinity example
├── azure-pipelines.yml     # Azure DevOps build/push/deploy pipeline
├── pipeline.yaml           # Alternate Azure DevOps pipeline example
└── README.md
```

## Prerequisites

- Docker Engine or Docker Desktop for local image builds.
- `kubectl` and access to a Kubernetes cluster (for example, Kind, Minikube or AKS).
- Azure CLI, an Azure subscription, an existing AKS cluster and ACR **only for Azure deployment**.
- Azure DevOps with an authorized Azure Resource Manager service connection and a working agent **only for CI/CD**.
- An installed NGINX Ingress controller if you intend to test `ingress.yaml`.

## Quick start (manual Kubernetes lab)

First, clone and inspect the YAML files and the image references. **`kubectl apply` modifies the active cluster**, so use a disposable lab cluster and confirm your current context.

```bash
git clone https://github.com/kriish2002/K8s-infra.git
cd K8s-infra
kubectl config current-context
kubectl apply --dry-run=client -f namespace.yaml
kubectl apply --dry-run=client -f deployment.yaml
kubectl apply --dry-run=client -f services.yaml
kubectl apply --dry-run=client -f ingress.yaml
```

To deploy the main Flask lab **after reviewing the resource definitions and registry access**:

```bash
kubectl apply -f namespace.yaml
kubectl apply -f deployment.yaml
kubectl apply -f services.yaml
kubectl get deployments,pods,services -n flask-app
kubectl rollout status deployment/flask-app -n flask-app
```

The Flask pod does not need Kubernetes API access, so automatic service-account token mounting is disabled.

The root Deployment currently references `krishaflaskacr2026.azurecr.io/python-flask-app:1.0`. Replace this with an image you own, or ensure the cluster can pull from that registry. Without permissions, pods may show `ImagePullBackOff`.

### Access the application without Ingress

Forward the ClusterIP service to your local machine:

```bash
kubectl port-forward -n flask-app service/flask-service 5000:5000
```

In a separate terminal, visit `http://localhost:5000`. Ingress is optional for this test.

### Enable Ingress (optional)

```bash
kubectl apply -f ingress.yaml
kubectl get ingress -n flask-app
```

An NGINX Ingress controller must already exist. The repository Ingress has no hostname restriction and has SSL redirection disabled; review this before exposing to any public network. Configure TLS and appropriate routing for real deployments.

## Azure DevOps CI/CD flow

The checked-in `azure-pipelines.yml` has `trigger: none` and `pr: none`; it must be queued manually. It defines two stages:

1. **Build** — logs into Azure, builds the image using `app/Dockerfile`, authenticates to ACR and pushes a tag based on `$(Build.BuildId)`.
2. **Deploy** — obtains AKS credentials, applies Kubernetes manifests, updates the Flask Deployment image and waits for the rollout.

Pipeline parameters currently assume:

| Setting | Existing repository value |
|---|---|
| Service connection | `azure-connection` |
| Agent pool | `Azure_ka_Agent` |
| Resource group | `k8s` |
| AKS cluster | `K8S-cluster` |
| ACR name | `krishaflaskacr2026` |
| App image | `python-flask-app` |
| Namespace | `flask-app` |

> **Safety:** The pipeline is manual-only in the checked-in YAML. Queuing it can build, push and deploy; confirm the actual Azure DevOps pipeline settings and permissions before running it. A Windows-specific Docker Desktop path is present in the pipeline and may need adjustment on other agents. `pipeline.yaml` is an alternate sample, not necessarily the pipeline selected in Azure DevOps.

## Kubernetes practice examples

| File/folder | What it demonstrates |
|---|---|
| `pod.yaml` | Basic NGINX Pod |
| `Replica.yaml` | ReplicaSet and desired replicas |
| `Nordport.yaml` | Exposing a service with NodePort |
| `taint.yaml` | Scheduling with tolerations and required node affinity |
| `ngnix/` | NGINX Deployment, ConfigMap and Service |
| `Axion/` | Additional NGINX manifests |

These are **independent learning examples**. Do not apply every YAML file as one production stack; labels, namespaces, images and scheduling constraints need review.

## Troubleshooting commands

```bash
kubectl get nodes
kubectl get pods -A
kubectl get all -n flask-app
kubectl describe pod <pod-name> -n flask-app
kubectl logs deployment/flask-app -n flask-app
kubectl get events -n flask-app --sort-by=.metadata.creationTimestamp
kubectl rollout status deployment/flask-app -n flask-app
kubectl get ingress -n flask-app
```

- **ImagePullBackOff:** verify registry URL, image tag and AKS permission to pull from ACR.
- **Pending:** check node resources, selectors, affinity, taints and tolerations.
- **CrashLoopBackOff:** inspect application logs, startup command and runtime configuration.
- **Service not reachable:** check matching pod labels, service selector and ports.
- **Ingress not working:** verify the controller, IngressClass, service endpoints and external networking.
- **Pipeline failure:** inspect the Azure service connection, agent prerequisites and AKS/ACR permissions.

## Clean up

Only remove resources that you created in a disposable lab cluster. Avoid deleting an entire namespace if other workloads share it.

```bash
kubectl delete -f ingress.yaml --ignore-not-found
kubectl delete -f services.yaml --ignore-not-found
kubectl delete -f deployment.yaml --ignore-not-found
```

## Learning outcomes

Practice Kubernetes workloads and networking, containerized Flask deployment, AKS/ACR integration, and troubleshooting CI/CD deployments from source to Kubernetes.

**Maintainer:** [kriish2002](https://github.com/kriish2002) · **Purpose:** DevOps learning and infrastructure practice.
