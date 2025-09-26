from kubernetes import client, config
import sys

# Load kubeconfig
config.load_kube_config(config_file="C:\\Users\\infyshine\\.kube\\config")

# Kubernetes API client
apps_v1 = client.AppsV1Api()

def scale_deployments(namespace, replicas):
    try:
        deployments = apps_v1.list_namespaced_deployment(namespace=namespace)
        if not deployments.items:
            print(f"No deployments found in namespace '{namespace}'")
            return

        for deployment in deployments.items:
            name = deployment.metadata.name
            current_replicas = deployment.spec.replicas
            if current_replicas == replicas:
                print(f"Deployment '{name}' already has {replicas} replicas.")
                continue

            print(f"Scaling deployment '{name}' from {current_replicas} to {replicas} replicas.")
            apps_v1.patch_namespaced_deployment_scale(
                name=name,
                namespace=namespace,
                body={"spec": {"replicas": replicas}}
            )

        print(f"\n✅ All deployments in '{namespace}' scaled to {replicas} replicas.")
    except client.exceptions.ApiException as e:
        print(f"❌ Kubernetes API error: {e.reason}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scale.py <namespace> <replica_count>")
        sys.exit(1)

    namespace = sys.argv[1]
    try:
        replica_count = int(sys.argv[2])
    except ValueError:
        print("Replica count must be an integer.")
        sys.exit(1)

    scale_deployments(namespace, replica_count)
