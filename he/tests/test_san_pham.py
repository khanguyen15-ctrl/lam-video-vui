import json, os, sys, tempfile, unittest
from pathlib import Path
from unittest import mock
G = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(G))
import san_pham as sp

CH = {"toi_thieu_da_ban": 50, "diem_toi_thieu": 4.3, "gia_tu": 25000, "gia_den": 500000, "loai_bo_tu": ["dao", "trị"], "ten_nhom": {"N": "Nhà"}, "nhom": {"N": ["chổi"]}}
L = "https://www.tiktok.com/shop/pdp/1731951113969829392"


def mon(**k): return {"ten": "Chổi quét nhà", "link": L, "gia": 58500, "da_ban": 25370, "diem": 4.5, **k}


class T(unittest.TestCase):
    def setUp(s):
        s.o = tempfile.TemporaryDirectory(); s.g = Path(s.o.name); s.p = mock.patch.object(sp, "GOC", s.g); s.p.start()
        (s.g / "cau_hinh.json").write_text(json.dumps(CH), encoding="utf-8"); s.ma = "1731951113969829392"

    def tearDown(s): s.p.stop(); s.o.cleanup()

    def nap(s, *ds): (s.g / "a.json").write_text(json.dumps(ds), encoding="utf-8"); return sp.main(["nap", str(s.g / "a.json"), "--nhom", "N"])

    def test_ma_tu_link(s):
        s.assertEqual(sp.ma_tu_link(L + "?x=1"), s.ma); s.assertEqual(sp.ma_tu_link("https://www.tiktok.com/shop/pdp/ten-hang/1731951113969829392"), s.ma)
        s.assertEqual(sp.ma_tu_link("https://shopee.vn/Choi-i.123.456?a=1"), "123-456"); s.assertEqual(sp.ma_tu_link("https://shopee.vn/product/123/456"), "123-456")
        for x in ("https://s.shopee.vn/abc", "https://vt.tiktok.com/ZSa/", "https://shopee.vn/"):
            with s.assertRaises(sp.LoiKho): sp.ma_tu_link(x)

    def test_loc(s):
        s.assertEqual(sp.hop_le(mon(), CH), ""); s.assertEqual(sp.hop_le(mon(diem=None), CH), ""); s.assertEqual(sp.hop_le(mon(ten="Đồ trang trí"), CH), "")
        for k in ({"ten": "Bộ dao bếp"}, {"gia": 9000}, {"gia": 900000}, {"da_ban": 49}, {"diem": 4.2}): s.assertTrue(sp.hop_le(mon(**k), CH), k)

    def test_cong_link(s):
        s.assertEqual(s.nap(mon()), 0); s.assertEqual(sp.main(["dung", s.ma, "x"]), 1); s.assertEqual(sp.main(["affiliate", s.ma, "--link", L]), 1); s.assertFalse(sp.kho()["san_pham"][s.ma].get("link_affiliate"))
        s.assertEqual(sp.main(["affiliate", s.ma, "--link", "https://vt.tiktok.com/ZSabc/", "--hoa-hong", "10"]), 0); s.assertEqual(sp.main(["dung", s.ma, "x"]), 0); s.assertEqual(sp.xep(sp.kho()), [])

    def test_nap_lai_giu_link_va_dau_da_dung(s):
        s.nap(mon()); sp.main(["affiliate", s.ma, "--da-them"]); sp.main(["dung", s.ma, "x"]); s.nap(mon(da_ban=30000)); p = sp.kho()["san_pham"][s.ma]
        s.assertEqual((p["da_ban"], p["da_dung"], p["da_them_gian_hang"]), (30000, "x", True))

    def test_mon_chu_kenh_chon_khong_bi_loc(s):
        s.nap(mon(gia=900000)); s.assertEqual(sp.kho()["san_pham"], {})
        s.assertEqual(sp.main(["nap", str(s.g / "a.json"), "--nhom", "N", "--khong-loc"]), 0); s.assertEqual(sp.main(["ho-so", s.ma]), 0)

    def test_chi_de_xuat_mon_co_hoa_hong(s):
        s.nap(mon()); s.assertFalse(sp.duoc_de_xuat(sp.kho()["san_pham"][s.ma]))
        s.nap(mon(hoa_hong=0)); s.assertFalse(sp.duoc_de_xuat(sp.kho()["san_pham"][s.ma]))
        s.nap(mon(hoa_hong=12)); s.nap(mon()); s.assertTrue(sp.duoc_de_xuat(sp.kho()["san_pham"][s.ma]))

    def test_y_tuong(s):
        s.nap(mon()); ra = mock.Mock(returncode=0, stderr="", stdout='x\n{"results": [{"title": "ít", "engagement": {"views": 1}}, {"title": "nhiều", "engagement": {"views": 9}}], "source_status": {"tiktok": "ok"}}')
        kt = s.g / "skills" / "last30days" / "scripts"; kt.mkdir(parents=True); (kt / "last30days.py").touch()
        with mock.patch.dict(os.environ, CLAUDE_CONFIG_DIR=str(s.g), SCRAPECREATORS_API_KEY="x"), mock.patch.object(sp.subprocess, "run", return_value=ra) as g:
            f, tt, ds = sp.y_tuong(s.ma, "chổi", "#choi", 180); s.assertEqual([x["title"] for x in ds], ["nhiều", "ít"]); s.assertTrue(f.exists()); s.assertIn("choi", g.call_args[0][0])
            ra.returncode = 1; s.assertEqual(sp.main(["y-tuong", s.ma, "chổi"]), 1)

    def test_nap_sai_khong_ghi(s): s.assertEqual(s.nap(mon(), mon(gia="58k")), 1); s.assertFalse((s.g / "kho.json").exists())

    def test_ho_so_khong_ghi_de(s):
        s.nap(mon(diem=None)); sp.main(["ho-so", s.ma]); f = s.g / "ho-so" / f"{s.ma}.md"; s.assertIn("chưa rõ", f.read_text(encoding="utf-8")); f.write_text("đã điền", encoding="utf-8"); sp.main(["ho-so", s.ma]); s.assertEqual(f.read_text(encoding="utf-8"), "đã điền")

    def test_anh_hong_khong_dung(s):
        s.nap(mon(anh="https://a.b/c.webp"))
        with mock.patch.object(sp.urllib.request, "urlopen", side_effect=OSError): s.assertEqual(sp.main(["ho-so", s.ma]), 0)
        s.assertFalse((s.g / "ho-so" / f"{s.ma}.jpg").exists())

    def test_tim_khong_co_khoa(s):
        with mock.patch.dict(os.environ), mock.patch.object(Path, "home", return_value=s.g):
            os.environ.pop("SCRAPECREATORS_API_KEY", None); s.assertEqual(sp.main(["tim"]), 1); d = s.g / ".config" / "last30days"; d.mkdir(parents=True)
            (d / ".env").write_text("# SCRAPECREATORS_API_KEY=cu\nSCRAPECREATORS_API_KEY=moi123\n", encoding="utf-8"); s.assertEqual(sp.doc_khoa(), "moi123")

    def test_doc_ket_qua_tim(s):
        r = {"success": True, "products": [{"product_id": s.ma, "title": "Chổi", "product_price_info": {"sale_price_decimal": "58500"}, "sold_info": {"sold_count": 99}, "rate_info": {"score": 4.5}}]}
        k = {"san_pham": {}}; s.assertEqual(sp.them(k, sp.doc_ket_qua_tim(r), "N", CH), (1, [])); s.assertEqual(k["san_pham"][s.ma]["gia"], 58500)
        with s.assertRaises(sp.LoiKho): sp.doc_ket_qua_tim({"error": "x"})


@unittest.skipUnless((G.parent / "cai_dat.ps1").exists(), "chỉ kiểm kho gốc trong gói, không kiểm kho chủ kênh đang dùng")
class KhoDiKem(unittest.TestCase):
    def test_kho_goi_qua_duoc_bo_loc(s):
        g = G.parent / "san-pham"; ch, k = (json.loads((g / f).read_text(encoding="utf-8")) for f in ("cau_hinh.json", "kho.json"))
        s.assertEqual([p["ten"] for p in k["san_pham"].values() if sp.hop_le(p, ch) and not p.get("da_dung")], []); s.assertEqual(set(ch["nhom"]), set(ch["ten_nhom"]))


if __name__ == "__main__": unittest.main()
