"""Đọc kich_ban.json, tính lịch cảnh theo giọng thật, kiểm kịch bản."""
import json, re, subprocess
from pathlib import Path
import numpy as np
import chu as K

GOC = Path(__file__).resolve().parent
FPS, SR = 30, 48000
MAU = {"do": (206, 24, 30), "xanh": (20, 135, 52), "cam": (214, 84, 0)}
CAT_CHUNG = "1056:1877:12:0"      # cắt mép clip Flow, giữ tỷ lệ 9:16


class LoiKichBan(Exception): pass


def dung(dk, cau):
    if not dk: raise LoiKichBan(cau)


class Phim:
    def __init__(s, tm):
        s.tm = Path(tm).resolve(); f = s.tm / "kich_ban.json"
        dung(f.exists(), f"không thấy {f}")
        s.d = json.loads(f.read_text(encoding="utf-8")); s.vai, s.cau, s.canh = s.d["vai"], s.d["cau"], s.d["canh"]
        s.giong = s.tm / "giong"; s.tam = s.tm / "dung-tam"; s._am = {}
        for k, v in s.vai.items(): K.MAU[k] = tuple(v["mau"])

    def i_canh(s, ma):
        for i, c in enumerate(s.canh):
            if c["ma"] == ma: return i
        raise LoiKichBan(f"không có cảnh {ma}")

    def tieng(s, ten):
        if ten not in s._am:
            f = s.giong / f"{ten}.wav"; dung(f.exists(), f"thiếu giọng {f.name}: chạy lệnh giong trước")
            s._am[ten] = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").copy()
        return s._am[ten]

    def gio(s, ten):
        f = s.giong / f"{ten}.json"; dung(f.exists(), f"thiếu giờ từng tiếng {f.name}: chạy lệnh giong trước")
        return json.loads(f.read_text(encoding="utf-8"))

    def doan(s, ten, a, b):
        """Cắt từ tiếng thứ a tới trước tiếng thứ b ở chỗ lặng nhất; trả (mẫu tiếng, giờ từng tiếng tính từ đầu đoạn)."""
        x = s.tieng(ten); w = s.gio(ten); k = 480; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)); on = np.where(e > e.max() * .03)[0]
        dau, cuoi = on[0] * .01, on[-1] * .01 + .01
        def ho(i):
            r = np.arange(int((w[i - 1][1] + .12) * 100), int((w[i][1] + .18) * 100)); r = r[r < len(e)]
            return r[np.argmin(np.convolve(e, np.ones(5) / 5, "same")[r])] * .01
        s0 = max(0, dau - .02) if a == 0 else ho(a); s1 = min(len(x) / SR, cuoi + .04) if b >= len(w) else ho(b)
        if a > 0 or b < len(w):
            z = [i for i in on if s0 * 100 <= i <= s1 * 100]; s0, s1 = max(s0, z[0] * .01 - .02), min(s1, z[-1] * .01 + .05)
        y = x[int(s0 * SR):int(s1 * SR)].copy(); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n)
        return y, [max(0, w[i][1] - s0) for i in range(a, min(b, len(w)))]

    def lich(s):
        """Mỗi cảnh: t0, dai, loi[(file, a, b, t, dai, gio)], cum[(chữ, giờ, nhấn, dấu)]. Đơn vị giây, trong cảnh tính từ 0."""
        ra, t0 = [], 0.0
        for c in s.canh:
            t, ds, cu = 0.0, [], []
            for q in c["loi"]:
                ten = q["cau"]; dung(ten in s.cau, f"{c['ma']}: không có câu {ten}"); vai = s.cau[ten]["vai"]
                a, b = q.get("tieng", [0, len(s.gio(ten))]); am, gio = s.doan(ten, a, b); t += q.get("lang", .6)
                tu = q["chu"].replace("|", " ").split()
                dung(len(tu) == len(gio), f"{c['ma']} câu {ten}: chữ hiện {len(tu)} tiếng, lời đọc {len(gio)} tiếng ({q['chu']})")
                ds.append(dict(vai=vai, cau=ten, a=a, b=b, t=round(t, 3), dai=len(am) / SR, gio=[t + g for g in gio], cam_xuc="cam_xuc" in s.cau[ten])); k = 0; dau = q.get("dau")
                for m in q["chu"].split("|"):
                    g = [t + gio[k + n] for n in range(len(m.split()))]; k += len(g); sach = m.replace("*", "")
                    la_dau = bool(dau) and sach == sach.upper() and any(z.isalpha() for z in sach)
                    cu.append(dict(vai=vai, tu=[(w.replace("*", ""), "*" in w, max(0, h - .04)) for w, h in zip(m.split(), g)], a=max(0, g[0] - .04), dau=dau if la_dau else None))
                dung(not dau or any(z["dau"] for z in cu), f"{c['ma']} câu {ten}: có con dấu nhưng không có cụm chữ HOA nào để đóng dấu")
                cu[-1]["het"] = t + len(am) / SR + .4; t += len(am) / SR
            dai = round((t + c.get("duoi", .65)) * FPS) / FPS
            for n, q in enumerate(cu): q["b"] = min(q.pop("het", 99), cu[n + 1]["a"] if n + 1 < len(cu) else dai)
            ra.append(dict(ma=c["ma"], t0=round(t0, 4), dai=dai, loi=ds, cum=cu)); t0 += dai
        return ra

    @staticmethod
    def luc(L, m, md=None):
        """Mốc giờ trong cảnh. {"giay": x} | {"loi": i} đầu câu i | {"loi": i, "tieng": j} lúc hiện chữ thứ j của câu i; cộng "lech"."""
        if m is None: return md
        if "giay" in m: return m["giay"]
        q = L["loi"][m["loi"]]; return (max(0, q["gio"][m["tieng"]] - .04) if "tieng" in m else q["t"]) + m.get("lech", 0)


