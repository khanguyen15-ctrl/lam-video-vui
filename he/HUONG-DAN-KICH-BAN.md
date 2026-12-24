# kich_ban.json viết thế nào

Mở `mau/cai-men/kich_ban.json` song song khi đọc. Lệnh `vui.py kiem` báo chỗ sai.

## Đầu file

| Ô | Nghĩa |
|---|---|
| `link_affiliate` / `da_them_gian_hang` | Phải có một trong hai, lấy từ chủ kênh. Link `/shop/pdp/` không tính |
| `gan_san_pham` | `false` cho phim chỉ chia sẻ, không bán |
| `duyet.loi`, `duyet.khung` | Ngày chủ kênh duyệt. Chỉ điền khi chủ kênh nói duyệt |
| `vai` | Mỗi vai: `ten`, `giong`, `toc_do`, `mau` [đỏ, lục, lam] của từ nhấn; mèo con thêm `cao_do` 1.45, `nhip` 0.88 |
| `caption`, `chu_bia` | Dùng khi đăng |

## `cau`: lời đọc

`"a4": {"vai": "men", "doc": "Tưởng được cưng, ai dè bị nhét vô túi!", "ngac_nhien": {"k": 1.18, "nang": 3, "doan": [[3, 9, 10]]}}`

- Mỗi cụm cách nhau bằng dấu cách là một tiếng, **đánh số từ 0**. Số viết ra chữ. Hai tiếng hiện chung một chữ thì nối gạch dưới: đọc `hai_bốn`, chữ hiện `24`.
- `ngac_nhien`: `k` nới biên độ (1,1 nhẹ; 1,35 hết cỡ), `nang` nâng cả câu bao nhiêu %, `doan` là [từ tiếng, tới trước tiếng, nâng %]. Trên 18% hoặc `k` trên 1,35 dễ sai chữ.
- `cam_xuc`: tiếng than ngắn, đọc bình thường rồi kéo dài, tuột giọng, trộn hơi. Chép nguyên của câu `hay` (Hầy) hoặc `troi` (Trời ơi).
- Tiếng ngắn một chữ đứng riêng dễ đọc sai: viết chung một câu ("Khoan. Tui chờ…") rồi cắt bằng `tieng`.

## `canh`: từng cảnh

| Ô | Nghĩa |
|---|---|
| `hinh` | Danh sách đoạn hình. `file`; `tu` giây bắt đầu trong clip; `cham` 0,6 là chậm còn 60%; `het` là mốc chuyển sang đoạn kế. `cat` "rộng:cao:trái:trên" theo điểm ảnh gốc để cắt cận. `den` + `vua: true` co đoạn cho vừa khít. `noi_suy: true` làm mượt khi chậm, chỉ dùng cho cảnh không có bàn tay và chạy lâu (vài phút một cảnh) |
| `loi` | `cau` nào, `lang` giây nghỉ trước câu, `chu` hiện trên hình: `|` ngắt dòng, `*từ*` là từ nhấn. `tieng: [0, 1]` chỉ lấy tiếng 0 |
| `loi[].dau` | Con dấu, đóng ở cụm chữ VIẾT HOA HẾT: `chu`, `mau` (do, xanh, cam), `goc` nghiêng, `y`, `het` tắt sớm, `ting` tiếng chuông, `to` độ to tiếng đóng (0 là tắt) |
| `chu_y`, `chu_y_cuoi` | Chiều cao dòng chữ (0 trên, 1920 dưới). Giữ trong 200–1500, tránh mặt và sản phẩm |
| `duoi` | Giây giữ hình sau câu cuối, mặc định 0,65. Cảnh cuối 1,2 |
| `tien` | Tiến chậm vào: `tu` mốc, `muc` 0,08, `tam` [x, y] |
| `the` | Thẻ nhỏ TRƯỚC/SAU, `o` là ô cắt [trái, trên, phải, dưới] |
| `moi` | Dòng mời bấm giỏ, đặt ở cảnh trước cảnh lật |
| `rung`, `tieng_dong` | Rung hình tại mốc; tiếng: hut, xep, khoa, tho, vut, tung, ting, cop, boc, go |

**Mốc giờ** ghi một trong ba kiểu: `{"giay": 1.0}` · `{"loi": 1}` đầu câu thứ hai của cảnh · `{"loi": 0, "tieng": 6}` lúc hiện chữ thứ bảy. Thêm `"lech": -0.05` để sớm hơn. Muốn đổi hình đúng lúc chữ cũ tắt thì dùng mốc `tieng` không kèm `lech`. Mốc bám theo giọng nên đổi giọng không phải canh lại.

`nhac`: `doi_canh` là cảnh nhạc đổi sang vui, `nin` là chỗ nhạc im cho hành động bất ngờ. Cảnh cuối nhạc tự tắt.
