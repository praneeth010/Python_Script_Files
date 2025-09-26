import os
import sys
import paramiko
from scp import SCPClient
from datetime import datetime

# ========== CONFIGURATION ==========
remote_ip = '192.168.88.38'
remote_user = 'infyshine'
remote_password = 'infy@123'
remote_base_folder = 'C:/mongo_backup'     # Remote folder root
backup_prefix = 'MONGO-BACKUP-DEV'         # Jenkins backup prefix
local_backup_root = r'E:\backup\dev\Mongo-dev'  # ✅ Updated path to match Jenkins
# ===================================

# Step 1: Ensure local path exists
if not os.path.exists(local_backup_root):
    print(f"❌ Local backup directory not found: {local_backup_root}")
    sys.exit(1)

# Step 2: Find latest MONGO-BACKUP-DEV_* folder
backup_dirs = [
    os.path.join(local_backup_root, d)
    for d in os.listdir(local_backup_root)
    if d.startswith(backup_prefix) and os.path.isdir(os.path.join(local_backup_root, d))
]

if not backup_dirs:
    print(f"❌ No backup folders found starting with '{backup_prefix}' in {local_backup_root}")
    print("ℹ️ Run Jenkins MongoDB backup pipeline first.")
    sys.exit(1)

latest_backup = max(backup_dirs, key=os.path.getmtime)
print(f"✅ Latest backup folder: {latest_backup}")

# Step 3: Prepare remote folder with timestamp
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
remote_target_folder = f"{remote_base_folder}/{backup_prefix}_{timestamp}"
print(f"📁 Remote folder to create: {remote_target_folder}")

# Step 4: SSH Connect
try:
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(hostname=remote_ip, username=remote_user, password=remote_password)
    ssh.exec_command(f'mkdir "{remote_target_folder}"')
    print("✅ Remote folder created.")
except Exception as e:
    print(f"❌ SSH error: {e}")
    sys.exit(1)

# Step 5: SCP transfer
try:
    print("📤 Transferring backup folder...")
    with SCPClient(ssh.get_transport()) as scp:
        scp.put(latest_backup, recursive=True, remote_path=remote_target_folder)
    print("✅ Backup transferred successfully.")
except Exception as e:
    print(f"❌ SCP error: {e}")
finally:
    ssh.close()
