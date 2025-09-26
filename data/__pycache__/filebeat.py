import os
import glob

LOG_DIR = "/var/log/containers"

def delete_logs():
    print(f"🔍 Looking for log files in {LOG_DIR}...")
    log_files = glob.glob(f"{LOG_DIR}/*.log")

    if not log_files:
        print("❌ No log files found.")
        return

    for log_file in log_files:
        try:
            with open(log_file, 'w'):
                pass
            print(f"✅ Cleared: {log_file}")
        except Exception as e:
            print(f"❌ Failed to clear {log_file}: {e}")

if __name__ == "__main__":
    delete_logs()
