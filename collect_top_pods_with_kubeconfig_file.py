import subprocess
import time
import os
import zipfile
from datetime import datetime

def main():
    # Ask user for inputs interactively
    namespace = input("Enter Kubernetes namespace (default: qa): ") or "qa"
    output_dir = input("Enter output directory (default: D:\\Grafan-logs\\top-pods): ") or r"D:\Grafan-logs\top-pods"
    interval = input("Enter interval in minutes (default: 15): ") or "15"
    duration = input("Enter duration in hours (default: 3): ") or "3"
    kubeconfig = input("Enter kubeconfig path (default: C:\\Users\\infyshine\\.kube\\config): ") or r"C:\Users\infyshine\.kube\config"

    # Convert to correct types
    interval = int(interval)
    duration = int(duration)

    # Ensure output directory exists
    os.makedirs(output_dir, exist_ok=True)

    # Number of iterations
    iterations = int((duration * 60) / interval)

    files_created = []
    for i in range(iterations):
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"top-pods-{timestamp}.txt"
        filepath = os.path.join(output_dir, filename)

        print(f"[{timestamp}] Collecting pod metrics in namespace '{namespace}'...")

        # Run kubectl top pods
        with open(filepath, "w") as f:
            subprocess.run(
                ["kubectl", "--kubeconfig", kubeconfig, "top", "pods", "-n", namespace],
                stdout=f,
                stderr=subprocess.STDOUT,
                text=True
            )

        files_created.append(filepath)

        # Wait for next iteration (skip after last run)
        if i < iterations - 1:
            time.sleep(interval * 60)

    # Create a zip archive
    zip_filename = os.path.join(
        output_dir, f"top-pods-logs-{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.zip"
    )
    with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file in files_created:
            zipf.write(file, os.path.basename(file))

    print(f"✅ Logs collected and saved to: {zip_filename}")


if __name__ == "__main__":
    main()
