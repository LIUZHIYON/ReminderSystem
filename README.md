# 🐱 提醒系统 Reminder System

## 项目说明
定时提醒 + 语音播报系统，运行在 RK3576 板子上。

### 功能
- 📝 **添加提醒**：通过 Web 面板手动添加，或从 JSON 聊天记录自动导入
- 🔊 **TTS 语音播报**：到期自动转语音播报（edge-tts 中文女声）
- 🖥️ **Web 管理面板**：查看/添加/编辑/删除/测试提醒
- 🔄 **自动调度**：后台线程每 30 秒检查到期提醒
- 📊 **运行日志**：记录 TTS 播报历史

## 目录结构
```
ReminderSystem/
├── run.py                  # 主入口
├── requirements.txt        # Python 依赖
├── app/
│   ├── config.py           # 配置（IP、端口、TTS 引擎等）
│   ├── models.py           # SQLite 数据库模型
│   ├── tts_service.py      # TTS 语音服务（edge-tts/espeak）
│   ├── scheduler.py        # 定时调度器
│   ├── json_reader.py      # JSON 聊天记录解析
│   ├── web_app.py          # Flask Web API
│   ├── templates/index.html
│   └── static/style.css
├── data/
│   ├── chat_logs.json      # 示例聊天记录
│   └── reminders.db        # SQLite 数据库（自动生成）
├── audio/                   # TTS 生成的音频文件
├── logs/                    # 运行日志
└── scripts/
    ├── deploy.sh            # 部署脚本
    └── dedup_reminders.py   # 去重脚本
```

## 🚀 快速部署

### 1. 板子上安装依赖
```bash
# 连接板子
ssh cat@192.168.1.39
# 输入密码: temppwd

# 安装系统依赖（音频播放 + Python）
sudo apt update
sudo apt install -y alsa-utils ffmpeg python3-pip

# 安装 Python 包
pip3 install flask flask-cors edge-tts
```

### 2. 同步代码到板子
```bash
bash scripts/deploy.sh
```

### 3. 访问 Web 面板
浏览器打开: http://192.168.1.39:5000

## 🎯 使用说明

### 添加提醒（Web 面板）
1. 打开 http://192.168.1.39:5000
2. 在「添加提醒」表单输入内容和时间
3. 点击「添加提醒」
4. 到时间自动语音播报 🔊

### 从 JSON 导入
将聊天记录导出为 `data/chat_logs.json` 格式，
点击界面上的「导入 JSON」按钮即可自动解析 reminder。

### 测试音频
- 点击 Web 面板的「🔧 诊断」查看音频设备状态
- 对某条提醒点击 🔊 在板子上播报测试

## ⚙️ 配置
编辑 `app/config.py`：
| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| TTS_PROVIDER | TTS 引擎（edge/espeak/api） | edge |
| TTS_VOICE | 语音角色 | zh-CN-XiaoxiaoNeural |
| SCHEDULER_INTERVAL | 调度检查间隔（秒） | 30 |
| WEB_PORT | Web 服务端口 | 5000 |
| AUDIO_DEVICE | 音频播放设备 | default |

## 部署
- 板子: 192.168.1.39
- 路径: /home/cat/reminder_system
- Web: http://192.168.1.39:5000
- 账号: cat / temppwd
