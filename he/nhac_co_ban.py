"""Hàm tổng hợp nhạc cụ bằng numpy.

Tự tổng hợp bằng numpy, không dùng nhạc có bản quyền.
- Nhịp 122 BPM, Đô trưởng, vòng hợp âm C - G - Am - F (mỗi hợp âm 1 ô nhịp).
- Có trống đều 4 phách, vỗ tay ở phách 2 và 4, hi-hat ở nửa phách.
- Bass nảy quãng tám, đàn ukulele đánh nhấn nửa phách, giai điệu marimba vào từ ô nhịp thứ 3.
Hàm chính: nhac_vui(dai) trả mảng (n, 2), SR 48000.
"""
import numpy as np

SR = 48000
rng = np.random.default_rng(122)


def t_(d):
    return np.arange(int(SR * d)) / SR


def hz(nota):
    ten = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    return 440 * 2 ** ((ten[nota[0]] + 12 * (int(nota[1:]) + 1) - 69) / 12)


def loc_cao(x, f):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[fr < f] = 0
    return np.fft.irfft(X, len(x))


def bang(x, f1, f2):
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(len(x), 1 / SR)
    X[(fr < f1) | (fr > f2)] = 0
    return np.fft.irfft(X, len(x))


def trong():
    tt = t_(0.28)
    f = 48 + 110 * np.exp(-tt * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 13)


def vo_tay():
    x = bang(rng.standard_normal(int(SR * 0.16)), 900, 5000)
    tt = t_(0.16)
    e = np.exp(-tt * 28)
    for d in (0.0, 0.011, 0.022):  # ba lớp vỗ lệch nhau cho giống tiếng vỗ tay
        e = e + np.exp(-np.clip(tt - d, 0, None) * 120) * (tt >= d) * 0.6
    return x / np.abs(x).max() * e * 0.8


def hihat():
    x = loc_cao(rng.standard_normal(int(SR * 0.05)), 7000)
    return x / np.abs(x).max() * np.exp(-t_(0.05) * 90)


def bass(f, d=0.26):
    tt = t_(d)
    x = np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(4 * np.pi * f * tt) + 0.15 * np.sin(6 * np.pi * f * tt)
    e = np.minimum(1, tt / 0.004) * np.exp(-tt * 9)
    return x * e


def uku(f, d=0.22):
    tt = t_(d)
    x = sum(np.sin(2 * np.pi * f * k * tt) / k ** 1.3 for k in range(1, 7))
    return x * np.minimum(1, tt / 0.002) * np.exp(-tt * 16)


def marimba(f, d=0.5):
    tt = t_(d)
    x = np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 4 * tt) * np.exp(-tt * 30)
    return x * np.minimum(1, tt / 0.002) * np.exp(-tt * 7)


def nhac_vui(dai):
    n = int(SR * dai)
    buf = np.zeros((n, 2))

    def dat(x, giay, gain=1.0, pan=0.0):
        i = int(giay * SR)
        if i >= n:
            return
        x = x[: n - i] * gain
        buf[i:i + len(x), 0] += x * (1 - max(0, pan))
        buf[i:i + len(x), 1] += x * (1 + min(0, pan))

    phach = 60 / 122
    vong = [("C2", ["C4", "E4", "G4"]), ("G2", ["B3", "D4", "G4"]),
            ("A2", ["A3", "C4", "E4"]), ("F2", ["A3", "C4", "F4"])]
    # giai điệu theo nửa phách (8 nốt mỗi ô nhịp), None là nghỉ
    giai = [["E5", "G5", None, "G5", "A5", "G5", "E5", None],
            ["D5", None, "D5", "E5", "G5", None, "D5", None],
            ["C5", "E5", None, "E5", "A5", "G5", "E5", "C5"],
            ["D5", "F5", None, "A5", "G5", None, "E5", None]]
    TR, VT, HH, BS = trong(), vo_tay(), hihat(), {}
    for o in range(int(dai / (4 * phach)) + 1):
        t0 = o * 4 * phach
        goc, hop = vong[o % 4]
        for b in range(4):
            dat(TR, t0 + b * phach, 0.9)
            if b in (1, 3):
                dat(VT, t0 + b * phach, 0.45, 0.1)
        for k in range(8):
            if k % 2:
                dat(HH, t0 + k * phach / 2, 0.22, 0.35)
            f = hz(goc) * (2 if k % 2 else 1)
            if f not in BS:
                BS[f] = bass(f)
            dat(BS[f], t0 + k * phach / 2, 0.5)
            if k % 2:  # ukulele đánh nhấn nửa phách
                for j, nt in enumerate(hop):
                    dat(uku(hz(nt)), t0 + k * phach / 2 + j * 0.008, 0.16, -0.3)
        if o >= 2:
            for k, nt in enumerate(giai[o % 4]):
                if nt:
                    dat(marimba(hz(nt)), t0 + k * phach / 2, 0.3, 0.25 if k % 2 else -0.05)
    fade = np.ones(n)
    fade[: int(SR * 0.6)] = np.linspace(0.4, 1, int(SR * 0.6))
    fade[-int(SR * 1.5):] *= np.linspace(1, 0, int(SR * 1.5))
    buf *= fade[:, None]
    return buf / max(1e-6, np.abs(buf).max())


if __name__ == "__main__":
    import sys
    import wave
    x = nhac_vui(float(sys.argv[1]) if len(sys.argv) > 1 else 20)
    with wave.open(sys.argv[2] if len(sys.argv) > 2 else "nhac_vui_thu.wav", "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 0.8 * 32767).astype("<i2").tobytes())
