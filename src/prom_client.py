import os
from prometheus_api_client import PrometheusConnect
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

class PromClient:
    def __init__(self, url: str = "http://localhost:9090", disable_ssl: bool = True):
        self.prom = PrometheusConnect(url=url, disable_ssl=disable_ssl)

    def query(self, query_str: str) -> List[Dict[str, Any]]:
        """
        Execute a PromQL query and return the result.
        """
        try:
            result = self.prom.custom_query(query=query_str)
            return result
        except Exception as e:
            return [{"error": str(e)}]

    def get_cpu_usage(self, pod_name: str, namespace: str, duration: str = "1h") -> List[Dict[str, Any]]:
        """
        Get CPU usage for a specific pod over a duration.
        """
        query_str = f'rate(container_cpu_usage_seconds_total{{pod="{pod_name}", namespace="{namespace}"}}[{duration}])'
        return self.query(query_str)

    def get_memory_usage(self, pod_name: str, namespace: str, duration: str = "1h") -> List[Dict[str, Any]]:
        """
        Get Memory usage for a specific pod over a duration.
        """
        query_str = f'container_memory_working_set_bytes{{pod="{pod_name}", namespace="{namespace}"}}'
        return self.query(query_str)
