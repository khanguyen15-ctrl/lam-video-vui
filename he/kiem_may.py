"""Khám máy: thiếu gì, sửa thế nào. python kiem_may.py. Mã thoát 0 khi phần bắt buộc đủ."""
import importlib.metadata as im, os, shutil, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); G = Path(__file__).resolve().parent; hong = 0


def chay(*a):
    try: r = subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60, stdin=subprocess.DEVNULL); return r.returncode, r.stdout + r.stderr
    except Exception as e: return 1, str(e)


def bao(ok, ten, sua, bat_buoc=True):
    global hong
    print("ĐỦ  " if ok else "THIẾU" if bat_buoc else "CHƯA ", ten, "" if ok else "→ " + sua); hong += bat_buoc and not ok


print("== Bắt buộc để dựng video")
bao(sys.version_info[:2] == (3, 12), f"Python {sys.version.split()[0]}", "cài Python 3.12 rồi chạy lại cai_dat.ps1")
loc = chay("ffmpeg", "-hide_banner", "-filters")[1]; ma = chay("ffmpeg", "-hide_banner", "-encoders")[1]
bao(bool(shutil.which("ffmpeg") and shutil.which("ffprobe")), "ffmpeg, ffprobe", "winget install Gyan.FFmpeg, rồi mở lại cửa sổ")
for x in ("rubberband", "loudnorm", "minterpolate"): bao(f" {x} " in loc, f"ffmpeg có bộ lọc {x}", "cài bản đầy đủ: winget install Gyan.FFmpeg")
bao("libx264" in ma, "ffmpeg ghi được H.264", "cài bản đầy đủ: winget install Gyan.FFmpeg")
for d in (G / "yeu_cau.txt").read_text(encoding="utf-8").split():
    t, v = d.split("==")
    try: co = im.version(t)
    except im.PackageNotFoundError: co = None
    bao(co == v, f"thư viện {t} {co or ''}", f"cần bản {v}: chạy lại cai_dat.ps1")
hub = G / "mo-hinh" / "hub"
bao(any(hub.glob("models--*KorvaTTS*/snapshots/*/*")), "mô hình giọng KorvaTTS", "chạy tai_mo_hinh.py")
bao(any(hub.glob("models--*whisper-medium*/snapshots/*/model.bin")), "máy nghe Whisper medium", "chạy tai_mo_hinh.py")
bao((G / "nhan-vat/nguoi-dan-thu/chan-dung.png").exists(), "ảnh người dẫn Thu", "chép lại từ gói")
bao(shutil.disk_usage(G).free > 10e9, f"còn trống {shutil.disk_usage(G).free / 1e9:.0f} GB", "cần ít nhất 10 GB")
nha = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
for x in ("skills/tim-san-pham/SKILL.md", "skills/lam-video-vui/SKILL.md", "skills/viet-kich-ban-vui/SKILL.md", "skills/humanizer/SKILL.md", "skills/last30days/SKILL.md", "agents/art-director.md"): bao((nha / x).exists(), f"Claude: {x}", "chạy lại cai_dat.ps1")
print("\n== Cần để làm hình mới (chủ kênh tự đăng nhập)")
c = shutil.which("codex.cmd") or shutil.which("codex"); bao(bool(c), "Codex CLI (vẽ khung hình)", "npm install -g @openai/codex", False)
if c: r = chay(c, "login", "status"); bao(r[0] == 0 and "not logged" not in r[1].lower(), "Codex đã đăng nhập ChatGPT", "chủ kênh tự chạy: codex login", False)
bao(any(Path(x).exists() for x in (os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"), os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"), os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"))), "Google Chrome", "winget install Google.Chrome", False)
import san_pham
bao(bool(san_pham.doc_khoa()), "khóa ScrapeCreators (xem video TikTok cùng loại)", "chủ kênh tự chạy: dat_khoa.ps1 trong thư mục gói", False)
print("Máy không tự kiểm được: tiện ích Claude in Chrome đã kết nối chưa, Google Flow đã đăng nhập và còn tín dụng chưa. Claude kiểm bằng cách mở Flow.")
print("\nKẾT QUẢ:", "đủ phần bắt buộc" if not hong else f"còn thiếu {hong} mục bắt buộc"); sys.exit(bool(hong))
