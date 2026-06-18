"""
提醒系统 - 配置
"""
import os

# 板子上的项目路径
BASE_DIR = "/home/cat/reminder_system"

# SQLite 数据库路径
DB_PATH = os.path.join(BASE_DIR, "data", "reminders.db")

# JSON 文件路径（定时读取的聊天记录）
JSON_FILE_PATH = os.path.join(BASE_DIR, "data", "chat_logs.json")

# Flask 服务端口
WEB_PORT = 5000
WEB_HOST = "0.0.0.0"

# TTS 配置
TTS_PROVIDER = "espeak"  # edge | espeak | api
TTS_API_URL = "http://localhost:9880/tts"  # 如果使用外部 TTS API
TTS_VOICE = "zh"  # edge-tts 中文女声

# 调度器间隔（秒）
SCHEDULER_INTERVAL = 30

# 音频播放设备
AUDIO_DEVICE = "default"  # 使用 aplay 或 pulseaudio
