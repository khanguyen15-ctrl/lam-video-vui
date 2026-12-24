"""Âm thanh: giọng các vai + nhạc hài tự tổng hợp + tiếng động khớp chữ. Ra am_tron.wav rồi am_cuoi.wav (−13 LUFS).
Nhạc và tiếng động viết bằng numpy, không dùng file của ai. Nhạc tắt ở cảnh lật để câu cuối rơi vào chỗ lặng."""
import subprocess, wave
from functools import lru_cache
import numpy as np
import nhac_co_ban as V
from doc_kb import dung

SR = 48000; rng = np.random.default_rng(7); t_ = V.t_
db = lambda x: 10 ** (x / 20)


def dat(b, x, g, gain=1.0, pan=0.0):
    i = int(g * SR); x = x[:max(0, len(b) - i)] * gain
    b[i:i + len(x), 0] += x * min(1, 1 - pan); b[i:i + len(x), 1] += x * min(1, 1 + pan)


@lru_cache(None)
def pizz(nota, d=.42):
    """Dây gảy ngắn kiểu pizzicato."""
    f = V.hz(nota); tt = t_(d)
    x = sum(np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * tt) * np.exp(-tt * (7 + 5 * k)) / k ** 1.1 for k in range(1, 9))
    return (x + .25 * V.bang(rng.standard_normal(len(tt)), 300, 2500) * np.exp(-tt * 90)) * np.minimum(1, tt / .0015)


@lru_cache(None)
def ken(nota, d):
    """Kèn gỗ trầm, tròn, hơi ngộ nghĩnh."""
    f = V.hz(nota); tt = t_(d); r = 1 + .004 * np.sin(2 * np.pi * 5.5 * tt)
    ph = 2 * np.pi * np.cumsum(f * r) / SR
    x = np.sin(ph) + .55 * np.sin(3 * ph) * .6 + .3 * np.sin(2 * ph) + .15 * np.sin(5 * ph)
    return x * np.minimum(1, tt / .015) * np.minimum(1, (d - tt) / .05)


def go(f=900, d=.09):
    tt = t_(d); return (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 2.7 * tt)) * np.exp(-tt * 55)


def boc(f=420):   # tiếng "bóc" khi từ nhấn nảy ra
    tt = t_(.09); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * tt / .09)) / SR) * np.exp(-tt * 38) * np.minimum(1, tt / .002)


def cop():        # con dấu: thân trầm + mặt giấy
    tt = t_(.4); a = np.sin(2 * np.pi * np.cumsum(62 + 120 * np.exp(-tt * 40)) / SR) * np.exp(-tt * 14)
    b = V.bang(rng.standard_normal(len(tt)), 700, 5200); b = b / abs(b).max() * np.exp(-tt * 55)
    return a + .55 * b


def vut(d=.32):
    tt = t_(d); x = V.bang(rng.standard_normal(len(tt)), 500, 5000); return x / abs(x).max() * np.sin(np.pi * tt / d) ** 2


def hut(d):       # máy hút bụi: ù trầm + gió, tắt dần khi túi đã xẹp
    tt = t_(d); g = V.bang(rng.standard_normal(len(tt)), 250, 3200); g /= abs(g).max()
    return (.55 * g + .3 * np.sin(2 * np.pi * 118 * tt) + .15 * np.sin(2 * np.pi * 236 * tt)) * np.minimum(1, tt / .15) * np.minimum(1, (d - tt) / .3)


def xep(d=.5):    # tiếng xì hơi tuột cao độ, hài
    tt = t_(d); f = 620 * np.exp(-tt * 3.2) + 90; x = np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 22 * tt))) / SR)
    n_ = V.bang(rng.standard_normal(len(tt)), 900, 6000); return (.6 * x + .5 * n_ / abs(n_).max()) * np.exp(-tt * 4) * np.minimum(1, tt / .01)


def khoa(d=1.3):  # kéo khóa: chuỗi lách tách nhỏ, dày dần
    tt = t_(d); x = V.bang(rng.standard_normal(len(tt)), 1800, 7000); x /= abs(x).max()
    return x * (.35 + .65 * (np.sin(2 * np.pi * np.cumsum(38 + 40 * tt / d) / SR) > .2)) * np.sin(np.pi * tt / d) ** .6


