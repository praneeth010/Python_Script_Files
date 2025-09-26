import subprocess
import os
import datetime
import yagmail
import time

# Environment setup
mongo_host = "localhost"
mongo_port = "27017"
mongo_export_dir = "D:\\backup\\qa\\Mongo-qa"

mysql_user = "root"
mysql_password = "root"
mysql_host = "localhost"
mysql_databases = {
    "3307": "commondata",
    "3308": "users",
    "3309": "timesheets",
    "3310": "leaves",
    "3311": "organizations",
    "3312": "expenses",
    "3313": "projects",
    "3314": "appowner",
    "3315": "appraisals",
    "3330": "payroll"
}
export_dir = "D:\\backup\\qa"
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

# Backup folders
mysql_backup_folder = os.path.join(export_dir, f"MYSQL-BACKUP-QA_{timestamp}")
mongo_backup_folder = os.path.join(mongo_export_dir, f"MONGO-BACKUP-QA_{timestamp}")
os.makedirs(mysql_backup_folder, exist_ok=True)
os.makedirs(mongo_backup_folder, exist_ok=True)

# Port forwarding
print("⏳ Starting port forwarding...")
portforward_procs = []
try:
    # MongoDB
    mongo_pf = subprocess.Popen(
        ["kubectl", "port-forward", "service/mongodb-aggregations-service", "27017:27017", "-n", "qa"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    portforward_procs.append(mongo_pf)

    # MySQL
    for port in mysql_databases.keys():
        pf = subprocess.Popen(
            ["kubectl", "port-forward", "service/mysql-qa-service", f"{port}:3306", "-n", "qa"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE
        )
        portforward_procs.append(pf)

    time.sleep(15)  # Wait for port-forward to stabilize

    # MySQL Backup
    print("💾 Backing up MySQL databases...")
    for port, db in mysql_databases.items():
        sql_file = os.path.join(mysql_backup_folder, f"{db}-qa.sql")
        dump_cmd = [
            "C:\\Program Files\\MySQL\\MySQL Server 8.0\\bin\\mysqldump",
            f"-u{mysql_user}", f"-p{mysql_password}", "-h", mysql_host, "-P", port, db
        ]
        with open(sql_file, "w") as outfile:
            subprocess.run(dump_cmd, stdout=outfile, check=True)

    # MongoDB Backup
    print("💾 Backing up MongoDB...")
    mongo_dump_cmd = [
        "C:\\Program Files\\MongoDB\\Server\\7.0\\bin\\mongodump",
        "-h", f"{mongo_host}:{mongo_port}",
        "--out", mongo_backup_folder
    ]
    subprocess.run(mongo_dump_cmd, check=True)

    # Email Success
    print("📧 Sending success email...")
    yag = yagmail.SMTP(user="ratnalapraneeth@gmail.com", password="bebv qesm dyir qoec")
    yag.send(
        to="ratnalapraneeth@gmail.com",
        subject="✅ QA Database Backup Successfully",
        contents=[
            "Hello Team,\n\nThe QA database and MongoDB & MySQL backup completed successfully.\n",
            f"Timestamp: {datetime.datetime.now()}"
        ]
    )

except Exception as e:
    print(f"❌ Backup failed: {e}")
    yag = yagmail.SMTP(user="ratnalapraneeth@gmail.com", password="bebv qesm dyir qoec")
    yag.send(
        to="ratnalapraneeth@gmail.com",
        subject="❌ QA Database Backup Failed",
        contents=[
            "Hello Team,\n\nThe QA database and MongoDB & MySQL backup failed.\n",
            f"Error: {e}\n",
            f"Timestamp: {datetime.datetime.now()}"
        ]
    )

finally:
    print("🧹 Cleaning up port forwarding...")
    for proc in portforward_procs:
        proc.terminate()
    time.sleep(5)
    os.system("taskkill /F /IM kubectl.exe")
