from kubernetes import client, config, stream

# Load kubeconfig from a specific path
config.load_kube_config(config_file="C:\\Users\\infyshine\\.kube\\config")
v1 = client.CoreV1Api()

# Path to the log file inside the pod's container
log_file_path = "/app/logs/app.log"  # <-- Adjust based on your app

# Get all namespaces
namespaces = v1.list_namespace()
for ns in namespaces.items:
    namespace = ns.metadata.name
    print(f"\n🔍 Searching in namespace: {namespace}")

    # Get all pods in this namespace
    pods = v1.list_namespaced_pod(namespace=namespace)
    
    for pod in pods.items:
        pod_name = pod.metadata.name
        labels = pod.metadata.labels

        # Check if 'app' label is present
        if not labels or 'app' not in labels:
            continue

        app_label = labels['app']
        print(f"➡️ Found pod: {pod_name} (app={app_label})")

        # Read and print last 100 lines of pod logs
        try:
            logs = v1.read_namespaced_pod_log(
                name=pod_name, namespace=namespace, tail_lines=100
            )
            print(f"📄 Last 100 lines of logs for {pod_name}:\n{logs}")
        except Exception as e:
            print(f"❌ Could not read logs from pod {pod_name}: {e}")
            continue

        # Clear logs inside the container by truncating the log file
        try:
            container_name = pod.spec.containers[0].name  # assumes one container per pod
            exec_command = ['sh', '-c', f'> {log_file_path}']
            response = stream.stream(
                v1.connect_get_namespaced_pod_exec,
                name=pod_name,
                namespace=namespace,
                container=container_name,
                command=exec_command,
                stderr=True,
                stdin=False,
                stdout=True,
                tty=False
            )
            print(f"✅ Cleared log file '{log_file_path}' in pod: {pod_name}")
        except Exception as e:
            print(f"❌ Failed to clear logs in pod {pod_name}: {e}")
