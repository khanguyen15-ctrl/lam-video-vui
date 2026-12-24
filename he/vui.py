"""Máy dựng video vui. Mọi lệnh nhận thư mục phim (chứa kich_ban.json).

python vui.py moi <thư mục>            tạo phim mới từ mẫu trống
python vui.py kiem <phim>              kiểm kịch bản: link affiliate, số tiếng, cụm cấm, độ dài. Mã thoát 1 nếu có lỗi
python vui.py giong <phim> [câu…]      đọc giọng câu mới/vừa đổi, máy nghe lại, ghi giờ từng tiếng
python vui.py lich <phim>              in lịch cảnh theo giọng thật
python vui.py nghe-thu <phim>          ra nghe-thu.mp3 (chỉ giọng) để chủ kênh duyệt lời
python vui.py cam <phim> [mã cảnh…]    dựng cảnh (tất cả hoặc vài cảnh) rồi ghép video_cam.mp4
python vui.py am <phim>                trộn giọng + nhạc + tiếng động ra am_cuoi.wav
python vui.py cham <phim>              chuẩn bị hồ sơ chấm hình vòng kế (cham/vong-N) cho agent art-director
python vui.py xuat <phim>              hỏi cổng chấm, ghép tiếng, kiểm file cuối, ra bản đầy đủ và bản nhẹ
"""
import json, re, shutil, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from doc_kb import GOC, LoiKichBan, Phim, dung, kiem

PY = [sys.executable, "-X", "utf8"]


def in_kiem(p, **o):
    loi, cb = kiem(p, **o)
    for x in loi: print("LỖI:", x)
    for x in cb: print("Lưu ý:", x)
    return loi


def ghi_lich(p):
    L = p.lich(); ra = []
    for c, o in zip(L, p.canh):
        cu = [" ".join(w[0] for w in q["tu"]) for q in c["cum"]]
        ra.append(dict(ma=c["ma"], tu=round(c["t0"], 2), den=round(c["t0"] + c["dai"], 2), loi=" ".join(f"{p.vai[q['vai']]['ten']}: {t}" for q, t in zip(c["cum"], cu)), chu=cu, nguon=[f"clip: {g['file']}" for g in o["hinh"]]))
    (p.tm / "lich.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8"); return L