def tung():       # lò xo cho chữ KHÔNG!
    tt = t_(.55); f = 190 + 120 * np.sin(2 * np.pi * 13 * tt) * np.exp(-tt * 5); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 6)


def ting(f=2093):
    tt = t_(1.2); return sum(np.sin(2 * np.pi * f * k * tt) * np.exp(-tt * (4 + 3 * j)) / (j + 1) for j, k in enumerate((1, 2.76, 5.4)))


def tho(d=.6):    # hơi thở ra, tắt dần
    n = rng.standard_normal(int(d * SR)); y = V.bang(n, 500, 1100) + .7 * V.bang(n, 1300, 2300) + .35 * V.bang(n, 2600, 5000)
    tt = np.arange(len(y)) / SR; y *= np.minimum(1, tt / (d * .2)) * np.clip((d - tt) / (d * .8), 0, 1) ** 1.5; return y / abs(y).max() * .6


# tên dùng trong ô tieng_dong của kich_ban.json: (hàm, độ to mặc định)
TIENG = {"hut": (hut, .1), "xep": (xep, .13), "khoa": (khoa, .1), "tho": (tho, .3), "vut": (vut, .06), "tung": (lambda d=0: tung(), .2),
         "ting": (lambda d=0: ting(), .07), "cop": (lambda d=0: cop(), .3), "boc": (lambda d=0: boc(), .11), "go": (lambda d=0: go(), .2)}


def nhac(ph, L, N):
    """108 nhịp/phút, bước đi rón rén: trầm phách mạnh, hợp âm gảy phách nhẹ, giai điệu ngắt quãng. Sang cảnh được nhận thì tươi hẳn."""
    b = np.zeros((N, 2)); p = 60 / 108; het = L[-1]["t0"]; o_ = ph.d.get("nhac", {}); doi = L[ph.i_canh(o_["doi_canh"])]["t0"] if o_.get("doi_canh") else het * .55
    nin = [(L[ph.i_canh(q["canh"])]["t0"] + ph.luc(L[ph.i_canh(q["canh"])], q["luc"]), q.get("dai", .7)) for q in o_.get("nin", [])]      # chỗ nhạc nín cho hành động bất ngờ
    lang = lambda g: any(a - .05 <= g < a + d for a, d in nin) or g >= het - .05
    A = [("A2", "E3", ("A3", "C4", "E4"), ["A4", None, "C5", None, "B4", "A4", None, "E4"]), ("D3", "A2", ("A3", "D4", "F4"), ["F4", None, "A4", None, "G4", "F4", None, "D4"]),
         ("E3", "B2", ("B3", "D4", "E4"), ["E4", None, "B4", None, "A4", "G4", None, "E4"]), ("A2", "E3", ("A3", "C4", "E4"), ["A4", "C5", None, "E5", None, "A4", None, None])]
    B = [("C3", "G2", ("C4", "E4", "G4"), ["E5", None, "G5", "E5", None, "C5", "D5", "E5"]), ("F2", "C3", ("A3", "C4", "F4"), ["F5", None, "A5", "F5", None, "C5", None, None]),
         ("G2", "D3", ("B3", "D4", "G4"), ["D5", None, "G5", "D5", None, "B4", "C5", "D5"])]
    for tu, den, V4 in ((0, doi, A), (doi, het, B)):
        o = 0
        while tu + o * 4 * p < den:
            t0 = tu + o * 4 * p; r1, r2, hop, gi = V4[o % len(V4)]
            for k in range(8):
                g = t0 + k * p / 2 + (.035 if k % 2 else 0)
                if g >= den or lang(g): continue
                if k % 4 == 0: dat(b, pizz(r1 if k == 0 else r2, .5), g, .75, -.1)
                if k % 4 == 2:
                    for j, n in enumerate(hop): dat(b, pizz(n, .22), g + j * .006, .2, .3)
                    dat(b, go(820), g, .16, .4)
                if gi[k]:
                    dat(b, pizz(gi[k], .35), g, .42, -.25)
                    if o % 2: dat(b, ken(gi[k][:-1] + str(int(gi[k][-1]) - 1), p * .42), g, .1, .15)
                if tu > 0 and k % 2: dat(b, V.hihat(), g, .08, .35)
            o += 1
    n = int(.25 * SR); i = int(het * SR); b[i - int(.02 * SR):i + n] *= np.linspace(1, 0, n + int(.02 * SR))[:, None]; b[i + n:] = 0
    # câu kết: ba nốt đi xuống sau câu lật
    cu = L[-1]["loi"][-1]; g = L[-1]["t0"] + cu["t"] + cu["dai"] + .2
    for j, (nt, h) in enumerate((("E4", 0), ("D4", .2), ("A3", .4))): dat(b, pizz(nt, .6), g + h, .45); dat(b, pizz(nt[:-1] + str(int(nt[-1]) - 1), .6), g + h, .28)
    return b


