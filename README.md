# Làm video vui bằng Claude Code

Gói này cài cho Claude Code trên máy Windows khác cách làm video vui kiểu "cái mền bị đuổi khỏi tủ". Phim mẫu đã duyệt: [BAN-DUYET.mp4](he/mau/cai-men/BAN-DUYET.mp4).

## Máy và tài khoản cần có

| Cần | Để làm gì | Ai làm |
|---|---|---|
| Windows 10/11, nên có RAM 16 GB, trống 15 GB | Chạy máy dựng, không cần card đồ họa | Có sẵn |
| Claude Code đã đăng nhập | Người điều phối | Anh/chị |
| Tài khoản ChatGPT dùng được Codex | Vẽ khung hình | Anh/chị đăng nhập |
| Tài khoản Google có tín dụng Flow | Tạo clip. Phim mẫu 7–8 clip, 10 tín dụng một clip | Anh/chị đăng nhập |
| Chrome và tiện ích Claude in Chrome | Để Claude thao tác trên Flow | Anh/chị cài, đăng nhập |
| Tài khoản GitHub xem được repo này | Tải gói về | Anh/chị đăng nhập |
| Link affiliate của chính kênh đó | Gắn vào video | Anh/chị lấy |

Python, ffmpeg, Node, Codex CLI, giọng đọc, máy nghe, skill và agent do bộ cài lo.

## Ba bước

1. Đăng nhập GitHub trên trình duyệt, mở trang repo này, bấm **Code → Download ZIP**, giải nén vào `C:\lam-video-vui`. Máy đã có Git và đã đăng nhập GitHub thì dùng lệnh:

   ```powershell
   git clone https://github.com/khanguyen15-ctrl/lam-video-vui.git C:\lam-video-vui
   ```

2. Mở Claude Code ở thư mục vừa tải (thư mục có file `cai_dat.ps1`), dán câu này:

   > Đọc CAI-DAT-CHO-CLAUDE.md rồi cài đặt giúp tôi. Bước nào cần tôi đăng nhập thì dừng lại nói rõ.

3. Cài xong, đóng lại, mở Claude Code ở `C:\VideoVui` và nói:

   > Làm video vui cho sản phẩm này: [dán link affiliate]

Lần đầu tải khoảng 2–3 GB nên thời gian tùy mạng.

## Cập nhật khi repo có bản mới

Tải lại (hoặc `git pull`), rồi bảo Claude: "Chạy lại cai_dat.ps1 để cập nhật". Phim đã làm, `CLAUDE.md` và `so-tay` ở `C:\VideoVui` được giữ nguyên. Vì vậy bài học mới trong `so-tay` của repo không tự chép sang; muốn lấy thì bảo Claude so hai bản rồi gộp.

## Claude sẽ hỏi duyệt ba lần

Lời kèm bản nghe thử, bảng khung hình kèm số tín dụng, rồi bản cuối. Claude không tự đăng. Khi đăng nhớ gắn giỏ hàng và bật nhãn nội dung AI.

## Gói này không có

- Mật khẩu, khóa API, phiên đăng nhập. Máy mới đăng nhập bằng tài khoản của máy mới.
- Lịch tự chạy hằng ngày. Quy trình này cần người duyệt ở ba chỗ.
- Ảnh sản phẩm của shop trong phim mẫu.