def ghep(p):
    (p.tam / "ds.txt").write_text("".join(f"file 'c{i}.mp4'\n" for i in range(len(p.canh))), encoding="utf-8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(p.tam / "ds.txt"), "-c", "copy", str(p.tm / "video_cam.mp4")], check=True)


def dai(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout)


def so_vong(p): return max([int(x.name.split("-")[1]) for x in (p.tm / "cham").glob("vong-*") if x.name.split("-")[1].isdigit()] or [0])


def cham(*a): return subprocess.run([*PY, str(GOC / "cham.py"), *map(str, a)]).returncode


def main(a):
    if len(a) < 2: print(__doc__); return 2
    lenh, tm, con = a[0], Path(a[1]), a[2:]
    if lenh == "moi":
        import san_pham
        dung(san_pham.doc_khoa(), "chưa có khóa ScrapeCreators. Chủ kênh tự chạy dat_khoa.ps1 trong thư mục gói và dán khóa của mình")
        dung(not tm.exists() or not any(tm.iterdir()), f"{tm} đã có file, chọn tên khác"); shutil.copytree(GOC / "mau" / "trong", tm, dirs_exist_ok=True)
        for x in ("clip", "khung", "giong"): (tm / x).mkdir(exist_ok=True)
        print("Đã tạo", tm); return 0
    p = Phim(tm)
    if lenh == "kiem":
        co = all((p.giong / f"{c}.json").exists() for c in p.cau); loi = in_kiem(p, co_giong=co); print("Chưa đạt" if loi else "Đạt" + ("" if co else " (chưa có giọng nên chưa đo độ dài)")); return 1 if loi else 0
    if lenh == "giong":
        import loi_doc
        kq = loi_doc.lam(p, con or None)
        for f, d, lech in kq: print(f, f"{d:.2f} giây", "khớp" if not lech else "LỆCH: " + "; ".join(lech))
        print("Không có câu nào đổi" if not kq else "Nghe lại các câu LỆCH. Chỉ sai dấu hoặc sai kiểu viết thì bỏ qua; sai hẳn nghĩa thì giảm toc_do, giảm ngac_nhien hoặc đổi chữ"); return 0
    if lenh == "lich":
        L = ghi_lich(p)
        for c in L: print(c["ma"], f"từ {c['t0']:.2f} dài {c['dai']:.2f}", [(" ".join(w[0] for w in q["tu"]), round(float(q["b"] - q["a"]), 2)) for q in c["cum"]])
        print(f"tổng {L[-1]['t0'] + L[-1]['dai']:.2f} giây"); return 1 if in_kiem(p, co_giong=True) else 0
    if lenh == "nghe-thu":
        import am_thanh
        am_thanh.tron(p); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p.tm / "am_giong.wav"), "-af", "loudnorm=I=-14:TP=-1.5", "-b:a", "160k", str(p.tm / "nghe-thu.mp3")], check=True); print(p.tm / "nghe-thu.mp3"); return 0
    if lenh == "canh": import hinh; hinh.ve_canh(p, int(con[0])); return 0      # lệnh nội bộ của "cam"
    if lenh == "cam":
        if in_kiem(p): return 1
        ghi_lich(p); ds = sorted([p.i_canh(m) for m in con] or range(len(p.canh)), key=lambda i: not any(g.get("noi_suy") for g in p.canh[i]["hinh"])); t = time.time()
        def lam(i):
            r = subprocess.run([*PY, __file__, "canh", str(p.tm), str(i)], capture_output=True, text=True, encoding="utf-8"); print(p.canh[i]["ma"], "xong" if not r.returncode else "HỎNG: " + (r.stdout + r.stderr)[-600:], flush=True); return r.returncode
        with ThreadPoolExecutor(2) as e: hong = any(list(e.map(lam, ds)))      # 2 cảnh một lúc cho máy 16 GB RAM
        if hong: return 1
        thieu = [c["ma"] for i, c in enumerate(p.canh) if not (p.tam / f"c{i}.mp4").exists()]
        if thieu: print("Còn thiếu cảnh", thieu, "nên chưa ghép"); return 1
        ghep(p); L = p.lich(); tong = L[-1]["t0"] + L[-1]["dai"]; d = dai(p.tm / "video_cam.mp4"); print(f"video_cam.mp4 {d:.2f} giây, dựng {time.time() - t:.0f} giây")
        if abs(d - tong) > .1: print(f"LỖI: lịch là {tong:.2f} giây, có cảnh dựng theo lịch cũ. Chạy lại cam cho tất cả cảnh"); return 1
        return 0
    if lenh == "am":
        import am_thanh
        am_thanh.tron(p); r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p.tm / "am_cuoi.wav"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8").stderr
        print("am_cuoi.wav", re.findall(r"I:\s+(-?[\d.]+ LUFS)", r)[-1], "đỉnh", re.findall(r"Peak:\s+(-?[\d.]+ dBFS)", r)[-1]); return 0
    if lenh == "cham":
        n = so_vong(p) + 1
        if n > 3: print("Lưu ý: đã quá 3 vòng, nên hỏi chủ kênh thay vì chấm tiếp")
        ra = p.tm / "cham" / f"vong-{n}"; k = cham("chuan-bi", p.tm / "video_cam.mp4", "--lich", p.tm / "lich.json", "--kich-ban", p.tm / "kich_ban.json", "--ra", ra); print("Giao agent art-director thư mục:", ra); return k
    if lenh == "xuat":
        n = so_vong(p); dung(n, "chưa chấm hình vòng nào: chạy lệnh cham, giao art-director"); v = p.tm / "cham" / f"vong-{n}"
        if cham("cong", v, p.tm / "video_cam.mp4"): print("Cổng đóng: chưa được ghép tiếng"); return 1
        if in_kiem(p, co_giong=True): return 1
        ten = re.sub(r"[^\w-]+", "-", p.d["ten"]).strip("-"); f, nhe = p.tm / f"{ten}.mp4", p.tm / f"{ten}_nhe.mp4"; dung((p.tm / "am_cuoi.wav").exists(), "chưa có am_cuoi.wav: chạy lệnh am")
        dung(abs(dai(p.tm / "am_cuoi.wav") - dai(p.tm / "video_cam.mp4")) < .12, "tiếng và hình dài khác nhau: chạy lại lệnh am")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p.tm / "video_cam.mp4"), "-i", str(p.tm / "am_cuoi.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(f)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-c:v", "libx264", "-crf", "25", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(nhe)], check=True)
        if cham("so-ban-cuoi", v, f, "--lich", p.tm / "lich.json"): return 1
        for x in (f, nhe):
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(x), "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8"); dung(not r.stderr.strip(), f"{x.name} giải mã lỗi: {r.stderr[:200]}"); print(x.name, f"{dai(x):.1f} giây, {x.stat().st_size / 1e6:.0f} MB, giải mã sạch")
        return 0
    print(__doc__); return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try: sys.exit(main(sys.argv[1:]))
    except LoiKichBan as e: print("DỪNG:", e); sys.exit(1)
