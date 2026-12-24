"""Vẽ khung hình bằng Codex CLI (tài khoản ChatGPT). Đọc khung.json trong thư mục phim.

python ve.py <phim> <mã cảnh> [phiên bản] ["ghi chú sửa, tiếng Anh"]   ra khung/<mã>-v<phiên bản>.png
Vẽ cảnh chuẩn (ô "chuan") trước, xem đạt rồi mới vẽ các cảnh khác: chúng chép phòng, người, đồ vật từ khung chuẩn.
"""
import json, shutil, subprocess, sys, time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
if len(sys.argv) < 3: print(__doc__); sys.exit(2)
G = Path(sys.argv[1]).resolve(); n = sys.argv[2]; v = sys.argv[3] if len(sys.argv) > 3 else "1"; sua = sys.argv[4] if len(sys.argv) > 4 else ""
c = json.loads((G / "khung.json").read_text(encoding="utf-8")); kb = json.loads((G / "kich_ban.json").read_text(encoding="utf-8"))
if not kb.get("duyet", {}).get("loi"): print("DỪNG: chủ kênh chưa duyệt lời (duyet.loi trong kich_ban.json)"); sys.exit(1)
codex = shutil.which("codex.cmd") or shutil.which("codex")
if not codex: print("DỪNG: chưa cài Codex CLI. Có thể vẽ bằng công cụ khác rồi đặt ảnh vào khung/"); sys.exit(1)
thieu = [x for x in c["tham_chieu"] if not (G / x["file"]).exists()]
if thieu: print("DỪNG: thiếu ảnh tham chiếu", [x["file"] for x in thieu]); sys.exit(1)
ra = f"khung/{n}-v{v}.png"; chuan = f"khung/{c['chuan']}-chuan.png"; (G / "khung").mkdir(exist_ok=True)
ref = "; ".join(f"{x['file']} ({x['la']})" for x in c["tham_chieu"])
if n != c["chuan"]:
    if not (G / chuan).exists(): print(f"DỪNG: chưa có khung chuẩn {chuan}. Vẽ cảnh {c['chuan']}, chọn bản đạt rồi chép thành tên đó"); sys.exit(1)
    ref += f"; {chuan} (master frame: copy the same room, person, clothes, objects and light)"
p = f"Use your built-in image generation tool with these reference images in this folder; open them first: {ref}. Make ONE image.\n{c['chung']}\nSHOT: {c['canh'][n]}\n{sua}\nSave it as {ra} in this folder. Do not draw it with code, do not create other files. Reply DONE."
t = time.time(); log = G / f"khung/log-{n}-v{v}.txt"
with open(log, "w", encoding="utf-8") as f:
    try: subprocess.run([codex, "exec", "--skip-git-repo-check", "-C", str(G), "--sandbox", "workspace-write", "-"], input=p, text=True, encoding="utf-8", stdout=f, stderr=subprocess.STDOUT, timeout=600)
    except subprocess.TimeoutExpired: print("Codex quá 10 phút không trả ảnh, đã dừng", file=f)
ok = (G / ra).exists(); chu = log.read_text(encoding="utf-8", errors="replace")
if not ok and "usage limit" in chu: print("DỪNG: tài khoản ChatGPT hết lượt Codex.", next(d for d in reversed(chu.splitlines()) if "usage limit" in d)[-160:]); sys.exit(1)
print(n, "xong" if ok else "LỖI", f"{time.time() - t:.0f} giây", ra if ok else chu[-600:]); sys.exit(0 if ok else 1)
