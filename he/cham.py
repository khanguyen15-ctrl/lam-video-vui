"""Cổng chấm hình của art director: video CHƯA CÓ TIẾNG phải đạt ở đây rồi mới được thêm âm thanh.

Lệnh:
  python cham.py chuan-bi <video> [--lich lich.json] [--kich-ban note.md] [--ra <thư mục>]
      Đo đứng hình, cảnh lặp; xuất bảng khung hình cho agent xem. Ra: do.json, mo-dau.jpg, ket.jpg, canh-XX.jpg
  python cham.py ket-luan <thư mục chấm>
      Đọc cham.json do agent ghi, tự tính điểm, ghi ket_qua.json và nhan-xet.md. Thoát 0 đạt, 1 chưa đạt, 2 hồ sơ sai.
  python cham.py cong <thư mục chấm> <video>
      Hỏi cổng: video này (đúng từng byte) đã được chấm đạt chưa. Thoát 0 đạt, 1 chưa.
  python cham.py so-ban-cuoi <thư mục chấm> <video có tiếng> --lich lich.json
      Sau khi thêm tiếng: có đoạn đứng hình mới, cảnh dài hơn bản đã duyệt không. Thoát 0 ổn, 1 phải chấm lại.

Mỗi thư mục chấm chỉ chứa một vòng (…/cham/vong-1, vong-2…). Agent chỉ chấm và ghi cham.json; tổng điểm và
kết luận do máy tính để không có chuyện điểm thấp mà vẫn ghi đạt.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

GOC = Path(__file__).resolve().parent
TC = json.loads((GOC / "thang_cham.json").read_text(encoding="utf-8"))
FPS, RW, RH = 10, 270, 480
NGUONG_DUNG = 0.12          # phân vị 80 của chênh lệch độ sáng giữa 2 khung (0–255); dưới mức này coi là đứng hình
MUC = ("chan", "lon", "nho")


# ---------- dùng chung ----------
def uoc_dai(cau, may="voicestudio"):
    """Độ dài câu đọc, đo trên 36 câu mẫu, sai lệch chuẩn 0,2 s, lớn nhất 0,44 s.
    korva (quynh_nhu, tốc độ 1,4 để bằng nhịp giọng cũ): 30 câu đo 23/12/2026, sai lệch chuẩn 0,13 s, câu thật dài
    hơn ước tính nhiều nhất 0,3 s (cảnh dài hơn bản đã duyệt quá 0,6 s là hệ bỏ video). Đổi toc_do phải đo lại. Chữ số đọc thành nhiều tiếng nên tính thêm."""
    n = len(cau.split())
    if may != "korva":
        return 0.21 * n + 0.21
    n += sum(max(0, round(1.7 * sum(k.isdigit() for k in t)) - 1) for t in cau.split())
    return 0.21 * n + 0.3


def dau(video):
    h = hashlib.sha1()
    with open(video, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ghi_json(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def doc_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def ghi_lich(p, lich, loi):
    """lich của dung_aff011.lap_lich -> lich.json. loi: {mã cảnh: lời đọc}."""
    ra = []
    for ma, g0, g1, ngs, _, chu in lich:
        ra.append({"ma": ma, "tu": round(g0, 2), "den": round(g1, 2), "loi": loi.get(ma, ""),
                   "chu": [c[0] for c in chu], "nguon": [f"{n[0]}: {Path(n[1]).name}" for n in ngs]})
    ghi_json(p, ra)
    return ra


def doc_khung(video):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-an", "-vf",
                        f"fps={FPS},scale={RW}:{RH}:force_original_aspect_ratio=decrease:flags=area,"
                        f"pad={RW}:{RH}:(ow-iw)/2:(oh-ih)/2", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    if p.returncode or not p.stdout:
        raise RuntimeError("không đọc được video: " + p.stderr.decode("utf-8", "replace")[-300:])
    return np.frombuffer(p.stdout, np.uint8).reshape(-1, RH, RW, 3)


def xam(kh):
    """Ảnh xám thu nhỏ 5 lần, lấy trung bình khối (giữ phần lẻ để thấy chuyển động rất chậm)."""
    g = kh.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
    return g.reshape(-1, RH // 5, 5, RW // 5, 5).mean((2, 4))


def tu_tim_canh(g):
    """Không có lịch cảnh: cắt ở chỗ khung đổi mạnh."""
    d = np.abs(np.diff(g, axis=0)).mean((1, 2))
    moc = [0]
    for i, v in enumerate(d, 1):
        if v > 14 and i - moc[-1] >= 6:
            moc.append(i)
    moc.append(len(g))
    return [{"ma": f"S{k + 1}", "tu": a / FPS, "den": b / FPS, "loi": "", "chu": [], "nguon": []}
            for k, (a, b) in enumerate(zip(moc, moc[1:]))]


def doan_dung(g, a, b):
    """Các đoạn đứng hình trong khung [a, b): [(giây bắt đầu, dài)]. Phân vị 80 để bụi vàng, chữ nhỏ không che mất."""
    if b - a < 3:
        return []
    d = np.abs(np.diff(g[a:b], axis=0)).reshape(b - a - 1, -1)
    im = np.percentile(d, 80, axis=1) < NGUONG_DUNG
    ra, dau_ = [], None
    for i, x in enumerate(list(im) + [False]):
        if x and dau_ is None:
            dau_ = i
        elif not x and dau_ is not None:
            if (i - dau_) / FPS >= 0.5:
                ra.append((round((a + dau_) / FPS, 1), round((i - dau_) / FPS, 1)))
            dau_ = None
    return ra


def giong(x, y):
    x, y = x - x.mean(), y - y.mean()
    return float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-6))


def do(video, canh=None):
    kh = doc_khung(video)
    g = xam(kh)
    canh = [dict(c) for c in (canh or tu_tim_canh(g))]
    giua = []
    for c in canh:
        a, b = int(round(c["tu"] * FPS)), min(len(g), int(round(c["den"] * FPS)))
        a = min(a, len(g) - 1)
        c["dung_hinh"] = doan_dung(g, a + 1, b)          # bỏ khung đầu cho khỏi dính khung chuyển cảnh
        c["_ab"] = (a, max(a + 1, b))
        giua.append([g[min(len(g) - 1, int(a + (b - a) * t))] for t in (0.25, 0.5, 0.75)])
    for i, c in enumerate(canh):
        c["giong_canh"] = [canh[j]["ma"] for j in range(i)
                           if max(giong(x, y) for x in giua[i] for y in giua[j]) > 0.93]
    return kh, canh


# ---------- bảng khung hình ----------
def phong(co):
    for f in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, co)
    return ImageFont.load_default()


def cat_chu(d, s, f, rong):
    while s and d.textlength(s, font=f) > rong:
        s = s[:-2]
    return s


def bang_canh(kh, nhom, ra):
    o, cao = RW + 6, RH + 74
    im = Image.new("RGB", (o * 4, cao * len(nhom)), (18, 18, 18))
    d, f1, f2 = ImageDraw.Draw(im), phong(24), phong(20)
    for r, c in enumerate(nhom):
        a, b = c["_ab"]
        y = r * cao
        d.text((8, y + 6), cat_chu(d, f"{c['ma']}  {c['tu']:.1f}–{c['den']:.1f} s   {' · '.join(c['chu'])}", f1, o * 4 - 16), font=f1, fill=(255, 214, 90))
        d.text((8, y + 38), cat_chu(d, c["loi"] or "(không có lời kèm)", f2, o * 4 - 16), font=f2, fill=(235, 235, 235))
        for k, t in enumerate((0.06, 0.36, 0.66, 0.96)):
            i = min(len(kh) - 1, int(a + (b - 1 - a) * t))
            im.paste(Image.fromarray(kh[i]), (k * o, y + 70))
            d.rectangle((k * o, y + 70, k * o + 62, y + 96), fill=(0, 0, 0))
            d.text((k * o + 5, y + 72), f"{i / FPS:.1f}s", font=f2, fill=(255, 255, 255))
    im.save(ra, quality=88)


def khung_lon(video, giay, ra):
    """3 khung cỡ 540x960 cạnh nhau, có vạch vùng app che (trên 10%, dưới 20%)."""
    vao = [x for t in giay for x in ("-ss", f"{max(0, t):.2f}", "-i", str(video))]
    loc = ";".join(f"[{k}:v]scale=540:960:force_original_aspect_ratio=decrease,pad=546:960:(ow-iw)/2:(oh-ih)/2,setsar=1[k{k}]"
                   for k in range(len(giay)))
    loc += ";" + "".join(f"[k{k}]" for k in range(len(giay))) + f"hstack={len(giay)}"
    p = subprocess.run(["ffmpeg", "-v", "error", *vao, "-filter_complex", loc, "-frames:v", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    rong = 546 * len(giay)
    if len(p.stdout) != rong * 960 * 3:
        raise RuntimeError("không cắt được khung lớn: " + p.stderr.decode("utf-8", "replace")[-300:])
    im = Image.frombytes("RGB", (rong, 960), p.stdout)
    d, f = ImageDraw.Draw(im), phong(24)
    for k, t in enumerate(giay):
        x = k * 546
        for y in (96, 768):
            d.line((x, y, x + 540, y), fill=(0, 255, 255), width=2)
        d.rectangle((x, 930, x + 90, 960), fill=(0, 0, 0))
        d.text((x + 6, 931), f"{t:.1f} s", font=f, fill=(255, 255, 255))
    im.save(ra, quality=90)


def chuan_bi(video, ra, lich=None, kich_ban=None):
    video, ra = Path(video), Path(ra)
    ra.mkdir(parents=True, exist_ok=True)
    for f in [*ra.glob("canh-*.jpg"), ra / "cham.json", ra / "ket_qua.json", ra / "nhan-xet.md"]:
        f.unlink(missing_ok=True)
    kh, canh = do(video, lich)
    tong = len(kh) / FPS
    khung_lon(video, (0.2, 1.0, 1.9), ra / "mo-dau.jpg")
    khung_lon(video, (canh[-1]["tu"] + 0.4, (canh[-1]["tu"] + tong) / 2 + 0.3, tong - 0.25), ra / "ket.jpg")
    so_bang = 0
    for i in range(0, len(canh), 3):
        so_bang += 1
        bang_canh(kh, canh[i:i + 3], ra / f"canh-{so_bang:02d}.jpg")
    for c in canh:
        c.pop("_ab")
    d = {"video": str(video), "sha1": dau(video), "tong_giay": round(tong, 1), "kich_ban": str(kich_ban or ""),
         "bang": ["mo-dau.jpg", *[f"canh-{k + 1:02d}.jpg" for k in range(so_bang)], "ket.jpg"], "canh": canh}
    ghi_json(ra / "do.json", d)
    return d


# ---------- kết luận ----------
def tinh(cham, do_, tc=TC):
    """Trả (đạt, tổng điểm, [lý do chưa đạt]). Hồ sơ thiếu hay sai mẫu thì ValueError."""
    if cham.get("sha1") != do_["sha1"]:
        raise ValueError("cham.json không phải của video này (sha1 khác do.json)")
    diem = {x["ma"]: x for x in cham.get("tieu_chi", [])}
    tu, mau, ly_do = 0.0, 0, []
    for t in tc["tieu_chi"]:
        x = diem.get(t["ma"])
        if x is None:
            raise ValueError(f"thiếu tiêu chí {t['ma']}")
        s = x.get("diem")
        if s is None:
            if not t["bo_trong"]:
                raise ValueError(f"tiêu chí {t['ma']} không được bỏ trống")
            continue
        if isinstance(s, bool) or not isinstance(s, (int, float)) or not 0 <= s <= 10:
            raise ValueError(f"điểm {t['ma']} phải là số 0–10")
        if not str(x.get("nhan_xet", "")).strip():
            raise ValueError(f"tiêu chí {t['ma']} thiếu nhận xét")
        tu += s * t["trong_so"]
        mau += t["trong_so"]
        if s < tc["moi_tieu_chi_toi_thieu"]:
            ly_do.append(f"{t['ten']} chỉ {s:g}/10")
    tong = round(tu / mau * 10, 1)
    ma_canh = {c["ma"] for c in do_["canh"]}
    for e in cham.get("loi", []):
        if e.get("muc") not in MUC or e.get("canh") not in ma_canh or not e.get("mo_ta") or not e.get("cach_sua"):
            raise ValueError(f"lỗi ghi sai mẫu: {e}")
        if e["muc"] in ("chan", "lon"):
            ly_do.append(f"{e['canh']}: {e['mo_ta']}")
    thieu = sorted(set(do_["bang"]) - set(cham.get("da_xem", [])))
    if thieu:
        raise ValueError(f"chưa xem đủ bảng khung hình: thiếu {thieu}")
    # máy đo: đứng hình quá ngưỡng thì không đạt dù agent cho điểm cao
    for c in do_["canh"]:
        for g0, dai in c["dung_hinh"]:
            if dai > tc["dung_hinh_toi_da_giay"]:
                ly_do.append(f"{c['ma']}: máy đo đứng hình {dai:g} s từ giây {g0:g}")
    if tong < tc["diem_dat"]:
        ly_do.insert(0, f"tổng {tong:g}/100, cần {tc['diem_dat']}")
    return not ly_do, tong, ly_do


def ket_luan(tm):
    tm = Path(tm)
    do_, cham = doc_json(tm / "do.json"), doc_json(tm / "cham.json")
    dat, tong, ly_do = tinh(cham, do_)
    kq = {"sha1": do_["sha1"], "video": do_["video"], "dat": dat, "tong": tong, "ly_do": ly_do, "loi": cham.get("loi", [])}
    ghi_json(tm / "ket_qua.json", kq)
    ten = {t["ma"]: t["ten"] for t in TC["tieu_chi"]}
    muc = {"chan": "Chặn", "lon": "Lớn", "nho": "Nhỏ"}
    d = [f"# Art director chấm: {'ĐẠT' if dat else 'CHƯA ĐẠT'} · {tong:g}/100", "", f"Video: `{do_['video']}`", ""]
    if ly_do:
        d += ["**Vì sao chưa đạt:**", ""] + [f"- {x}" for x in ly_do] + [""]
    d += ["| Tiêu chí | Điểm | Nhận xét |", "|---|---|---|"]
    d += [f"| {ten[x['ma']]} | {'–' if x.get('diem') is None else format(x['diem'], 'g')} | {x.get('nhan_xet', '')} |"
          for x in cham["tieu_chi"] if x["ma"] in ten]
    if cham.get("loi"):
        d += ["", "| Cảnh | Mức | Lỗi | Cách sửa |", "|---|---|---|---|"]
        d += [f"| {e['canh']} | {muc[e['muc']]} | {e['mo_ta']} | {e['cach_sua']} |" for e in cham["loi"]]
    (tm / "nhan-xet.md").write_text("\n".join(d) + "\n", encoding="utf-8")
    return kq


def cong(tm, video):
    """(đạt?, lý do). Tính lại từ phiếu điểm cham.json và số máy đo do.json mỗi lần hỏi, không tin ket_qua.json
    (agent chấm có quyền ghi file trong thư mục này), và phiếu phải của đúng file video này."""
    tm = Path(tm)
    if not (tm / "cham.json").exists() or not (tm / "do.json").exists():
        return False, "art director chưa chấm"
    do_ = doc_json(tm / "do.json")
    if not Path(video).exists() or do_["sha1"] != dau(video):
        return False, "video đã đổi sau khi chấm, phải chấm lại"
    try:
        dat, tong, ly_do = tinh(doc_json(tm / "cham.json"), do_)
    except (ValueError, KeyError) as e:
        return False, f"phiếu chấm sai mẫu: {e}"
    return (True, f"đạt {tong:g}/100") if dat else (False, "; ".join(ly_do)[:400])


def so_ban_cuoi(tm, video, lich):
    """Việc phải chấm lại sau khi thêm tiếng (danh sách rỗng là ổn). Lịch bản cuối theo giọng thật."""
    cu = {c["ma"]: c for c in doc_json(Path(tm) / "do.json")["canh"]}
    _, moi = do(video, lich)
    ra = []
    for c in moi:
        for g0, dai in c["dung_hinh"]:
            if dai > TC["dung_hinh_toi_da_giay"]:
                ra.append(f"{c['ma']}: đứng hình {dai:g} s từ giây {g0:g}")
        k = cu.get(c["ma"])
        them = (c["den"] - c["tu"]) - (k["den"] - k["tu"]) if k else 0
        if k and them > TC["canh_dai_hon_duyet_giay"] and any(n.startswith("clip") for n in c["nguon"]):
            ra.append(f"{c['ma']}: dài hơn bản đã duyệt {them:.1f} s, có khung hình chưa ai xem")
    return ra


def main(a):
    def lay(k, md=None):
        return a[a.index(k) + 1] if k in a else md
    sys.stdout.reconfigure(encoding="utf-8")
    if len(a) < 2:
        print(__doc__)
        return 2
    lich = doc_json(lay("--lich")) if lay("--lich") else None
    try:
        if a[0] == "chuan-bi":
            ra = lay("--ra") or str(Path(a[1]).with_suffix("")) + ".cham"
            d = chuan_bi(a[1], ra, lich, lay("--kich-ban"))
            print(f"Đã chuẩn bị: {ra}\nXem: {', '.join(d['bang'])}\nsha1: {d['sha1']}")
            for c in d["canh"]:
                if c["dung_hinh"] or c["giong_canh"]:
                    print(f"  {c['ma']} đứng hình {c['dung_hinh']} giống cảnh {c['giong_canh']}")
            return 0
        if a[0] == "ket-luan":
            kq = ket_luan(a[1])
            print(("ĐẠT" if kq["dat"] else "CHƯA ĐẠT"), f"{kq['tong']:g}/100", *kq["ly_do"], sep="\n  ")
            return 0 if kq["dat"] else 1
        if a[0] == "cong":
            dat, ly = cong(a[1], a[2])
            print("MỞ" if dat else "ĐÓNG", ly)
            return 0 if dat else 1
        if a[0] == "so-ban-cuoi":
            ra = so_ban_cuoi(a[1], a[2], lich)
            print("ổn" if not ra else "PHẢI CHẤM LẠI: " + "; ".join(ra))
            return 1 if ra else 0
    except (ValueError, KeyError, OSError, RuntimeError, json.JSONDecodeError) as e:
        print("HỒ SƠ SAI:", e)
        return 2
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