CAM = re.compile(r"tốt nhất|số 1\b|số một|rẻ nhất|cam kết|chữa khỏi|100\s?%|\d+\s?[kK]\b|\d[\d.,]*\s?(đồng|đ\b|₫|nghìn|triệu)", re.I)
LINK = re.compile(r"https?://(vt\.tiktok\.com|s\.shopee\.vn)/\w+", re.I)


def kiem(p, co_giong=False):
    """Trả (lỗi, cảnh báo). Lỗi thì chưa được đi tiếp."""
    d, loi, cb = p.d, [], []
    lk = d.get("link_affiliate") or ""
    la_mau = GOC / "mau" in p.tm.parents      # phim mẫu đi kèm gói chỉ để học và thử máy, không đăng
    if not la_mau and d.get("gan_san_pham", True) and not (LINK.search(lk) or d.get("da_them_gian_hang")):
        loi.append("chưa có link affiliate (vt.tiktok.com/… hoặc s.shopee.vn/…), cũng chưa xác nhận đã thêm vào gian hàng. Link /shop/pdp/ không tính")
    if not d.get("duyet", {}).get("loi"): cb.append("lời chưa được chủ kênh duyệt (duyet.loi)")
    if len({c["vai"] for c in p.cau.values()}) > 2: loi.append("quá 2 vai nói")
    if not 6 <= len(p.canh) <= 8: cb.append(f"{len(p.canh)} cảnh, nên 6–8")
    het = " ".join(c["doc"] for c in p.cau.values()) + " " + " ".join(q["chu"].replace("*", "").replace("|", " ") for c in p.canh for q in c["loi"]) + " " + d.get("caption", "")
    for m in CAM.finditer(het): loi.append(f"cụm không dùng: “{m.group(0)}”")
    if d.get("gan_san_pham", True) and not any(c.get("moi") for c in p.canh[:-1]): loi.append("thiếu lời mời bấm giỏ hàng trước cảnh lật (ô moi)")
    cuoi = " ".join(q["chu"].replace("*", "").replace("|", " ") for q in p.canh[-1]["loi"]).split()
    if len(cuoi) > 14: cb.append(f"câu lật {len(cuoi)} chữ, nên dưới 14")
    if co_giong:
        L = p.lich(); tong = L[-1]["t0"] + L[-1]["dai"]
        if not 20 <= tong <= 35: cb.append(f"dài {tong:.1f} giây, nên 20–35")
        for c, o in zip(L, p.canh):
            for q in c["cum"]:
                if q["b"] - q["a"] < .4 and not q["dau"]: cb.append(f"{c['ma']}: cụm “{' '.join(w[0] for w in q['tu'])}” chỉ hiện {q['b'] - q['a']:.2f} giây, gộp vào dòng kế")
            for n, q in enumerate(o["loi"][1:], 1):
                if q.get("lang", .6) < .5 and not c["loi"][n - 1]["cam_xuc"] and not c["loi"][n]["cam_xuc"]: cb.append(f"{c['ma']}: nghỉ trước câu {q['cau']} chỉ {q['lang']} giây, nên 0,55–0,75")
        for c, o in zip(L, p.canh):
            for g in o["hinh"]:
                if not (p.tm / g["file"]).exists(): cb.append(f"{c['ma']}: chưa có {g['file']}")
    return loi, cb
