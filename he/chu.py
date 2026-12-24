"""Kiểu chữ đã duyệt 23/12/2026 (kiểu C): chữ nảy đúng lúc đọc tới, từ nhấn to và có màu, con dấu cho câu chốt."""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PHONG = Path(__file__).parent / "phong-chu"
W, H, FPS = 1080, 1920, 30
DEN = (38, 22, 14)
MAU = {}   # màu từ nhấn của từng vai, máy dựng nạp từ kich_ban.json


@lru_cache(None)
def font(k, co):
    f = ImageFont.truetype(str(PHONG / ("Baloo2.ttf" if k == "b" else "Montserrat-Black.ttf")), co)
    if k == "b": f.set_variation_by_axes([800])
    return f


@lru_cache(None)
def anh_tu(txt, k, co, mau, vien, bong):
    f = font(k, co); w = int(f.getlength(txt)); a, d_ = f.getmetrics(); p = vien + bong + 6
    im = Image.new("RGBA", (w + 2 * p, a + d_ + 2 * p)); d = ImageDraw.Draw(im)
    if bong: d.text((p, p + bong), txt, font=f, fill=DEN, stroke_width=vien, stroke_fill=DEN)
    d.text((p, p), txt, font=f, fill=mau, stroke_width=vien, stroke_fill=DEN)
    return im, w


def nay(x):
    """0 -> vọt quá 1 -> 1."""
    if x >= 1: return 1.0
    c = 1.5; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def dan(nen, im, cx, cy, s=1.0, goc=0.0, mo=1.0):
    if s <= .02: return
    if goc: im = im.rotate(goc, Image.BICUBIC, expand=True)
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if mo < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * mo)))
    nen.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def ve_nay(nen, q, t, y, k, co):
    """Mỗi tiếng nảy vào đúng lúc đọc; từ nhấn to hơn, có màu, nghiêng nhẹ."""
    xs = []
    for n, (w, nh, g) in enumerate(q["tu"]):
        c = int(co * (1.35 if nh else 1))
        im, r = anh_tu(w, k, c, MAU[q["vai"]] if nh else (255, 255, 255), 11, 9)
        xs.append([im, r, nh, g])
    kh = co * .36; tong = sum(x[1] for x in xs) + kh * (len(xs) - 1); ti = min(1, (W - 230) / tong); x = W / 2 - tong * ti / 2
    for n, (im, r, nh, g) in enumerate(xs):
        if t >= g:
            p = (t - g) / (.26 if nh else .18); goc = (4 if n % 2 else -4) if nh else 0
            s = nay(p); lac = 0
            if nh and 1 <= p < 3: lac = math.sin((t - g) * 45) * 3 * (3 - p) / 2
            dan(nen, im, x + r * ti / 2, y + (1 - min(1, p)) * 40, s * ti, goc + lac)
        x += (r + kh) * ti


@lru_cache(None)
def con_dau(txt, mau):
    f = font("m", 118); w = int(f.getlength(txt)); im = Image.new("RGBA", (w + 130, 250)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w + 124, 244), 30, fill=(255, 250, 240, 235), outline=mau, width=14)
    d.rounded_rectangle((28, 28, w + 102, 222), 18, outline=mau, width=5)
    d.text((im.width / 2, 122), txt, font=f, fill=mau, anchor="mm")
    a = np.array(im); rng = np.random.default_rng(4)      # mực lem như dấu thật
    n = Image.fromarray((rng.random((im.height // 5, im.width // 5)) * 255).astype("uint8")).resize(im.size, Image.BICUBIC)
    a[..., 3] = np.where(np.array(n) > 205, a[..., 3] * .72, a[..., 3]).astype("uint8")
    return Image.fromarray(a)
