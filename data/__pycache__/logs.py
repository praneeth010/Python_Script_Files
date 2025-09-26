from kubernetes import client, config

# Load kubeconfig from specific path (Windows style)
kube_config_path = r"C:\Users\infyshine\.kube\config"
config.load_kube_config(config_file=kube_config_path)

# Create API client
v1 = client.CoreV1Api()

# Set namespace (or use 'default')
namespace = "dev"

# Optional: filter using labels (e.g., app=myapp)
label_selector = ""

# List all pods in the namespace
pods = v1.list_namespaced_pod(namespace=namespace, label_selector=label_selector)

print("📦 Found pods:\n")

for pod in pods.items:
    pod_name = pod.metadata.name
    node_name = pod.spec.node_name

    print(f"🔹 Pod: {pod_name} (Node: {node_name})")

    # Get logs from the pod (stdout logs)
    try:
        logs = v1.read_namespaced_pod_log(name=pod_name, namespace=namespace, tail_lines=1000)
        print(f"---- Logs (last 1000 lines) ----\n{logs}\n")
    except Exception as e:
        print(f"❌ Could not read logs for pod {pod_name}: {e}\n")
