"""
提醒系统 - 主入口
"""
import sys
import os

# 将项目根目录加入 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import config as cfg
from app.models import ReminderDB
from app.tts_service import TTSService
from app.scheduler import ReminderScheduler
from app.web_app import create_web_app


def main():
    print("=" * 50)
    print("  提醒系统 v1.0")
    print("=" * 50)

    # 初始化数据库
    db = ReminderDB(cfg.DB_PATH)
    print(f"[DB] 数据库路径: {cfg.DB_PATH}")

    # 初始化 TTS
    tts = TTSService(cfg)
    print(f"[TTS] 引擎: {cfg.TTS_PROVIDER}, 语音: {cfg.TTS_VOICE}")

    # 初始化调度器
    scheduler = ReminderScheduler(db, tts, cfg)
    scheduler.start()

    # 启动 Web 服务
    app = create_web_app(db, scheduler, tts, cfg)
    print(f"[WEB] 启动于 http://{cfg.WEB_HOST}:{cfg.WEB_PORT}")
    print()
    app.run(
        host=cfg.WEB_HOST,
        port=cfg.WEB_PORT,
        debug=False,
        use_reloader=False
    )


if __name__ == "__main__":
    main()
