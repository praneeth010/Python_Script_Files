from kubernetes import client, config
import yagmail
import datetime
from prettytable import PrettyTable
import pdfkit
import os

# --- CONFIGURE THESE VALUES ---
KUBECONFIG_PATH = "C:/Users/infyshine/.kube/config"
WKHTMLTOPDF_PATH = r"C:/Program Files/wkhtmltopdf/bin/wkhtmltopdf.exe"
SENDER_EMAIL = "ratnalapraneeth@gmail.com"
APP_PASSWORD = "ussf ubhk zqls rvyl"  # Use Google App Password here
RECEIVER_EMAIL = "ratnalapraneeth@gmail.com"
# ------------------------------

# Load kubeconfig
config.load_kube_config(config_file=KUBECONFIG_PATH)
v1 = client.CoreV1Api()
metrics_api = client.CustomObjectsApi()

# Get all namespaces
namespaces = [ns.metadata.name for ns in v1.list_namespace().items]

# HTML report generation
tables_html = ""
report_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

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

# Final HTML content
email_body = f"""
<h1>Kubernetes Cluster Performance Report</h1>
<p><strong>Generated at:</strong> {report_time}</p>
{tables_html}
"""

# Generate PDF
pdf_file_path = "k8s_performance_report.pdf"
pdfkit_config = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)
pdfkit.from_string(email_body, pdf_file_path, configuration=pdfkit_config)

# Send Email with PDF
yag = yagmail.SMTP(user=SENDER_EMAIL, password=APP_PASSWORD)
yag.send(
    to=RECEIVER_EMAIL,
    subject="Kubernetes Performance Report (All Namespaces)",
    contents=[
        "Please find attached the latest Kubernetes cluster performance report.",
        pdf_file_path
    ]
)

print("✅ Kubernetes performance report PDF sent successfully.")
