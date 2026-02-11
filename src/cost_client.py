from typing import Dict, Any

class CostClient:
    def __init__(self, cost_per_cpu: float = 20.0, cost_per_gb_ram: float = 10.0):
        """
        Simple cost estimator.
        MVP: Fixed cost per CPU core/month ($20) and GB RAM/month ($10).
        """
        self.cost_per_cpu = cost_per_cpu
        self.cost_per_gb_ram = cost_per_gb_ram

    def estimate_monthly_cost(self, cpu_request: float, memory_request_gb: float) -> Dict[str, Any]:
        """
        Estimate monthly cost based on resource requests.
        """
        cpu_cost = cpu_request * self.cost_per_cpu
        memory_cost = memory_request_gb * self.cost_per_gb_ram
        total_cost = cpu_cost + memory_cost
        
        return {
            "currency": "USD",
            "period": "monthly",
            "cpu_cost": round(cpu_cost, 2),
            "memory_cost": round(memory_cost, 2),
            "total_cost": round(total_cost, 2)
        }
