"""Kho sản phẩm để chọn làm video: lọc, xếp hạng, hồ sơ nghiên cứu, cổng link affiliate. Không cần khóa nào.

  python san_pham.py xem [--nhom N] [--top 10]      bảng xếp theo số đã bán, bỏ món đã dùng hoặc đã loại
  python san_pham.py xem --de-xuat                  chỉ món đã thấy có hoa hồng: chỉ nhóm này được đưa chủ kênh chọn
  python san_pham.py nap <file.json> --nhom N       nhập món Claude đọc được trên trình duyệt
  python san_pham.py ho-so <mã>                     tạo hồ sơ nghiên cứu để điền, tải ảnh hàng nếu kho có
  python san_pham.py y-tuong <mã> "<loại hàng>" [--hashtag viet-lien] [--ngay 180]   video TikTok cùng loại (skill last30days)
  python san_pham.py affiliate <mã> [--link URL] [--hoa-hong 10] [--da-them]   ghi điều chủ kênh báo
  python san_pham.py dung <mã> <tên phim>           đánh dấu đã làm (chưa có link affiliate thì từ chối)
  python san_pham.py loai <mã> <lý do>              không đưa ra lại
  python san_pham.py tim [--nhom N]                 TÙY CHỌN: tìm hàng loạt trên TikTok Shop qua ScrapeCreators,
                                                    cần khóa ScrapeCreators (chủ kênh chạy dat_khoa.ps1)
Dữ liệu nằm ở thư mục san-pham cạnh he: cau_hinh.json (nhóm, từ khóa, mức lọc), kho.json, ho-so/.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

GOC = Path(os.environ.get("KHO_SAN_PHAM") or Path(__file__).resolve().parent.parent / "san-pham")
LINK_AFF = re.compile(r"https?://(vt\.tiktok\.com|s\.shopee\.vn)/\w+", re.I)


class LoiKho(Exception): pass


def doc(ten, md=None):
    f = GOC / ten
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    if md is None: raise LoiKho(f"thiếu {f}, chạy lại cai_dat.ps1")
    return md


def kho(): return doc("kho.json", {"lam_moi": None, "san_pham": {}})


def ghi(k):
    tam = GOC / "kho.json.tam"; tam.write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8"); tam.replace(GOC / "kho.json")


def ma_tu_link(link):
    """Mã món từ link thường. Link rút gọn không dùng được: mở ra có thể tính là một lượt bấm affiliate."""
    if LINK_AFF.search(link): raise LoiKho(f"{link}: đây là link affiliate, cần link sản phẩm thường")
    for mau in (r"/pdp/(?:[^/?#]+/)?(\d{8,})", r"-i\.(\d+)\.(\d+)", r"/product/(\d+)/(\d+)"):
        m = re.search(mau, link)
        if m: return "-".join(m.groups())
    raise LoiKho(f"không đọc được mã món từ link: {link}")


def hop_le(p, ch):
    """Lý do loại, rỗng là giữ. Điểm trống (món mới) vẫn giữ để người xem tự cân nhắc."""
    ten = p["ten"].lower()
    for t in ch["loai_bo_tu"]:
        if re.search(rf"(?<!\w){re.escape(t)}(?!\w)", ten): return f"loại hàng không làm ({t})"
    if not ch["gia_tu"] <= p["gia"] <= ch["gia_den"]: return "ngoài khoảng giá"
    if p["da_ban"] < ch["toi_thieu_da_ban"]: return "bán ít"
    if p.get("diem") and p["diem"] < ch["diem_toi_thieu"]: return "điểm thấp"
    return ""


def them(k, ds, nhom, ch, loc=True):
    giu, bo = 0, []
    if nhom not in ch["nhom"]: raise LoiKho(f"nhóm {nhom} chưa có trong cau_hinh.json, đang có: {', '.join(ch['nhom'])}")
    for i, p in enumerate(ds, 1):
        try:
            q = {"id": ma_tu_link(p["link"]), "ten": str(p["ten"]).strip(), "gia": float(p["gia"]), "da_ban": int(p["da_ban"]), "diem": float(p["diem"]) if p.get("diem") else None}
        except (KeyError, TypeError, ValueError) as e: raise LoiKho(f"món thứ {i} thiếu hoặc sai ô (cần ten, link, gia, da_ban là số): {e}")
        ly = hop_le(q, ch) if loc else ""
        if ly: bo.append((q["ten"][:50], ly)); continue
        cu = k["san_pham"].get(q["id"], {})
        if p.get("hoa_hong") is not None: q["hoa_hong"] = float(p["hoa_hong"])
        k["san_pham"][q["id"]] = {**cu, **q, "nhom": cu.get("nhom", nhom), "shop": p.get("shop") or cu.get("shop"), "anh": p.get("anh") or cu.get("anh"), "link": p["link"].split("?")[0], "doc_ngay": date.today().isoformat()}
        giu += 1
    k["lam_moi"] = date.today().isoformat(); return giu, bo


def xep(k, nhom=None): return sorted((p for p in k["san_pham"].values() if (not nhom or p["nhom"] == nhom) and not p.get("da_dung") and not p.get("loai")), key=lambda p: -p["da_ban"])


def lay(k, ma):
    if ma not in k["san_pham"]: raise LoiKho(f"không có món {ma} trong kho")
    return k["san_pham"][ma]


def co_link(p): return bool(p.get("da_them_gian_hang") or LINK_AFF.search(p.get("link_affiliate") or ""))


def duoc_de_xuat(p): return (p.get("hoa_hong") or 0) > 0 or co_link(p)


def doc_ket_qua_tim(r):
    """Kết quả /v1/tiktok/shop/search của ScrapeCreators → danh sách món thô."""
    if not isinstance(r, dict) or not r.get("success"): raise LoiKho(f"ScrapeCreators báo lỗi: {str(r)[:200]}")
    ra = []
    for p in r.get("products") or []:
        g = p.get("product_price_info") or {}
        ra.append({"ten": p.get("title") or "", "gia": g.get("sale_price_decimal") or 0, "da_ban": (p.get("sold_info") or {}).get("sold_count") or 0, "diem": (p.get("rate_info") or {}).get("score"),
                   "shop": (p.get("seller_info") or {}).get("shop_name"), "anh": ((p.get("image") or {}).get("url_list") or [None])[0], "link": (p.get("seo_url") or {}).get("canonical_url") or f"https://www.tiktok.com/shop/pdp/{p['product_id']}"})
    return ra


def doc_khoa():
    """Khóa dùng chung với skill last30days: biến môi trường trước, rồi ~/.config/last30days/.env."""
    if os.environ.get("SCRAPECREATORS_API_KEY"): return os.environ["SCRAPECREATORS_API_KEY"]
    f = Path.home() / ".config" / "last30days" / ".env"
    m = re.search(r"^\s*SCRAPECREATORS_API_KEY\s*=\s*[\"']?([^\s\"'#]+)", f.read_text(encoding="utf-8-sig"), re.M) if f.exists() else None
    return m and m.group(1)


def tim(tu_khoa):
    khoa = doc_khoa()
    if not khoa: raise LoiKho("chưa có khóa ScrapeCreators, chủ kênh chạy dat_khoa.ps1. Không bắt buộc: đọc món trên trình duyệt rồi dùng lệnh nap")
    u = "https://api.scrapecreators.com/v1/tiktok/shop/search?" + urllib.parse.urlencode({"query": tu_khoa, "region": "VN"})
    with urllib.request.urlopen(urllib.request.Request(u, headers={"x-api-key": khoa}), timeout=90) as r: return doc_ket_qua_tim(json.loads(r.read().decode("utf-8")))


def tai_anh(p):
    """Ảnh hàng để Claude xem và làm mẫu khi vẽ. Link ảnh của sàn có thể hết hạn: hỏng thì báo, không dừng."""
    f = GOC / "ho-so" / f"{p['id']}.jpg"
    if f.exists(): return f
    if not (p.get("anh") or "").startswith("https://"): return None
    try:
        import io
        from PIL import Image
        with urllib.request.urlopen(urllib.request.Request(p["anh"], headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r: Image.open(io.BytesIO(r.read(20_000_000))).convert("RGB").save(f, quality=95)
        return f
    except Exception: return None


def y_tuong(ma, loai, hashtag, ngay):
    """Tìm video cùng loại bằng last30days, lưu ho-so/<mã>-tiktok.json. Chỉ để lấy ý, không nói gì về hoa hồng."""
    ma_skill = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "skills" / "last30days" / "scripts" / "last30days.py"
    if not ma_skill.exists(): raise LoiKho("chưa có skill last30days, chạy lại cai_dat.ps1")
    if not doc_khoa(): raise LoiKho("chưa có khóa ScrapeCreators, chủ kênh chạy dat_khoa.ps1. Bỏ qua bước này vẫn làm video được")
    lenh = [sys.executable, "-X", "utf8", str(ma_skill), loai, "--search", "tiktok", "--quick", "--days", str(ngay), "--emit", "json"] + (["--tiktok-hashtags", hashtag.lstrip("#")] if hashtag else [])
    try: r = subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: raise LoiKho("last30days chạy quá 4 phút")
    if r.returncode or "{" not in r.stdout: raise LoiKho(f"last30days lỗi: {r.stderr[-300:]}")
    d = json.loads(r.stdout[r.stdout.index("{"):]); tt = (d.get("source_status") or {}).get("tiktok")
    f = GOC / "ho-so" / f"{ma}-tiktok.json"; f.parent.mkdir(exist_ok=True); f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return f, tt, sorted(d.get("results") or [], key=lambda x: -((x.get("engagement") or {}).get("views") or 0))


HO_SO = """# Hồ sơ: {ten}

