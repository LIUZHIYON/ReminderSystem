"""快速部署修复后的文件到板子"""
import paramiko, time, os

PASS = "temppwd"
client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('192.168.1.39', username='cat', password=PASS, timeout=10)
sftp = client.open_sftp()

local_base = r'E:\LuBanCat\ReminderSystem'
files = [
    'app/tts_service.py',
    'app/web_app.py',
    'app/templates/index.html',
    'app/static/style.css',
]
for f in files:
    local = os.path.join(local_base, f)
    remote = f'/home/cat/reminder_system/{f}'
    sftp.put(local, remote)
    print(f'Uploaded {f}')

sftp.close()
print('Restarting service...')
client.exec_command('pkill -f "python.*run.py" 2>/dev/null; sleep 1')
client.exec_command('cd /home/cat/reminder_system && nohup python3 run.py > logs/app.log 2>&1 &')
time.sleep(2)

import urllib.request
try:
    resp = urllib.request.urlopen("http://192.168.1.39:5000/api/stats", timeout=5)
    import json
    data = json.loads(resp.read().decode())
    print(f'Service OK - {data["data"]["total_reminders"]} reminders')
except Exception as e:
    print(f'Service check failed: {e}')

client.close()
