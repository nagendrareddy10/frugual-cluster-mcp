import os
import logging
from mcp.server.fastmcp import FastMCP
from typing import List, Dict, Any, Optional

from src.prom_client import PromClient
from src.k8s_client import K8sClient
from src.cost_client import CostClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize clients
prom_url = os.getenv("PROMETHEUS_URL", "http://localhost:9090")
kubeconfig = os.getenv("KUBECONFIG", None)

prom_client = PromClient(url=prom_url)
k8s_client = K8sClient(kubeconfig_path=kubeconfig)
cost_client = CostClient()

# Initialize FastMCP server
mcp = FastMCP("frugal-cluster-mcp")

@mcp.tool()
def prometheus_query(query: str) -> List[Dict[str, Any]]:
    """
    Execute a PromQL query against the configured Prometheus instance.
    Args:
        query: The PromQL query string.
    Returns:
        A list of results from Prometheus.
    """
    logger.info(f"Executing Prometheus query: {query}")
    return prom_client.query(query)

@mcp.tool()
def kubectl_get(resource_type: str, namespace: str = "default") -> Any:
    """
    Get Kubernetes resources. Currently supports 'pods'.
    Args:
        resource_type: The type of resource to get (e.g., 'pods').
        namespace: The namespace to list resources from.
    Returns:
        A list of resources or an error message.
    """
    logger.info(f"Getting k8s resource: {resource_type} in namespace: {namespace}")
    if resource_type.lower() == "pods":
        return k8s_client.list_pods(namespace)
    else:
        return {"error": f"Resource type '{resource_type}' not supported yet."}

@mcp.tool()
def kubectl_describe(resource_type: str, name: str, namespace: str = "default") -> Any:
    """
    Describe a specific Kubernetes resource.
    Args:
        resource_type: The type of resource (e.g., 'pods').
        name: The name of the resource.
        namespace: The namespace of the resource.
    Returns:
        Detailed information about the resource.
    """
    logger.info(f"Describing k8s resource: {resource_type}/{name} in namespace: {namespace}")
    if resource_type.lower() == "pods":
        return k8s_client.get_pod_details(name, namespace)
    else:
        return {"error": f"Resource type '{resource_type}' not supported yet."}

@mcp.tool()
def estimate_cost(cpu_cores: float, memory_gb: float) -> Dict[str, Any]:
    """
    Estimate the monthly cost for a given amount of resources.
    Args:
        cpu_cores: Number of CPU cores requested.
        memory_gb: Amount of memory in GB requested.
    Returns:
        Estimated monthly cost.
    """
    return cost_client.estimate_monthly_cost(cpu_cores, memory_gb)

@mcp.tool()
def list_pods_with_metrics(namespace: str = "default") -> List[Dict[str, Any]]:
    """
    List pods in a namespace and include their current CPU and Memory usage.
    This is a high-level helper to avoid making multiple round-trips.
    Args:
        namespace: The namespace to list pods from.
    Returns:
        A list of pods with their 'usage' metrics attached.
    """
    logger.info(f"Listing pods with metrics in namespace: {namespace}")
    pods = k8s_client.list_pods(namespace)
    
    # If there's an error in listing pods, return it
    if pods and "error" in pods[0]:
        return pods

    for pod in pods:
        name = pod["name"]
        # Get usage for 5m duration to get current rate
        cpu_usage = prom_client.get_cpu_usage(name, namespace, duration="5m")
        memory_usage = prom_client.get_memory_usage(name, namespace)
        
        # Parse Prometheus results (simplified for MVP)
        pod["usage"] = {
            "cpu": cpu_usage,
            "memory": memory_usage
        }
    
    return pods

if __name__ == "__main__":
    # Initialize and run the server
    mcp.run()
