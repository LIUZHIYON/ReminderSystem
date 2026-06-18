"""
TTS 服务 - 文字转语音
"""
import subprocess
import os
import tempfile
import time
import json
import urllib.request


class TTSService:
    def __init__(self, config):
        self.config = config
        # 音频输出目录
        self.audio_dir = os.path.join(config.BASE_DIR, "audio")
        os.makedirs(self.audio_dir, exist_ok=True)

    def _play_wav(self, wav_path):
        """播放 WAV 文件"""
        # 尝试多种播放方式
        players = [
            ["aplay", wav_path],
            ["play", wav_path],
            ["paplay", wav_path],
            ["ffplay", "-nodisp", "-autoexit", wav_path],
        ]
        for cmd in players:
            try:
                subprocess.run(cmd, capture_output=True, timeout=30)
                return True
            except (FileNotFoundError, subprocess.TimeoutExpired):
                continue
        return False

    def speak_edge(self, text):
        """使用 edge-tts 生成并播放语音"""
        timestamp = int(time.time())
        filename = f"reminder_{timestamp}.mp3"
        filepath = os.path.join(self.audio_dir, filename)

        try:
            result = subprocess.run(
                ["edge-tts", "--voice", self.config.TTS_VOICE,
                 "--text", text, "--write-media", filepath],
                capture_output=True, timeout=60
            )
            if result.returncode != 0:
                return False, result.stderr.decode()

            # 播放
            self._play_audio(filepath)
            return True, filepath
        except FileNotFoundError:
            return False, "edge-tts 未安装"
        except Exception as e:
            return False, str(e)

    def _play_audio(self, filepath):
        """播放音频文件"""
        ext = os.path.splitext(filepath)[1].lower()
        if ext == ".wav":
            self._play_wav(filepath)
        elif ext == ".mp3":
            # 用 ffplay 或 sox 播放 mp3
            players = [
                ["ffplay", "-nodisp", "-autoexit", filepath],
                ["play", filepath],
            ]
            for cmd in players:
                try:
                    subprocess.run(cmd, capture_output=True, timeout=60)
                    return
                except (FileNotFoundError, subprocess.TimeoutExpired):
                    continue
        return

    def speak_espeak(self, text):
        """使用 espeak-ng 生成并播放语音"""
        timestamp = int(time.time())
        filename = f"reminder_{timestamp}.wav"
        filepath = os.path.join(self.audio_dir, filename)

        try:
            # 先用 espeak-ng 生成 wav
            result = subprocess.run(
                ["espeak-ng", "-v", "zh", "-w", filepath, text],
                capture_output=True, timeout=30
            )
            if result.returncode != 0:
                return False, result.stderr.decode()

            # 播放
            self._play_wav(filepath)
            return True, filepath
        except FileNotFoundError:
            return False, "espeak-ng 未安装"
        except Exception as e:
            return False, str(e)

    def speak_api(self, text):
        """调用外部的 TTS HTTP API"""
        try:
            data = json.dumps({"text": text, "voice": self.config.TTS_VOICE}).encode()
            req = urllib.request.Request(
                self.config.TTS_API_URL,
                data=data,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                audio_data = resp.read()

            timestamp = int(time.time())
            filename = f"reminder_{timestamp}.wav"
            filepath = os.path.join(self.audio_dir, filename)
            with open(filepath, "wb") as f:
                f.write(audio_data)

            self._play_wav(filepath)
            return True, filepath
        except Exception as e:
            return False, str(e)

    def speak(self, text):
        """统一入口：根据配置选择 TTS 方式"""
        provider = self.config.TTS_PROVIDER

        if provider == "edge":
            return self.speak_edge(text)
        elif provider == "espeak":
            return self.speak_espeak(text)
        elif provider == "api":
            return self.speak_api(text)
        else:
            return False, f"未知 TTS provider: {provider}"

    def generate_audio_file(self, text):
        """生成音频文件并返回文件路径（不播放，供Web下载用）"""
        timestamp = int(time.time() * 1000)
        filename = f"tts_{timestamp}.wav"
        filepath = os.path.join(self.audio_dir, filename)

        try:
            result = subprocess.run(
                ["espeak-ng", "-v", "zh", "-w", filepath, text],
                capture_output=True, timeout=30
            )
            if result.returncode != 0:
                return None, result.stderr.decode()
            return filepath, None
        except FileNotFoundError:
            return None, "espeak-ng 未安装"
        except Exception as e:
            return None, str(e)

    def speak_blocking(self, text):
        """阻塞式 TTS（等待播放完成）"""
        return self.speak(text)
