"""快速部署前端修复到板子"""
import paramiko, time, os, json, urllib.request

BOARD_IP = "192.168.1.39"
BOARD_USER = "cat"
BOARD_PASS = "temppwd"
REMOTE_DIR = "/home/cat/reminder_system"
LOCAL_DIR = r"E:\LuBanCat\ReminderSystem"

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(BOARD_IP, username=BOARD_USER, password=BOARD_PASS, timeout=10)
sftp = client.open_sftp()

for f in ["app/templates/index.html", "app/static/style.css"]:
    local = os.path.join(LOCAL_DIR, f)
    remote = os.path.join(REMOTE_DIR, f).replace("\\", "/")
    sftp.put(local, remote)
    print("Uploaded", f)
sftp.close()

client.exec_command("pkill -f 'python.*run.py' 2>/dev/null; sleep 1")
client.exec_command("cd " + REMOTE_DIR + " && nohup python3 run.py > logs/app.log 2>&1 &")
time.sleep(2)

resp = urllib.request.urlopen("http://" + BOARD_IP + ":5000/api/stats", timeout=5)
d = json.loads(resp.read())
print("Service OK -", d["data"]["total_reminders"], "reminders")

# Test delete API
req = urllib.request.Request("http://" + BOARD_IP + ":5000/api/reminders/999", method="DELETE")
resp = urllib.request.urlopen(req, timeout=5)
print("Delete API:", resp.read().decode())

client.close()
print("Done!")
