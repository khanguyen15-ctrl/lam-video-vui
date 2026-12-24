# Hướng dẫn cài đặt cho Claude

Bạn đang ở máy mới. Mục tiêu: cài đủ, thử máy bằng phim mẫu, rồi báo rõ phần nào người dùng còn phải tự đăng nhập. Làm lần lượt, không bỏ bước thử.

## 1. Nói trước với người dùng

Bộ cài sẽ cài (nếu thiếu) Python 3.12, ffmpeg, Node.js, Codex CLI; tải giọng KorvaTTS và Whisper; chép 5 skill, 1 agent vào thư mục `.claude` của người dùng; tạo `C:\VideoVui`. Hỏi đồng ý và hỏi muốn đặt ở ổ nào. File cùng tên có sẵn được cất vào thư mục sao lưu, không xóa.

## 2. Cài

```powershell
powershell -ExecutionPolicy Bypass -File .\cai_dat.ps1 -Goc C:\VideoVui
```

Chạy nền vì có thể quá 10 phút. Chạy lại được nếu đứt mạng. Đường dẫn không nên có dấu tiếng Việt.

## 3. Khám máy

```powershell
& C:\VideoVui\he\.venv\Scripts\python.exe -X utf8 C:\VideoVui\he\kiem_may.py
```

Mục "Bắt buộc" phải đủ hết; riêng khóa ScrapeCreators nhập ở mục 5 rồi khám lại. Vừa cài ffmpeg hoặc Node mà báo thiếu thì mở lại Claude Code để nhận đường dẫn mới.

## 4. Thử máy bằng phim mẫu

Đặt `$PY = "C:\VideoVui\he\.venv\Scripts\python.exe"`, chạy trong `C:\VideoVui\he`:

1. `& $PY -X utf8 -m unittest discover -s tests` phải qua hết.
2. `& $PY -X utf8 vui.py lich mau\cai-men` phải ra **tổng 33.13 giây**.
3. `& $PY -X utf8 vui.py cam mau\cai-men` rồi `am mau\cai-men` (chạy nền, mất khoảng 2–5 phút).
4. Trích khung giây 2, 13, 17, 21, 25, 31 của `mau\cai-men\video_cam.mp4` và `BAN-DUYET.mp4`, đặt cạnh nhau mà xem. Chữ, con dấu, cảnh phải giống nhau.
5. `& $PY -X utf8 san_pham.py xem --nhom N --top 3` phải in ra 3 món.
6. Thử giọng (làm sau khi người dùng nhập khóa ở mục 5): tạo phim thử bằng `vui.py moi C:\VideoVui\phim\thu-giong`, chạy `giong` rồi mở file wav cho người dùng nghe. Xong thì hỏi người dùng trước khi xóa phim thử.

## 5. Phần người dùng tự làm

Không nhập mật khẩu thay. Hướng dẫn từng việc rồi chờ báo xong:

- Codex: chạy `codex login`, đăng nhập ChatGPT. Kiểm bằng `codex login status`.
- Chrome: cài tiện ích Claude in Chrome từ trang của Claude, đăng nhập cùng tài khoản Claude.
- Sàn affiliate: đăng nhập TikTok Affiliate hoặc Shopee Affiliate trong Chrome để Claude đọc hoa hồng khi tìm sản phẩm. Mở sẵn phần chọn sản phẩm có hiện % hoa hồng để Claude kiểm đọc được không. Bị đẩy về khu vực khác hoặc captcha thì dừng, xin ảnh chụp từ app.
- **ScrapeCreators (bắt buộc):** người dùng đăng ký ở scrapecreators.com lấy khóa của mình, tự mở PowerShell ở thư mục gói, chạy `powershell -ExecutionPolicy Bypass -File .\dat_khoa.ps1` rồi dán khóa. Lệnh tự kiểm khóa và báo số lượt còn lại. Không nhận khóa qua chat, không đọc file chứa khóa, không tìm khóa ở nơi khác thay người dùng. Chưa có khóa thì việc cài chưa xong, không làm phim.
- Flow: mở https://labs.google/fx/tools/flow trong Chrome, đăng nhập Google. Đọc số tín dụng còn lại và báo người dùng. Chưa tạo clip nào ở bước này.

## 6. Hồ sơ kênh

Hỏi ba điều rồi điền vào `C:\VideoVui\CLAUDE.md`: cách xưng hô; kênh nào, người xem là ai, ngành hàng gì; giữ giọng miền Nam hay đổi. Ngành hàng khác cây cảnh, nhà cửa, đồ tập thì sửa nhóm và từ khóa trong `C:\VideoVui\san-pham\cau_hinh.json` theo skill `tim-san-pham` bước 1.

## 7. Báo kết quả

Một bảng: mục, trạng thái (xong / chờ người dùng / chưa thử được). Nhắc mở Claude Code mới ở `C:\VideoVui` để nhận skill và agent. Việc đầu tiên ở đó là tìm sản phẩm có hoa hồng, sau khi chủ kênh đã đăng nhập Chrome.
