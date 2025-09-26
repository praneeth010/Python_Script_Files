from devqa import client, config
import yagmail
import datetime
from tabulate import tabulate

# Load kubeconfig (from default path: C:\Users\infyshine\.kube\config)
config.load_kube_config()

# API Clients
v1 = client.CoreV1Api()
metrics_api = client.CustomObjectsApi()

# Change namespace here (e.g., 'dev')
namespace = "dev"

# Get all pods in the namespace
pods = v1.list_namespaced_pod(namespace)

table_data = []
headers = ["Pod Name", "Container", "CPU Usage", "Memory Usage"]

for pod in pods.items:
    pod_name = pod.metadata.name
    try:
        metrics = metrics_api.get_namespaced_custom_object(
            group="metrics.k8s.io",
            version="v1beta1",
            namespace=namespace,
            plural="pods",
            name=pod_name
        )
        for container in metrics['containers']:
            table_data.append([
                pod_name,
                container['name'],
                container['usage']['cpu'],
                container['usage']['memory']
            ])
    except Exception as e:
        table_data.append([pod_name, "-", "ERROR", str(e)])

# Format table using tabulate
report_table = tabulate(table_data, headers=headers, tablefmt="grid")
timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

email_body = f"""\
Kubernetes Application Performance Report - {timestamp}

Namespace: {namespace}

{report_table}
"""

# Email settings
receiver = "ratnalapraneeth@gmail.com"
sender = "ratnalapraneeth@gmail.com"
subject = "Kubernetes App Performance Report"

# Send email using yagmail
yag = yagmail.SMTP(user=sender, password="bebv qesm dyir qoec")
yag.send(to=receiver, subject=subject, contents=email_body)

print("✅ Performance report sent via email.")
