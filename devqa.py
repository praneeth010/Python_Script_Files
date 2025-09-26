from kubernetes import client, config  # ✅ CORRECT
import yagmail
import datetime
from prettytable import PrettyTable

# Load kubeconfig from specific path
config.load_kube_config(config_file="C:/Users/infyshine/.kube/config")

v1 = client.CoreV1Api()
metrics_api = client.CustomObjectsApi()

namespaces = ["dev", "qa"]
tables_html = ""
report_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

for namespace in namespaces:
    pods = v1.list_namespaced_pod(namespace)
    table = PrettyTable()
    table.field_names = ["Pod Name", "Container", "CPU Usage", "Memory Usage"]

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

            containers = metrics['containers']
            for container in containers:
                cname = container['name']
                cpu = container['usage']['cpu']
                memory = container['usage']['memory']
                table.add_row([pod_name, cname, cpu, memory])
        except Exception as e:
            table.add_row([pod_name, "N/A", "N/A", f"Error: {str(e)}"])

    tables_html += f"<h2>Namespace: {namespace}</h2><pre>{table}</pre><br>"

# Compose HTML body
email_body = f"""
<h1>Kubernetes Application Performance Report</h1>
<p><strong>Generated at:</strong> {report_time}</p>
{tables_html}
"""

# Email config
receiver = "ratnalapraneeth@gmail.com"
sender = "ratnalapraneeth@gmail.com"
subject = "Kubernetes App Performance Report (dev/qa)"

# Send email with yagmail
yag = yagmail.SMTP(user=sender, password="bebv qesm dyir qoec")
yag.send(to=receiver, subject=subject, contents=email_body)

print("Performance report sent via email.")
