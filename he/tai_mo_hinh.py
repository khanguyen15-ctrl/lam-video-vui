"""Tải mô hình giọng và máy nghe một lần vào he/mo-hinh, sau đó chạy không cần mạng."""
import os, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
os.environ["HF_HOME"] = str(Path(__file__).resolve().parent / "mo-hinh"); os.environ["HF_HUB_OFFLINE"] = "0"; os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
from korvatts import TTS
print("Tải giọng KorvaTTS…", flush=True); m = TTS(device="cpu"); w, d = m.synthesize("Xin chào.", voice="quynh_nhu", lang="vi", speed=1.0, seed=14)
for v in ("bao_kim", "thanh_phong", "ngoc_huyen", "khanh_vy"): m.synthesize("Chào.", voice=v, lang="vi", speed=1.0, seed=14)
print("Tải máy nghe Whisper medium (khoảng 1,5 GB)…", flush=True)
from faster_whisper import WhisperModel
WhisperModel("medium", device="cpu", compute_type="int8"); print("Xong", flush=True)
