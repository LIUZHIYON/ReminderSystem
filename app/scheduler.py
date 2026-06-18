"""
定时调度器 - 定时检查并触发提醒
"""
import threading
import time
import os
from datetime import datetime


class ReminderScheduler:
    def __init__(self, db, tts_service, config, json_file_path=None):
        self.db = db
        self.tts = tts_service
        self.config = config
        self.json_file_path = json_file_path or config.JSON_FILE_PATH
        self._running = False
        self._thread = None
        self._last_json_check = 0
        self._json_check_interval = 60  # JSON 文件读取间隔（秒）

    def _check_json_file(self):
        """定时读取 JSON 文件"""
        from .json_reader import parse_and_store

        if not os.path.exists(self.json_file_path):
            return

        now = time.time()
        if now - self._last_json_check < self._json_check_interval:
            return

        self._last_json_check = now
        try:
            count, msg = parse_and_store(self.db, self.json_file_path)
            if count > 0:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] JSON导入: {msg}")
        except Exception as e:
            print(f"[ERROR] JSON读取失败: {e}")

    def _check_reminders(self):
        """检查是否有到期的提醒"""
        reminders = self.db.get_pending_reminders()
        for reminder in reminders:
            try:
                content = reminder["content"]
                rid = reminder["id"]
                print(f"[{datetime.now().strftime('%H:%M:%S')}] 触发提醒 #{rid}: {content}")

                # TTS 播报
                success, result = self.tts.speak(content)
                if success:
                    self.db.update_reminder_status(rid, "triggered", audio_file=result)
                    self.db.log_tts(rid, content, "success", audio_file=result)
                    print(f"  -> TTS 成功: {result}")
                else:
                    self.db.update_reminder_status(rid, "failed")
                    self.db.log_tts(rid, content, "failed", audio_file=result)
                    print(f"  -> TTS 失败: {result}")

            except Exception as e:
                print(f"[ERROR] 处理提醒 #{reminder.get('id', '?')} 失败: {e}")

    def run_once(self):
        """运行一次检查（供外部调用）"""
        self._check_json_file()
        self._check_reminders()

    def _loop(self):
        """调度器主循环"""
        print(f"[SCHEDULER] 启动，间隔 {self.config.SCHEDULER_INTERVAL}s")
        while self._running:
            try:
                self.run_once()
            except Exception as e:
                print(f"[SCHEDULER ERROR] {e}")
            time.sleep(self.config.SCHEDULER_INTERVAL)

    def start(self):
        """启动调度器（后台线程）"""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        print("[SCHEDULER] 后台线程已启动")

    def stop(self):
        """停止调度器"""
        self._running = False
        print("[SCHEDULER] 已停止")
