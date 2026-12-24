"""Giọng: đọc lời bằng KorvaTTS, đổi cao độ, thêm ngạc nhiên và tiếng thở dài, rồi cho máy nghe lại để lấy giờ từng tiếng."""
import difflib, json, os, re, subprocess
from pathlib import Path
import numpy as np
from doc_kb import GOC, dung

os.environ.setdefault("HF_HOME", str(GOC / "mo-hinh")); os.environ.setdefault("HF_HUB_OFFLINE", "1")
RO_NHAT, SR = 1.15, 48000      # đọc nhanh hơn 1,15 thì để ffmpeg tăng tốc, KorvaTTS tự đọc nhanh sẽ mất âm cuối
_n = _tts = None


def doi_so(c):
    """KorvaTTS không đọc được chữ số: đổi ra chữ trước."""
    if not re.search(r"\d", c): return c
    global _n
    if _n is None:
        from sea_g2p import Normalizer
        _n = Normalizer(lang="vi")
    r = _n.normalize(c).strip(); dung(not re.search(r"\d", r), f"còn chữ số sau khi đổi: {r}. Viết hẳn ra chữ"); return r[:1].upper() + r[1:]


def tts():
    global _tts
    if _tts is None:
        from korvatts import TTS
        _tts = TTS(device="cpu", num_threads=min(6, os.cpu_count() or 4))
    return _tts


def ff(vao, ra, loc): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(vao), *(["-af", loc] if loc else []), str(ra)], check=True, stdin=subprocess.DEVNULL)


def cao_do(s, ham_f0, ham_dai=None):
    """Thay đường cao độ bằng Praat. ham_f0(giờ[], f0[]) trả f0 mới."""
    import parselmouth
    from parselmouth.praat import call
    m = call(s, "To Manipulation", .01, 110, 600); p = call(m, "Extract pitch tier"); n = call(p, "Get number of points")
    t = np.array([call(p, "Get time from index", j + 1) for j in range(n)]); h = np.array([call(p, "Get value at index", j + 1) for j in range(n)])
    if not n: return s
    q = call("Create PitchTier", "x", 0, s.duration)
    for a, b in zip(t, ham_f0(t, h)): call(q, "Add point", float(a), float(b))
    call([m, q], "Replace pitch tier")
    if ham_dai:
        r = call("Create DurationTier", "d", 0, s.duration); call(r, "Add point", s.duration / 2, ham_dai); call([m, r], "Replace duration tier")
    return call(m, "Get resynthesis (overlap-add)")


def ngac_nhien(f, w, o):
    """o = {k: nới biên độ, nang: nâng chung %, doan: [[từ tiếng, tới trước tiếng, nâng %]]}. Giữ nguyên độ dài."""
    import parselmouth
    s = parselmouth.Sound(str(f)); r = np.linspace(0, s.duration, 1000); nang = np.full(1000, o.get("nang", 2) / 100)
    for a, b, x in o.get("doan", []): nang[(r >= w[a][1] - .02) & (r < (w[b][1] if b < len(w) else 99))] = x / 100
    nang = np.convolve(np.pad(nang, 25, "edge"), np.hanning(51) / np.hanning(51).sum(), "valid")
    y = cao_do(s, lambda t, h: np.clip(np.median(h) * (h / np.median(h)) ** o.get("k", 1.12) * (1 + np.interp(t, r, nang)), 120, 580))
    y.scale_peak(min(.95, abs(s.values).max())); y.save(str(f), "WAV")


