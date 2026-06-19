"""添加一个立即触发的提醒并查看结果"""
import paramiko

client = paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect('192.168.1.39', username='cat', password='temppwd', timeout=10)

# Add immediate reminder via web API
import urllib.request, json

data = json.dumps({
    "content": "测试语音播报，系统运行正常",
    "reminder_time": "2026-06-19 12:05:00"
}).encode()
req = urllib.request.Request(
    "http://192.168.1.39:5000/api/reminders",
    data=data,
    headers={"Content-Type": "application/json"},
    method="POST"
)
resp = urllib.request.urlopen(req, timeout=5)
print("添加提醒:", resp.read().decode())

# Wait for scheduler to catch it
import time
print("等待调度器检查...")
time.sleep(5)

# Check stats
resp = urllib.request.urlopen("http://192.168.1.39:5000/api/stats", timeout=5)
stats = json.loads(resp.read().decode())
print(f"\n统计: pending={stats['data']['pending']}, triggered={stats['data']['triggered']}, failed={stats['data']['failed']}")

# Check scheduler stats
resp = urllib.request.urlopen("http://192.168.1.39:5000/api/scheduler/stats", timeout=5)
sched = json.loads(resp.read().decode())
print(f"调度器: 已播报={sched['data']['reminders_triggered']}")

# Check recent tts logs
resp = urllib.request.urlopen("http://192.168.1.39:5000/api/tts-logs?limit=5", timeout=5)
logs = json.loads(resp.read().decode())
print(f"\n最近TTS日志({len(logs.get('data',[]))}条):")
for log in logs.get('data', []):
    print(f"  id={log['id']}, status={log['status']}, content={log['content'][:30]}...")

# Check app log
client.exec_command("tail -30 /home/cat/reminder_system/logs/app.log > /tmp/app_log_tail.txt 2>/dev/null; sleep 1")
stdin, stdout, stderr = client.exec_command("cat /tmp/app_log_tail.txt")
logs = stdout.read().decode('utf-8', errors='replace')
# Filter for TTS related lines
for line in logs.split('\n'):
    if any(kw in line for kw in ['TTS', '播报', '触发', '提醒', '成功', '失败', '错误', 'Error', 'SCHEDULER', 'ERROR']):
        print(f"  | {line.strip()}")

client.close()
