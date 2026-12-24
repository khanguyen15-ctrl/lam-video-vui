"""Dựng hình từng cảnh: clip hoặc ảnh, rung khi đóng dấu, tiến chậm, chữ nảy, con dấu, thẻ trước/sau, dòng mời bấm giỏ."""
import math, subprocess
from PIL import Image, ImageDraw
import chu as K
from doc_kb import CAT_CHUNG, FPS, MAU, LoiKichBan, dung

W, H = K.W, K.H


def mau(m): return MAU[m] if isinstance(m, str) else tuple(m)


def mo_doan(p, g, n):
    """Mở một đoạn nguồn, ra đúng n khung 1080x1920."""
    f = p.tm / g["file"]; dung(f.exists(), f"thiếu {f}"); giay = n / FPS; sua = []
    if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"): vao = ["-loop", "1", "-framerate", str(FPS), "-i", str(f)]
    else:
        tu, den = g.get("tu", 0), g.get("den"); cham = (den - tu) / giay if g.get("vua") else g.get("cham", 1)
        dai = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout)
        dung(tu + giay * cham <= min(den or dai, dai) + .07, f"{f.name}: cần tới giây {tu + giay * cham:.2f} nhưng clip chỉ dùng được tới {min(den or dai, dai):.2f}. Lấy sớm hơn, làm chậm hơn (cham) hoặc ghép thêm đoạn")
        vao = ["-ss", str(tu), "-t", f"{min(dai - tu, giay * cham + .3):.3f}", "-i", str(f)]
        sua = [f"setpts=(PTS-STARTPTS)/{cham:.5f}", "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if g.get("noi_suy") else f"fps={FPS}"]
    if g.get("cat"): sua += [f"crop={g['cat']}", f"scale={W}:{H}:flags=lanczos"]
    if g.get("cat_chung", CAT_CHUNG): sua.append(f"crop={g.get('cat_chung', CAT_CHUNG)}")
    sua += [f"scale={W}:{H}:flags=lanczos", "setsar=1"]
    return subprocess.Popen(["ffmpeg", "-v", "error", *vao, "-an", "-vf", ",".join(sua), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)


def nguon_khung(p, c, o):
    """Lần lượt trả từng khung, nối các đoạn hình của cảnh."""
    N = round(c["dai"] * FPS); moc = [0] + [math.ceil(p.luc(c, g["het"]) * FPS - 1e-6) for g in o["hinh"][:-1]] + [N]
    dung(all(a < b for a, b in zip(moc, moc[1:])), f"{c['ma']}: mốc cắt hình không tăng dần {moc}")
    for g, a, b in zip(o["hinh"], moc, moc[1:]):
        v = mo_doan(p, g, b - a); kh = None
        for n in range(b - a):
            m = v.stdout.read(W * H * 3)
            if len(m) == W * H * 3: kh = m
            elif kh is None or n < b - a - 2: v.kill(); raise LoiKichBan(f"{c['ma']}: {g['file']} hết hình ở khung {n}/{b - a}")
            yield kh
        v.stdout.close(); v.wait()


def the(p, q):
    """Thẻ nhỏ trước/sau: cắt một ô từ clip hoặc ảnh, có chữ bên dưới."""
    v = mo_doan(p, dict(file=q["file"], tu=q.get("giay", 0)), 1); im = Image.frombytes("RGB", (W, H), v.stdout.read(W * H * 3)); v.stdout.close(); v.wait()
    a = im.crop(q["o"]).resize((330, 420), Image.LANCZOS); o = Image.new("RGBA", (354, 510), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    d.rounded_rectangle((0, 0, 353, 509), 26, fill=(255, 255, 255, 255)); o.paste(a, (12, 12)); s, _ = K.anh_tu(q["chu"], "m", 54, mau(q["mau"]), 0, 0)
    if s.width > 320: s = s.resize((320, s.height * 320 // s.width))
    o.alpha_composite(s, ((354 - s.width) // 2, 432 + (78 - s.height) // 2)); return o


def ve_canh(p, i):
    c, o = p.lich()[i], p.canh[i]; dai = c["dai"]; ra = p.tam / f"c{i}.mp4"; p.tam.mkdir(exist_ok=True); tam = p.tam / f"c{i}.dang-lam.mp4"
    giat = [q["a"] + .1 for q in c["cum"] if q["dau"]] + [p.luc(c, m) for m in o.get("rung", [])]
    tien = o.get("tien"); t_tien = p.luc(c, tien["tu"]) if tien else 0; moi = o.get("moi"); t_moi = p.luc(c, {"loi": moi["loi"]}) if moi else 0
    cac_the = [(the(p, q), q, p.luc(c, q["luc"]), p.luc(c, q.get("het"), dai)) for q in o.get("the", [])]
    r = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-threads", "3", str(tam)], stdin=subprocess.PIPE)
    for n, b in enumerate(nguon_khung(p, c, o)):
        t = n / FPS; im = Image.frombytes("RGB", (W, H), b); z, sx, sy = 1.0, 0, 0; cx, cy = W / 2, H / 2
        for g in giat:
            if 0 <= t - g < .35: k = 1 - (t - g) / .35; z += .05 * k; sx += math.sin(t * 90) * 16 * k; sy += math.cos(t * 77) * 12 * k
        if tien:
            cx, cy = tien.get("tam", (cx, cy))
            if t > t_tien: z += tien["muc"] * min(1, (t - t_tien) / tien.get("trong", dai - t_tien)) ** tien.get("mu", 1)
        if z > 1:
            w, h = W / z, H / z; x0 = min(max(0, cx - cx / z + sx), W - w); y0 = min(max(0, cy - cy / z + sy), H - h)
            im = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
        if moi and t >= t_moi:      # dòng mời giữ yên phía trên, phóng nhẹ đúng lúc đọc tới
            q = (t - c["cum"][-1]["a"]) / .2; nh = 0 if q <= 0 else K.nay(min(1, q))
            for j, txt in enumerate(moi["dong"]):
                x = (t - t_moi - .12 * j) / .22; y = moi.get("y", 235) + 85 * j
                if x > 0: K.dan(im, K.anh_tu(txt, "m", 62, (255, 221, 64), 10, 8)[0], moi.get("x", 690), y + 14 * nh * (j > 0), K.nay(min(1, x)) * (1 + .22 * nh))
        for anh, q, a, b_ in cac_the:
            if a < t < b_: K.dan(im, anh, q["x"], q["y"], .79 * K.nay(min(1, (t - a) / .22)))
        for q in c["cum"]:
            cuoi = q is c["cum"][-1]
            if q["dau"]:
                s = q["dau"]; het = p.luc(c, s.get("het"), dai)
                if not q["a"] <= t < het: continue
                k = min(1, (t - q["a"]) / .1); m = K.con_dau(s["chu"], mau(s["mau"])); ti = min(1, (W - 130) / m.width)
                K.dan(im, m, W / 2, s["y"], ti * (2.6 - 1.6 * k ** 2), s.get("goc", 4), .3 + .7 * k)
            elif q["a"] <= t < q["b"] and not (moi and cuoi): K.ve_nay(im, q, t, o["chu_y_cuoi"] if cuoi and "chu_y_cuoi" in o else o["chu_y"], "m", 92)
        r.stdin.write(im.tobytes())
    r.stdin.close(); dung(r.wait() == 0, f"{c['ma']}: ffmpeg ghi cảnh lỗi"); tam.replace(ra); return ra
