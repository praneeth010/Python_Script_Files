from kubernetes import client, config
import sys

# Path to kubeconfig
kubeconfig_path = r'C:\Users\infyshine\.kube\config'

# Load the kubeconfig
config.load_kube_config(config_file=kubeconfig_path)

# Create Kubernetes API client
apps_v1 = client.AppsV1Api()

def scale_deployments(namespace, replicas):
    try:
        deployments = apps_v1.list_namespaced_deployment(namespace)
        if not deployments.items:
            print(f"No deployments found in namespace: {namespace}")
            return

        for deployment in deployments.items:
            name = deployment.metadata.name
            print(f"Scaling deployment: {name} to {replicas} replicas")
            body = {'spec': {'replicas': replicas}}
            apps_v1.patch_namespaced_deployment_scale(name=name, namespace=namespace, body=body)
        print(f"All deployments in namespace '{namespace}' scaled to {replicas} replicas.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scalingpods.py <namespace> <replica_count>")
        sys.exit(1)

    namespace = sys.argv[1]
    replica_count = int(sys.argv[2])
    scale_deployments(namespace, replica_count)