def cam_xuc(f, o, chu):
    """Tiếng thở dài, than ngắn: kéo dài, tuột cao độ, trộn hơi thở. o = {dai, f0, f1, them, hoi}."""
    import parselmouth, wave
    from scipy.signal import butter, sosfilt
    rng = np.random.default_rng(3); bang = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
    s = parselmouth.Sound(str(f)).resample(SR); x = s.values[0]; k = 480; e = np.sqrt((x[:len(x) // k * k].reshape(-1, k) ** 2).mean(1)); on = np.where(e > e.max() * .05)[0]
    s = s.extract_part(max(0, on[0] * .01 - .02), min(s.duration, on[-1] * .01 + .03)); g0, dai, them = s.duration, o["dai"], o["them"]
    y = cao_do(s, lambda t, h: (o["f0"] + (o["f1"] - o["f0"]) * t / g0) * (h / np.median(h)) ** .6, dai / g0).values[0]
    y = y / abs(y).max(); L = int((dai + them) * SR); z = np.zeros(L); n = min(L, len(y)); z[:n] = y[:n] * np.linspace(1, .55, n)
    d = them + dai * .55; q = rng.standard_normal(int(d * SR)); b = bang(q, 500, 1100) + .7 * bang(q, 1300, 2300) + .35 * bang(q, 2600, 5000); t = np.arange(len(b)) / SR
    b *= np.minimum(1, t / (d * .4)) * np.clip((d - t) / (d * .6), 0, 1) ** 1.5; z[L - len(b):] += b / abs(b).max() * o["hoi"]; z *= .7 / abs(z).max(); z[-960:] *= np.linspace(1, 0, 960)
    with wave.open(str(f), "wb") as v: v.setnchannels(1); v.setsampwidth(2); v.setframerate(SR); v.writeframes((np.clip(z, -1, 1) * 32767).astype("<i2").tobytes())
    m = np.linspace(.02, dai, len(chu) + 1); return [(c, float(m[i]), float(m[i + 1])) for i, c in enumerate(chu)]


def tach(doc): return doc.split()      # "hai_bốn" là một tiếng trên màn hình (24), đọc thành hai


def nghe(p, ds):
    """Máy nghe các câu (ghép cách nhau 0,7 giây), khớp với lời, ghi giờ từng tiếng. Trả các chỗ nghe lệch."""
    from faster_whisper import WhisperModel
    HZ = 16000; buf = [np.zeros(int(.3 * HZ), "f4")]; t = .3; vt = []; kq = []
    for f in ds:
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(p.giong / f"{f}.wav"), "-ac", "1", "-ar", str(HZ), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4")
        vt.append((f, t, len(x) / HZ)); buf += [x, np.zeros(int(.7 * HZ), "f4")]; t += len(x) / HZ + .7
    m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=min(6, os.cpu_count() or 4))
    s, _ = m.transcribe(np.concatenate(buf), language="vi", word_timestamps=True, beam_size=3, condition_on_previous_text=False)
    W = [(w.word.strip(), w.start, w.end) for g in s for w in g.words]; ch = lambda c: re.sub(r"[^\w]", "", c.lower()).replace("_", "")
    for f, a0, d in vt:
        w = [(a, b - a0, c - a0) for a, b, c in W if a0 - .35 <= (b + c) / 2 < a0 + d + .35]; loi = tach(p.cau[f]["doc"]); dung(w, f"{f}: máy không nghe thấy tiếng nào")
        a, b = [ch(x) for x in loi], [ch(x[0]) for x in w]; ra = [None] * len(a); lech = []
        for k, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if k != "equal" and "".join(a[i1:i2]) != "".join(b[j1:j2]): lech.append(f"“{' '.join(loi[i1:i2])}” nghe thành “{' '.join(x[0] for x in w[j1:j2])}”")
            if j2 > j1 and i2 > i1:
                g = np.linspace(j1, j2, i2 - i1 + 1)
                for n in range(i2 - i1): u = min(int(g[n]), j2 - 1); ra[i1 + n] = w[u][1] + (g[n] - u) * (w[u][2] - w[u][1])
        for i in range(len(ra)):
            if ra[i] is None: ra[i] = ra[i - 1] + .1 if i else 0
        ra = [float(min(max(0, x), d - .05)) for x in ra]
        (p.giong / f"{f}.json").write_text(json.dumps([(l, x, ra[i + 1] if i + 1 < len(ra) else d) for i, (l, x) in enumerate(zip(loi, ra))], ensure_ascii=False), encoding="utf-8")
        kq.append((f, d, lech))
    return kq


def lam(p, chi=None):
    """Đọc các câu mới hoặc vừa đổi (lời, giọng, tốc độ, cảm xúc). Trả danh sách (câu, giây, chỗ lệch)."""
    p.giong.mkdir(exist_ok=True); moi, kq = [], []
    for f, c in p.cau.items():
        v = p.vai[c["vai"]]; khoa = json.dumps([c, {k: v.get(k) for k in ("giong", "toc_do", "cao_do", "nhip")}], ensure_ascii=False, sort_keys=True); dau = p.giong / f"{f}.khoa"; wav = p.giong / f"{f}.wav"
        if chi and f not in chi: continue
        if not chi and wav.exists() and (p.giong / f"{f}.json").exists() and dau.exists() and dau.read_text(encoding="utf-8") == khoa: continue
        dau.unlink(missing_ok=True); (p.giong / f"{f}.json").unlink(missing_ok=True); tam = p.giong / f"{f}.tam.wav"; td = c.get("toc_do", v["toc_do"])
        w, _ = tts().synthesize(doi_so(c["doc"].replace("_", " ")), voice=v["giong"], lang="vi", speed=min(td, RO_NHAT), seed=c.get("seed", 14)); tts().save_audio(w, str(tam)); loc = []
        if td > RO_NHAT: loc.append(f"atempo={td / RO_NHAT:.4f}")
        if "cam_xuc" not in c and v.get("cao_do"): loc += ["aresample=48000", f"asetrate={int(48000 * v['cao_do'])}", "aresample=48000", "silenceremove=start_periods=1:start_threshold=-45dB", f"rubberband=tempo={v.get('nhip', 1)}"]
        ff(tam, wav, ",".join(loc)); tam.unlink()
        if "cam_xuc" in c: (p.giong / f"{f}.json").write_text(json.dumps(cam_xuc(wav, c["cam_xuc"], tach(c["doc"])), ensure_ascii=False), encoding="utf-8"); kq.append((f, c["cam_xuc"]["dai"], []))
        else: moi.append(f)
        dau.write_text(khoa, encoding="utf-8"); print("  đọc xong", f, flush=True)
    if moi:
        lan1 = nghe(p, moi); sua = [f for f in moi if p.cau[f].get("ngac_nhien")]
        for f in sua: ngac_nhien(p.giong / f"{f}.wav", p.gio(f), p.cau[f]["ngac_nhien"])
        lan2 = {f: l for f, _, l in nghe(p, sua)} if sua else {}      # nâng quá tay thì sai chữ: nghe lại bản đã nâng
        kq += [(f, d, lan2.get(f, l)) for f, d, l in lan1]
    p._am.clear(); return kq
