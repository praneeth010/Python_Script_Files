from kubernetes import client, config
import sys

# Load kubeconfig
config.load_kube_config(config_file="C:\\Users\\infyshine\\.kube\\config")

apps_v1 = client.AppsV1Api()

def scale_resources(namespace, replicas):
    try:
        print(f"\n🔍 Scaling Deployments in namespace '{namespace}'...")
        deployments = apps_v1.list_namespaced_deployment(namespace=namespace)
        for d in deployments.items:
            name = d.metadata.name
            current = d.spec.replicas
            if current != replicas:
                print(f"📦 Scaling Deployment '{name}' from {current} ➜ {replicas}")
                apps_v1.patch_namespaced_deployment_scale(name, namespace, {"spec": {"replicas": replicas}})
            else:
                print(f"✔️ Deployment '{name}' already has {replicas} replicas.")

        print(f"\n🔍 Scaling StatefulSets in namespace '{namespace}'...")
        statefulsets = apps_v1.list_namespaced_stateful_set(namespace=namespace)
        for s in statefulsets.items:
            name = s.metadata.name
            current = s.spec.replicas
            if current != replicas:
                print(f"📦 Scaling StatefulSet '{name}' from {current} ➜ {replicas}")
                apps_v1.patch_namespaced_stateful_set_scale(name, namespace, {"spec": {"replicas": replicas}})
            else:
                print(f"✔️ StatefulSet '{name}' already has {replicas} replicas.")

        print(f"\n⛔ Skipping DaemonSets — replicas are managed automatically by Kubernetes.")
        
        print(f"\n✅ Done: All scalable resources in '{namespace}' set to {replicas} replicas.")

    except client.exceptions.ApiException as e:
        print(f"❌ Kubernetes API error: {e.reason}")
    except Exception as e:
        print(f"❌ General error: {str(e)}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python scale.py <namespace> <replica_count>")
        sys.exit(1)

    namespace = sys.argv[1]
    try:
        replicas = int(sys.argv[2])
    except ValueError:
        print("Replica count must be an integer.")
        sys.exit(1)

    scale_resources(namespace, replicas)
