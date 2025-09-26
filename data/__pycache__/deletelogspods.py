from kubernetes import client, config, stream

# Load kubeconfig from specific path
config.load_kube_config(config_file="C:\\Users\\infyshine\\.kube\\config")
v1 = client.CoreV1Api()

# Configurable values
log_file_path = "/app/logs/app.log"  # <-- Update to actual log path inside container
target_label_key = "app"             # Label to identify your application pods

# Get all namespaces
namespaces = v1.list_namespace()

for ns in namespaces.items:
    namespace = ns.metadata.name
    print(f"\n🔍 Searching in namespace: {namespace}")

    # Get all pods in the namespace
    pods = v1.list_namespaced_pod(namespace=namespace)

    for pod in pods.items:
        pod_name = pod.metadata.name
        labels = pod.metadata.labels or {}

        # Filter only pods with the target label
        if target_label_key not in labels:
            continue

        app_label = labels[target_label_key]
        print(f"➡️ Found pod: {pod_name} (app={app_label})")

        # Step 1: Read logs (stdout)
        try:
            logs = v1.read_namespaced_pod_log(name=pod_name, namespace=namespace, tail_lines=50)
            print(f"📄 Last 50 log lines for {pod_name}:\n{logs}")
        except Exception as e:
            print(f"❌ Could not read logs from {pod_name}: {e}")

        # Step 2: Try to delete logs inside the container (truncate the file)
        container_name = pod.spec.containers[0].name

        # Check if log file exists before trying to delete
        check_file_cmd = ['sh', '-c', f'test -f {log_file_path} && echo "exists" || echo "missing"']
        try:
            file_check_output = stream.stream(
                v1.connect_get_namespaced_pod_exec,
                name=pod_name,
                namespace=namespace,
                container=container_name,
                command=check_file_cmd,
                stderr=True,
                stdin=False,
                stdout=True,
                tty=False
            )
            if "exists" in file_check_output:
                # Truncate the log file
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
                print(f"✅ Log file '{log_file_path}' deleted (truncated) in pod '{pod_name}'")
            else:
                print(f"⚠️ Log file '{log_file_path}' not found in pod '{pod_name}'")

        except Exception as e:
            print(f"❌ Error while trying to delete logs in {pod_name}: {e}")
