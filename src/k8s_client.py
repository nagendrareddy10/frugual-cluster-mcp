from kubernetes import client, config
from typing import Dict, Any, List, Optional
import os

class K8sClient:
    def __init__(self, kubeconfig_path: Optional[str] = None):
        try:
            if kubeconfig_path:
                config.load_kube_config(config_file=kubeconfig_path)
            elif os.getenv("KUBERNETES_SERVICE_HOST"):
                config.load_incluster_config()
            else:
                config.load_kube_config()
            
            self.v1 = client.CoreV1Api()
            self.apps_v1 = client.AppsV1Api()
        except Exception as e:
            print(f"Error loading kubeconfig: {e}")
            self.v1 = None
            self.apps_v1 = None

    def list_pods(self, namespace: str = "default") -> List[Dict[str, Any]]:
        """
        List pods in a namespace with basic details.
        """
        if not self.v1:
            return [{"error": "Kubernetes client not initialized"}]
        
        try:
            pods = self.v1.list_namespaced_pod(namespace)
            result = []
            for pod in pods.items:
                result.append({
                    "name": pod.metadata.name,
                    "namespace": pod.metadata.namespace,
                    "status": pod.status.phase,
                    "ip": pod.status.pod_ip,
                    "node": pod.spec.node_name
                })
            return result
        except Exception as e:
            return [{"error": str(e)}]

    def get_pod_details(self, name: str, namespace: str = "default") -> Dict[str, Any]:
        """
        Get detailed information about a specific pod.
        """
        if not self.v1:
            return {"error": "Kubernetes client not initialized"}

        try:
            pod = self.v1.read_namespaced_pod(name, namespace)
            containers = []
            for c in pod.spec.containers:
                resources = c.resources.to_dict() if c.resources else {}
                containers.append({
                    "name": c.name,
                    "image": c.image,
                    "resources": resources
                })
            
            return {
                "name": pod.metadata.name,
                "namespace": pod.metadata.namespace,
                "status": pod.status.phase,
                "start_time": str(pod.status.start_time),
                "containers": containers
            }
        except Exception as e:
            return {"error": str(e)}
