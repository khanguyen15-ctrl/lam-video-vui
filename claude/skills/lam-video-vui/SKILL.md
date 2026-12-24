---
name: lam-video-vui
description: Làm trọn một video dọc 20–35 giây kiểu tiểu phẩm vui bán hàng cho TikTok, Shopee Video - từ chọn sản phẩm, link affiliate, lời, khung hình, clip, dựng, chấm hình, tới bản đăng và caption. Dùng khi chủ kênh nói "làm video vui", "làm video cho sản phẩm này", "làm tiếp video", "giữ concept cái mền", hoặc gửi link affiliate. Có 3 chỗ dừng chờ chủ kênh duyệt - lời, khung hình, bản cuối. Không tự đăng.
---

# lam-video-vui

Thư mục hệ: `{{GOC}}`. Chạy lệnh trong PowerShell:

```powershell
$PY = "{{GOC}}\he\.venv\Scripts\python.exe"; & $PY -X utf8 "{{GOC}}\he\vui.py" <lệnh> "{{GOC}}\phim\<ngày>-<tên>"
```

Lần đầu trong ngày, chạy `{{GOC}}\he\kiem_may.py`. Lần đầu làm việc, xem phim mẫu `{{GOC}}\he\mau\cai-men` (kich-ban.md, kich_ban.json, vài khung của BAN-DUYET.mp4): phim mới phải ngang mức đó.

## Các bước

1. **Sản phẩm và link affiliate.** Theo skill `tim-san-pham`. Chưa có món: làm từ bước gom, chọn món. Đã có link affiliate: làm thẳng bước hồ sơ. Chưa có link affiliate, hoặc chủ kênh chưa xác nhận đã thêm vào gian hàng, thì dừng ở đây. Xong bước này phải có hồ sơ với ít nhất 2 điểm mạnh có bằng chứng.
2. **Lời.** Theo skill `viet-kich-ban-vui`. Tạo phim bằng lệnh `moi`, điền `kich_ban.json` theo `{{GOC}}\he\HUONG-DAN-KICH-BAN.md`, rồi `giong` → `lich` → `nghe-thu`. Gửi bảng lời và `nghe-thu.mp3`. **DỪNG 1: chờ duyệt lời.** Duyệt xong mới ghi ngày vào `duyet.loi`.
3. **Khung hình.** Theo `{{GOC}}\so-tay\ve-khung-va-clip.md` phần A. Gửi bảng khung. **DỪNG 2: chờ duyệt khung và số tín dụng Flow.** Ghi `duyet.khung`.
4. **Clip.** Phần B cùng sổ tay. Xem hết từng clip, chọn đoạn tốt.
5. **Dựng câm.** `cam` (cả phim mất vài phút, chạy nền; sửa một cảnh thì `cam <phim> S5`). Trích khung ở từng cảnh, tự xem: chữ có đè mặt hay sản phẩm không, có khớp lời không.
6. **Chấm hình.** `cham`, rồi giao agent `art-director` thư mục vừa tạo. Chưa đạt 80 thì sửa đúng lỗi nêu ra, dựng lại, chấm vòng mới. Tối đa 3 vòng; sau đó đưa chủ kênh quyết định. Không tự chấm thay agent, không sửa `cham.json`.
7. **Ghép tiếng.** `am` rồi `xuat`. Cổng đóng thì quay lại bước 5.
8. **Giao.** Gửi bản nhẹ để xem, bản đầy đủ để đăng, caption, chữ bìa, link affiliate, điểm hình, chỗ còn yếu. **DỪNG 3: chờ duyệt bản cuối.** Chủ kênh tự đăng, tự gắn giỏ hàng, bật nhãn nội dung AI. Thêm một dòng vào `nhat-ky-video.md`.
9. **Ghi học.** Mỗi góp ý ghi vào `so-hoc-kich-ban.md` (lời, giọng) hoặc `so-hoc-art-director.md` (hình).

## Giữ đúng

- Thu không nói, không nhép miệng. Mặt trẻ em thì hỏi trước. Mèo không ở gần hay trong túi nhựa.
- Mỗi điểm mạnh nói ra phải thấy bằng hình đúng lúc đó.
- Chỉ sửa cảnh, câu được góp ý. Phần đã duyệt giữ nguyên.
- Đổi lời thì chạy lại `giong`, `lich`, rồi dựng lại **tất cả** cảnh, vì giờ các cảnh sau đổi theo.
- Hai lần liền không sửa được cùng một lỗi thì nói thật với chủ kênh, đưa cách khác.
- Không tự tiêu tín dụng ngoài số đã đồng ý. Không tự đăng. Không nhập mật khẩu, không vượt captcha hay chặn khu vực.
