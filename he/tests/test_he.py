import json, shutil, sys, tempfile, unittest
from pathlib import Path
G = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(G))
from unittest import mock
import doc_kb, vui

MAU = G / "mau" / "cai-men"


class T(unittest.TestCase):
    def setUp(s):
        s.o = tempfile.TemporaryDirectory(); s.tm = Path(s.o.name) / "phim"; s.tm.mkdir(); shutil.copytree(MAU / "giong", s.tm / "giong"); s.d = json.loads((MAU / "kich_ban.json").read_text(encoding="utf-8"))

    def tearDown(s): s.o.cleanup()

    def phim(s): (s.tm / "kich_ban.json").write_text(json.dumps(s.d, ensure_ascii=False), encoding="utf-8"); return doc_kb.Phim(s.tm)

    def loi(s): return " ".join(doc_kb.kiem(s.phim())[0])

    def test_thieu_link_thi_chan(s): s.assertIn("link affiliate", s.loi())

    def test_link_thuong_van_chan(s): s.d["link_affiliate"] = "https://www.tiktok.com/shop/pdp/123"; s.assertIn("link affiliate", s.loi())

    def test_co_link_thi_qua(s): s.d["link_affiliate"] = "https://vt.tiktok.com/ZSabc123/"; s.assertEqual(s.loi(), "")

    def test_da_them_gian_hang_thi_qua(s): s.d["da_them_gian_hang"] = True; s.assertEqual(s.loi(), "")

    def test_cum_cam(s):
        for x in ("giá 99k", "loại tốt nhất", "chỉ 120.000 đồng"): s.d["caption"] = x; s.assertIn("cụm không dùng", s.loi(), x)

    def test_thieu_loi_moi(s): s.d["canh"][5].pop("moi"); s.assertIn("giỏ hàng", s.loi())

    def test_chu_lech_loi(s):
        s.d["canh"][0]["loi"][0]["chu"] = "Tui là|ĐUỔI KHỎI TỦ!"
        with s.assertRaises(doc_kb.LoiKichBan): s.phim().lich()

    def test_lich_phim_mau(s):
        L = s.phim().lich(); s.assertAlmostEqual(L[-1]["t0"] + L[-1]["dai"], 33.133, delta=.05); s.assertEqual([round(c["dai"], 2) for c in L], [5.47, 5.77, 4.07, 2.53, 4.73, 5.67, 4.9])

    def test_chua_cham_thi_khong_xuat(s):
        s.d["da_them_gian_hang"] = True; s.phim()
        with s.assertRaises(doc_kb.LoiKichBan): vui.main(["xuat", str(s.tm)])

    def test_phim_moi_can_khoa(s):
        moi = Path(s.o.name) / "moi"
        with mock.patch("san_pham.doc_khoa", return_value=None), s.assertRaises(doc_kb.LoiKichBan): vui.main(["moi", str(moi)])
        s.assertFalse(moi.exists())
        with mock.patch("san_pham.doc_khoa", return_value="x"): s.assertEqual(vui.main(["moi", str(moi)]), 0)

    def test_cham_chua_ket_luan_thi_cong_dong(s):
        s.d["da_them_gian_hang"] = True; s.phim(); (s.tm / "cham" / "vong-1").mkdir(parents=True); (s.tm / "video_cam.mp4").write_bytes(b"x"); s.assertEqual(vui.main(["xuat", str(s.tm)]), 1)


if __name__ == "__main__": unittest.main()
