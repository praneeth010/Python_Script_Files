from kubernetes import client, config
import yagmail
import datetime
from prettytable import PrettyTable

# Load kubeconfig from file
config.load_kube_config(config_file="C:/Users/infyshine/.kube/config")

# Initialize clients
v1 = client.CoreV1Api()
metrics_api = client.CustomObjectsApi()

# Get all namespaces
namespaces = [ns.metadata.name for ns in v1.list_namespace().items]

# Initialize variables
tables_html = ""
report_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Collect metrics per namespace
for namespace in namespaces:
    try:
        pods = v1.list_namespaced_pod(namespace)
        if not pods.items:
            continue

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

                for container in metrics['containers']:
                    cname = container['name']
                    cpu = container['usage']['cpu']
                    memory = container['usage']['memory']
                    table.add_row([pod_name, cname, cpu, memory])

            except Exception as e:
                table.add_row([pod_name, "N/A", "N/A", f"Error: {str(e)}"])

        tables_html += f"<h2>Namespace: {namespace}</h2><pre>{table}</pre><br>"

    except Exception as e:
        tables_html += f"<h2>Namespace: {namespace}</h2><pre>Error: {str(e)}</pre><br>"

# Prepare HTML email content
email_body = f"""
<h1>Kubernetes Cluster Performance Report</h1>
<p><strong>Generated at:</strong> {report_time}</p>
{tables_html}
"""

# Email configuration
receiver = "ratnalapraneeth@gmail.com"
sender = "ratnalapraneeth@gmail.com"
subject = "Kubernetes Performance Report (All Namespaces)"

# Send email
yag = yagmail.SMTP(user=sender, password="bebv qesm dyir qoec")
yag.send(to=receiver, subject=subject, contents=email_body)

print("Performance report sent successfully.")
