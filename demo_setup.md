# Demo Environment Setup

This guide will help you set up a local Kubernetes cluster with Prometheus and a "wasteful" application to test the Frugal Cluster MCP server.

## Prerequisites

- **Minikube**: [Install Minikube](https://minikube.sigs.k8s.io/docs/start/)
- **Helm**: [Install Helm](https://helm.sh/docs/intro/install/)
- **kubectl**: [Install kubectl](https://kubernetes.io/docs/tasks/tools/)

## Step 1: Start Minikube

Start a local cluster:

```bash
minikube start --cpus 4 --memory 8192
```

## Step 2: Install Prometheus

Add the Prometheus community Helm repo and install the stack:

```bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update
helm install prometheus prometheus-community/kube-prometheus-stack
```

Wait for the pods to be ready:

```bash
kubectl get pods -w
```

## Step 3: Deploy "Inefficient App"

Create a file named `inefficient-app.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: bulky-service
spec:
  replicas: 1
  selector:
    matchLabels:
      app: bulky
  template:
    metadata:
      labels:
        app: bulky
    spec:
      containers:
        - name: bulky
          image: nginx:latest
          resources:
            requests:
              cpu: "500m" # Over-provisioned request
              memory: "512Mi"
            limits:
              cpu: "1000m" # High limit
              memory: "1Gi"
          command: ["/bin/sh"]
          args:
            ["-c", "while true; do echo 'Wasting resources...'; sleep 10; done"]
```

Apply it:

```bash
kubectl apply -f inefficient-app.yaml
```

## Step 4: Port-Forward Prometheus

To allow the MCP server running on your host to query Prometheus inside the cluster:

```bash
# In a separate terminal
kubectl port-forward svc/prometheus-kube-prometheus-prometheus 9090:9090
```

Verify access by visiting `http://localhost:9090` in your browser.

## Step 5: Verify with MCP Server

1.  Start the MCP server (see README.md).
2.  Connect with `gemini-cli`.
3.  Ask: "List pods in the default namespace and check their CPU usage. Is `bulky-service` using its requested resources?"
