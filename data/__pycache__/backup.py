import subprocess
import os
import time
from datetime import datetime

# === Configuration ===
KUBECONFIG = r"C:\Users\infyshine\.kube\config"
MONGO_DATABASE = 'aggregations'
MONGO_HOST = 'localhost'
MONGO_PORT = '27017'
EXPORT_DIR = r'D:\backup\dev\Mongo-dev'
MONGODUMP_PATH = r'C:\Program Files\MongoDB\Server\7.0\bin\mongodump.exe'
NAMESPACE = 'dev'
PORT_FORWARD_CMD = f'kubectl --kubeconfig="{KUBECONFIG}" port-forward service/mongodb-aggregations-service 27017:27017 -n {NAMESPACE}'
# ======================

# ✅ Step 1: Start port-forwarding (in background)
print("🔁 Starting port forwarding...")
port_forward_process = subprocess.Popen(
    f'start /B {PORT_FORWARD_CMD}',
    shell=True,
    creationflags=subprocess.CREATE_NEW_CONSOLE  # open in background
)

# Give some time to establish port-forwarding
time.sleep(5)

# ✅ Step 2: Create timestamped backup folder
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
backup_folder = os.path.join(EXPORT_DIR, f"MONGO-BACKUP-DEV_{timestamp}")

os.makedirs(backup_folder, exist_ok=True)
print(f"📁 Created backup folder: {backup_folder}")

# ✅ Step 3: Run mongodump
mongodump_command = f'"{MONGODUMP_PATH}" -h {MONGO_HOST}:{MONGO_PORT} --out "{backup_folder}"'
print(f"💾 Running mongodump: {mongodump_command}")

try:
    subprocess.run(mongodump_command, shell=True, check=True)
    print("✅ MongoDB backup completed.")
except subprocess.CalledProcessError as e:
    print(f"❌ Mongodump failed: {e}")
    exit(1)

# ✅ Done
print("🏁 Backup process finished.")
