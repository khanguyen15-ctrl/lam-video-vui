# Giọng và nhịp

Máy đọc: KorvaTTS (Apache 2.0, chạy trên máy, không tốn tiền). Nữ: `quynh_nhu`, `ngoc_huyen`, `khanh_vy`, `bao_kim`, `phuong_linh`. Nam: `thanh_phong`, `quang_huy`, `hoang_nam`, `gia_bao`, `huu_dat`.

| Vai | Giọng | Thông số | Trạng thái |
|---|---|---|---|
| Đồ vật, cây kể chuyện (nữ) | `quynh_nhu` | `toc_do` 1.79 | Đã duyệt |
| Mèo con | `bao_kim` | `toc_do` 1.1, `cao_do` 1.45, `nhip` 0.88 | Đã duyệt |
| Vai nam | `thanh_phong` | `toc_do` 1.5 | Đã duyệt ở phim khác |

- Nhanh ở trong câu, giữ khoảng nghỉ: giữa hai câu 0,55–0,75 giây, quanh tiếng than 0,25–0,5 giây, trước "Khoan." 1,2 giây, sau "Khoan." 0,7 giây.
- Máy đọc tối đa 1,15 rồi ffmpeg tăng tốc phần còn lại. Bắt KorvaTTS đọc nhanh hơn sẽ mất âm cuối.
- Sau khi đọc, máy tự nghe lại và báo chỗ LỆCH. "biểu" thay "vậy", "hai tư" thay "hai bốn", sai dấu câu là do máy nghe. Lời sai nghĩa thật ("trừ lương" thành "trường lương") thì hạ `toc_do` hoặc đổi chữ.
- Lời miền Nam: tui, cái mền, vô, coi, nghen, hà, hết trơn, ai dè, hồi nãy. Mỗi câu một hai từ là đủ.
- Bản cuối khoảng −13 LUFS, đỉnh dưới −1 dBFS. Giọng luôn nổi hơn nhạc.
- Rủi ro cần biết: tác giả KorvaTTS chưa công bố giọng gốc thu từ ai và người đọc đã đồng ý ra sao. Giấy phép cho dùng thương mại, nhưng nếu sau này có khiếu nại thì phải thay giọng.
- Không nhái giọng người thật khi chưa được người đó đồng ý.