- Mã {id} · nhóm {nhom} · shop {shop}
- Link thường: {link}
- Giá {gia:,.0f}đ, đã bán {da_ban:,}, điểm {diem} (đọc {doc_ngay}). Chỉ để chọn món, không đưa vào video.
- Link affiliate, hoa hồng: xem kho.json, chủ kênh cung cấp

Mỗi ý ghi một nguồn. Không tìm được thì ghi "chưa xác minh" và không đưa vào lời.

## 1. Món này là gì, trong hộp có gì, cỡ nào

## 2. Điểm mạnh có bằng chứng (ít nhất 2, tối đa 4)

| Điểm mạnh | Bằng chứng (tên hàng, ảnh, trang hãng, đánh giá) | Thấy bằng hình thế nào |
|---|---|---|

## 3. Điểm chưa tốt, ai không nên mua

## 4. Người mua: 3 nỗi lo hoặc mong muốn, 3 câu hay hỏi (trích thật, kèm nguồn)

## 5. Cách dùng đúng, lỗi hay gặp (nguồn chuyên ngành, kèm link)

## 6. Câu không được nói

## 7. Ý chuyện: vật nào biết nói, nó muốn gì hoặc sợ gì, cú lật

## 8. Kết luận: làm / đổi món, vì sao
"""


def main(a=None):
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest="l", required=True)
    s = S.add_parser("xem"); s.add_argument("--nhom"); s.add_argument("--top", type=int, default=10); s.add_argument("--de-xuat", action="store_true")
    s = S.add_parser("nap"); s.add_argument("file"); s.add_argument("--nhom", required=True); s.add_argument("--khong-loc", action="store_true", help="món chủ kênh tự chọn: vẫn nhập dù ngoài mức lọc")
    s = S.add_parser("ho-so"); s.add_argument("ma")
    s = S.add_parser("y-tuong"); s.add_argument("ma"); s.add_argument("loai"); s.add_argument("--hashtag"); s.add_argument("--ngay", type=int, default=180)
    s = S.add_parser("affiliate"); s.add_argument("ma"); s.add_argument("--link"); s.add_argument("--hoa-hong", type=float); s.add_argument("--da-them", action="store_true")
    s = S.add_parser("dung"); s.add_argument("ma"); s.add_argument("phim")
    s = S.add_parser("loai"); s.add_argument("ma"); s.add_argument("ly_do")
    s = S.add_parser("tim"); s.add_argument("--nhom")
    a = P.parse_args(a)
    try:
        k, ch = kho(), doc("cau_hinh.json")
        if a.l == "xem":
            for n, ten in ch["ten_nhom"].items():
                if a.nhom and a.nhom != n: continue
                print(f"\n== {n}: {ten}")
                for p in [p for p in xep(k, n) if duoc_de_xuat(p) or not a.de_xuat][:a.top]:
                    hh = f" · hoa hồng {p['hoa_hong']:g}%" if p.get("hoa_hong") is not None else "" if co_link(p) else " · CHƯA KIỂM HOA HỒNG"
                    print(f"{p['id']} · bán {p['da_ban']:,} · {p['diem'] or 'chưa có'} điểm · {p['gia']:,.0f}đ{hh}{' · CÓ LINK' if co_link(p) else ''} · đọc {p['doc_ngay']}\n   {p['ten'][:90]}\n   {p['link']}")
            return 0
        if a.l == "nap":
            giu, bo = them(k, json.loads(Path(a.file).read_text(encoding="utf-8-sig")), a.nhom, ch, not a.khong_loc); ghi(k); print(f"giữ {giu}, loại {len(bo)}")
            for t, ly in bo: print(f"  loại: {t} → {ly}")
        elif a.l == "ho-so":
            p = lay(k, a.ma); f = GOC / "ho-so" / f"{a.ma}.md"; f.parent.mkdir(exist_ok=True)
            if not f.exists(): f.write_text(HO_SO.format(**{**p, "shop": p.get("shop") or "chưa rõ", "diem": p["diem"] or "chưa có"}), encoding="utf-8")
            print(f); print(tai_anh(p) or "chưa có ảnh hàng: xin chủ kênh chụp từ app")
        elif a.l == "y-tuong":
            lay(k, a.ma); f, tt, ds = y_tuong(a.ma, a.loai, a.hashtag, a.ngay); print(f"{len(ds)} video, trạng thái TikTok: {tt} · lưu {f}")
            for x in ds: e = x.get("engagement") or {}; print(f"{x.get('published_at')} · {e.get('views') or 0:,} xem · {e.get('likes') or 0:,} thích · {e.get('comments') or 0:,} bình luận\n   {(x.get('title') or '')[:150]}\n   {x.get('url')}")
        elif a.l == "affiliate":
            p = lay(k, a.ma)
            if a.link:
                if not LINK_AFF.fullmatch(a.link.split("?")[0].rstrip("/")): raise LoiKho("không phải link affiliate (vt.tiktok.com/… hoặc s.shopee.vn/…)")
                p["link_affiliate"] = a.link
            if a.hoa_hong is not None: p["hoa_hong"] = a.hoa_hong
            if a.da_them: p["da_them_gian_hang"] = True
            ghi(k); print("đủ điều kiện làm video" if co_link(p) else "đã ghi, vẫn thiếu link affiliate")
        elif a.l == "dung":
            p = lay(k, a.ma)
            if not co_link(p): raise LoiKho("món này chưa có link affiliate, chưa làm video")
            p["da_dung"] = a.phim; ghi(k); print("đã đánh dấu")
        elif a.l == "loai": lay(k, a.ma)["loai"] = a.ly_do; ghi(k); print("đã loại")
        elif a.l == "tim":
            for n, tks in ch["nhom"].items():
                if a.nhom and a.nhom != n: continue
                for tk in tks: giu, bo = them(k, tim(tk), n, ch); ghi(k); print(f"{n} · {tk}: giữ {giu}, loại {len(bo)}", flush=True); time.sleep(1)
        return 0
    except (LoiKho, OSError, json.JSONDecodeError) as e: print("DỪNG:", e); return 1


if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8"); sys.exit(main())
