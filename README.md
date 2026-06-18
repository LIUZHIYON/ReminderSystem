# 提醒系统 Reminder System

## 项目说明
从板子 192.168.55.22 同步的提醒系统项目。
定时读取 JSON 聊天记录，提取 reminder 消息，到点通过 TTS 语音播报。

## 目录结构
```
ReminderSystem/
├── run.py                  # 主入口
├── requirements.txt
├── app/
│   ├── config.py           # 配置
│   ├── models.py           # SQLite 数据库
│   ├── tts_service.py      # TTS 语音服务
│   ├── scheduler.py        # 定时调度器
│   ├── json_reader.py      # JSON 解析
│   ├── web_app.py          # Flask Web 管理面板
│   ├── templates/index.html
│   └── static/style.css
├── data/
│   └── chat_logs.json      # 示例聊天记录
└── scripts/
    └── dedup_reminders.py  # 去重脚本
```

## 部署
- 板子: 192.168.55.22
- 路径: /home/cat/reminder_system
- Web: http://192.168.55.22:5000
