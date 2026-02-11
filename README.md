# Frugal Cluster MCP Server

A Model Context Protocol (MCP) server that connects AI agents (like `gemini-cli`) to your Kubernetes cluster and Prometheus metrics. It enables intelligent resource optimization by allowing AI to "see" and "reason" about your cluster's efficiency.

## Features

- **Prometheus Integration**: Query metrics directly (CPU, Memory, Throttling).
- **Kubernetes Integration**: Inspect Pods, Deployments, and their configurations.
- **Cost Estimation**: Basic calculator to quantify resource waste.
- **High-Level Tools**: `list_pods_with_metrics` for quick cluster scans.

## Prerequisites

- Python 3.10+
- Kubernetes Cluster (Minikube, Kind, or remote)
- Prometheus installed in the cluster (and reachable)

## Installation

1.  Clone the repository:

    ```bash
    git clone <your-repo-url>
    cd frugual-cluster-mcp
    ```

2.  Create a virtual environment and install dependencies:
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ```

## Configuration

The server uses environment variables for configuration:

- `PROMETHEUS_URL`: URL of your Prometheus instance (default: `http://localhost:9090`).
- `KUBECONFIG`: Path to your kubeconfig file (default: `~/.kube/config`).

## Running the Server

To run the server in stdio mode (for MCP clients):

```bash
# Ensure .venv is active
python src/server.py
```

## Usage with Gemini CLI

To use this MCP server with the Gemini CLI, you need to configure it in your `gemini-cli` config file (usually `~/.gemini/config.json` or similar, depending on the CLI version).

**Add the following to your MCP servers configuration:**

```json
{
  "mcpServers": {
    "frugal-cluster": {
      "command": "/absolute/path/to/frugual-cluster-mcp/.venv/bin/python",
      "args": ["/absolute/path/to/frugual-cluster-mcp/src/server.py"],
      "env": {
        "PROMETHEUS_URL": "http://localhost:9090"
      }
    }
  }
}
```

_Note: Replace `/absolute/path/to/...` with the actual path on your machine._

## Example Prompts

Once connected, you can ask Gemini questions like:

- "List all pods in the default namespace and tell me which ones are over-provisioned."
- "Analyze the CPU usage of pod `payment-service` over the last 24 hours."
- "What is the estimated monthly cost of the current resources in the `production` namespace?"

## Development

- **Project Structure**:
  - `src/server.py`: Main entry point and tool definitions.
  - `src/prom_client.py`: Prometheus API wrapper.
  - `src/k8s_client.py`: Kubernetes API wrapper.
  - `src/cost_client.py`: Cost estimation logic.
