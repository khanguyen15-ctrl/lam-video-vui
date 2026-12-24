# Làm video vui bằng Claude Code

Gói này cài cho Claude Code trên máy Windows khác cách làm video vui kiểu "cái mền bị đuổi khỏi tủ". Phim mẫu đã duyệt: [BAN-DUYET.mp4](he/mau/cai-men/BAN-DUYET.mp4).

## Quy trình

| Bước | Làm gì | Ai quyết |
|---|---|---|
| 1. Ngách | Xem nhu cầu, mùa, rủi ro, chọn nhóm hàng | Chủ kênh chốt |
| 2. Tìm sản phẩm | Gom món bán chạy, lọc, kiểm hoa hồng, chỉ đưa 2–4 món có hoa hồng kèm ý chuyện | Chủ kênh chọn |
| 3. Link affiliate | Lấy link của món đã chọn. Chưa có link thì dừng | Chủ kênh lấy |
| 4. Hồ sơ | Điểm mạnh có bằng chứng, nỗi lo người mua, cách dùng, câu không được nói; xem video TikTok cùng loại bằng `last30days` để lấy ý | Claude |
| 5. Lời và giọng | Tiểu phẩm 20–35 giây, bản nghe thử | **Duyệt 1** |
| 6. Khung hình | Vẽ khung, báo số tín dụng | **Duyệt 2** |
| 7. Clip, dựng, chấm hình | Bản câm phải đạt 80/100 mới ghép tiếng | Agent `art-director` |
| 8. Bản cuối | Video, caption, chữ bìa | **Duyệt 3**, tự đăng |
| 9. Đo | Xem, bấm, đơn, hoa hồng sau 3 và 7 ngày | Chủ kênh đọc số |

## Máy và tài khoản cần có

| Cần | Để làm gì | Ai làm |
|---|---|---|
| Windows 10/11, nên có RAM 16 GB, trống 15 GB | Chạy máy dựng, không cần card đồ họa | Có sẵn |
| Claude Code đã đăng nhập | Người điều phối | Anh/chị |
| Tài khoản ChatGPT dùng được Codex | Vẽ khung hình | Anh/chị đăng nhập |
| Tài khoản Google có tín dụng Flow | Tạo clip. Phim mẫu 7–8 clip, 10 tín dụng một clip | Anh/chị đăng nhập |
| Chrome và tiện ích Claude in Chrome | Để Claude thao tác trên Flow | Anh/chị cài, đăng nhập |
| Tài khoản GitHub xem được repo này | Tải gói về | Anh/chị đăng nhập |
| Tài khoản ScrapeCreators của riêng mình (bắt buộc) | Tìm hàng, xem video TikTok cùng loại | Anh/chị đăng ký, tự nhập khóa |
| TikTok Affiliate hoặc Shopee Affiliate của kênh | Đọc hoa hồng, lấy link gắn vào video | Anh/chị đăng nhập, lấy link |

Python, ffmpeg, Node, Codex CLI, giọng đọc, máy nghe, skill và agent do bộ cài lo.

## Bốn bước

1. Đăng nhập GitHub trên trình duyệt, mở trang repo này, bấm **Code → Download ZIP**, giải nén vào `C:\lam-video-vui`. Máy đã có Git và đã đăng nhập GitHub thì dùng lệnh:

   ```powershell
   git clone https://github.com/khanguyen15-ctrl/lam-video-vui.git C:\lam-video-vui
   ```

2. Mở Claude Code ở thư mục vừa tải (thư mục có file `cai_dat.ps1`), dán câu này:

   > Đọc CAI-DAT-CHO-CLAUDE.md rồi cài đặt giúp tôi. Bước nào cần tôi đăng nhập thì dừng lại nói rõ.

3. Đăng nhập Chrome: TikTok Affiliate hoặc Shopee Affiliate của kênh, mở phần chọn sản phẩm có hiện % hoa hồng. **Bắt buộc:** tạo tài khoản ở [scrapecreators.com](https://scrapecreators.com), lấy khóa của mình, rồi chạy `dat_khoa.ps1` và dán vào (Claude chỉ lệnh, anh/chị tự dán). Chưa có khóa thì máy không tạo phim mới.

4. Mở Claude Code mới ở `C:\VideoVui` và nói:

   > Tìm giúp tôi 3 sản phẩm để làm video vui

   Đã có sản phẩm thì nói: *Làm video vui cho sản phẩm này: [dán link affiliate và link sản phẩm]*

Lần đầu tải khoảng 2–3 GB nên thời gian tùy mạng.

## Cập nhật khi repo có bản mới

Tải lại (hoặc `git pull`), rồi bảo Claude: "Chạy lại cai_dat.ps1 để cập nhật". Phim đã làm, `CLAUDE.md`, `so-tay` và kho `san-pham` ở `C:\VideoVui` được giữ nguyên. Vì vậy bài học mới trong `so-tay` của repo không tự chép sang; muốn lấy thì bảo Claude so hai bản rồi gộp.

## Claude sẽ hỏi duyệt ba lần

Lời kèm bản nghe thử, bảng khung hình kèm số tín dụng, rồi bản cuối. Claude không tự đăng. Khi đăng nhớ gắn giỏ hàng và bật nhãn nội dung AI.

## Gói này không có

- Mật khẩu, khóa API, phiên đăng nhập. Máy mới đăng nhập bằng tài khoản của máy mới.
- Khóa ScrapeCreators. Mỗi người phải dùng khóa của mình, tự nhập trên từng máy. Lượt gọi tính vào tài khoản của người đó.
- Lịch tự chạy hằng ngày. Quy trình này cần người duyệt ở ba chỗ.
- Ảnh sản phẩm của shop trong phim mẫu.