def tron(p):
    L = p.lich(); DAI = L[-1]["t0"] + L[-1]["dai"]; N = int(round(DAI * SR)); giong = np.zeros((N, 2)); sfx = np.zeros((N, 2)); m = nhac(p, L, N)
    for i, (c, o) in enumerate(zip(L, p.canh)):
        for q in c["loi"]:
            y, _ = p.doan(q["cau"], q["a"], q["b"]); y = V.loc_cao(y, 90)
            k = 960; e = (y[:len(y) // k * k].reshape(-1, k) ** 2).mean(1); y = y * db(-16) / np.sqrt(e[e > e.max() * .05].mean())   # đều tiếng từng câu
            y = np.tanh(y * db(-2.5 if q["cam_xuc"] else 0) * 1.6) / 1.6; dat(giong, y, c["t0"] + q["t"])
        for q in c["cum"]:
            if q["dau"]:
                g = c["t0"] + q["a"]; s = q["dau"]; dat(sfx, vut(.16), max(0, g - .14), .06)
                if s.get("to", .34): dat(sfx, cop(), g + .1, s.get("to", .34))
                if s.get("ting"): [dat(sfx, ting(f), g + .16 + .07 * j, .07, .2) for j, f in enumerate((1568, 2093, 2637))]
        z = 0
        for q in c["cum"]:
            for w, nh, g in q["tu"] if not q["dau"] else []:
                if nh: dat(sfx, boc(380 + 60 * (z % 4)), c["t0"] + g, .11, -.1 + .2 * (z % 2)); z += 1
        if 0 < i < len(L) - 1: dat(sfx, vut(), c["t0"] - .24, .06)
        for q in o.get("tieng_dong", []):
            dung(q["loai"] in TIENG, f"{c['ma']}: không có tiếng {q['loai']}, chọn trong {list(TIENG)}"); f, to = TIENG[q["loai"]]
            d = c["dai"] - .05 if q.get("dai") == "canh" else q.get("dai"); dat(sfx, f(d) if d else f(), c["t0"] + p.luc(c, q["luc"]), q.get("to", to), q.get("pan", 0))
    g = L[-1]["t0"]; n_ = V.bang(rng.standard_normal(int((DAI - g) * SR)), 120, 1400); dat(sfx, n_ / abs(n_).max(), g, .012)   # nền phòng rất nhỏ ở cảnh lật
    m *= db(-21) / np.sqrt((m[np.abs(m).sum(1) > 1e-4] ** 2).mean())
    co = np.abs(giong[:, 0]) > .01; w = int(.12 * SR); co = np.convolve(co.astype("f4"), np.ones(w) / w, "same") > .02       # hạ nhạc khi có lời
    h = np.where(co, db(-9), 1.0); r = int(.09 * SR); h = np.convolve(np.pad(h, r, "edge"), np.hanning(2 * r + 1) / np.hanning(2 * r + 1).sum(), "valid")[:N]
    h[int(L[-1]["t0"] * SR) + int(.3 * SR):] = 1
    for ten, y in (("am_tron", giong + sfx + m * h[:, None]), ("am_giong", giong)):
        with wave.open(str(p.tm / f"{ten}.wav"), "wb") as f:
            f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(p.tm / "am_tron.wav"), "-af", "alimiter=limit=0.75:level=false,loudnorm=I=-13:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.7:attack=2:release=60:level=false", str(p.tm / "am_cuoi.wav")], check=True)
