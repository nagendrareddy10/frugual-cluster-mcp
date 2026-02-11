import asyncio
import os
import sys

# Add root to path (so 'src' is importable as a package)
sys.path.append(os.path.join(os.path.dirname(__file__)))
from src.server import prometheus_query, kubectl_get, kubectl_describe, list_pods_with_metrics, estimate_cost

async def test_tools():
    print("Testing MCP Tools...")
    
    # Test Cost Estimation (Pure logic, no ext dep needed)
    print("\n[Test] estimate_cost")
    cost = estimate_cost(cpu_cores=2.0, memory_gb=4.0)
    print(f"Result: {cost}")
    assert cost["total_cost"] == 80.0 # (2*20) + (4*10)

    # Test Kubernetes (Mock/Safe if no cluster)
    print("\n[Test] kubectl_get pods")
    pods = kubectl_get("pods", namespace="default")
    print(f"Result (First 2): {pods[:2] if isinstance(pods, list) else pods}")

    # Test Prometheus (Mock/Safe if no prom)
    print("\n[Test] prometheus_query")
    # This might fail or return error if not connected, which is expected in unit/mock test
    res = prometheus_query("up")
    print(f"Result: {res}")
    
    print("\n[Test] list_pods_with_metrics")
    try:
        pods_with_metrics = list_pods_with_metrics(namespace="default")
        print(f"Result (First 1): {pods_with_metrics[:1] if isinstance(pods_with_metrics, list) else pods_with_metrics}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_tools())
