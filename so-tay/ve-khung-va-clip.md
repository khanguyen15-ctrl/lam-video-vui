# Vẽ khung và tạo clip

## A. Khung hình bằng Codex CLI

1. Chép ảnh sản phẩm thật vào `phim/<tên>/tham-chieu/san-pham.png`. Người dẫn Thu và mèo có sẵn trong mẫu trống.
2. Viết `khung.json` bằng tiếng Anh. `chung` tả thật kỹ thứ phải giống nhau ở mọi cảnh: sản phẩm (màu, cỡ, chi tiết nhỏ), căn phòng, quần áo Thu, con mèo; "mouth closed"; "five natural fingers"; không chữ, không logo; chừa 15% trên, 20% dưới cho chữ.
3. Vẽ cảnh chuẩn trước: `ve.py phim/<tên> 1`. Mở ảnh xem. Đạt thì chép thành `khung/1-chuan.png`.
4. Vẽ các cảnh còn lại, tối đa 3 cảnh cùng lúc, mỗi cảnh khoảng 1–3 phút. Sửa bằng phiên bản mới kèm ghi chú: `ve.py phim/<tên> 4 2 "The bag must be flat, about 8 cm thick"`.
5. Soi từng khung: đúng sản phẩm không, đủ năm ngón, miệng ngậm, mèo không ở gần hay trong túi nhựa, đồ vật nối tiếp giữa các cảnh.
6. Ghép bảng khung gửi chủ kênh duyệt. Chưa duyệt thì chưa tạo clip vì clip tốn tín dụng.

Codex có hạn mức, hết lượt thì có khi phải chờ vài ngày (`ve.py` in ngày mở lại). Lúc đó vẽ bằng công cụ tạo ảnh khác mà chủ kênh có tài khoản (Meta Muse vẽ ảnh được), tải cùng ảnh tham chiếu, dán `chung` + `canh`, lưu vào `khung/` đúng tên. Đổi công cụ giữa phim dễ lệch mặt người và căn phòng, nên một phim vẽ bằng một công cụ.

## B. Clip bằng Google Flow (labs.google/fx/tools/flow)

Làm trong Chrome qua Claude in Chrome. Chủ kênh tự đăng nhập Google.

1. Tạo dự án mới. Mở phần chọn mô hình, đổi sang **Veo 3.1 Lite, 9:16, 1 kết quả**. Mặc định thường là loại đắt hơn (24 tín dụng). Lần làm 12/2026, bản Lite tốn 10 tín dụng một clip 8 giây. Giá có thể đổi: **đọc số tín dụng trên nút tạo trước khi bấm**, báo chủ kênh tổng số cho cả phim và chờ đồng ý. Mỗi lần mở một ảnh, Flow có thể tự quay về mô hình đắt, nên kiểm lại ở **từng clip**.
2. Tải khung lên. Nếu nút tải mở hộp thoại của Windows, dùng `javascript_tool` cho ô chọn file hiện ra rồi `file_upload` vào đó:
   ```js
   const goc = HTMLInputElement.prototype.click;
   HTMLInputElement.prototype.click = function () {
     if (this.type !== "file") return goc.call(this);
     this.setAttribute("aria-label", "o-tai-anh"); this.style.cssText = "display:block;position:fixed;top:80px;left:80px;z-index:99999";
     if (!this.isConnected) document.body.appendChild(this);
   };
   ```
   Bấm nút tải, tìm ô `o-tai-anh`, tải ảnh lên, rồi tải lại trang để bỏ đoạn mã này.
3. Mở ảnh, chọn "Tạo ảnh động", dán mô tả ở `khung.json` → `chuyen_dong`.
4. Mô tả chuyển động: một hành động nhỏ, vật nào phải đứng yên thì nói rõ, "lips closed", rồi kết bằng `Static locked camera, natural daylight, realistic home video. Audio: <tiếng động của cảnh>.` Hành động biến đổi lớn thì thêm khung cuối ở ô "Kết thúc".
5. Tải bản 1080p, làm từng clip một, đặt tên `clip/K1.mp4`…
6. Xem cả clip. Chọn đoạn tốt bằng `tu` và `cham`. Thường 1–2 giây hỏng vẫn cứu được bằng cách ghép hai đoạn.

| Gặp | Làm |
|---|---|
| Báo lỗi tạo âm thanh | Thường được hoàn tín dụng, kiểm lại số dư. Bỏ câu "no music", "nobody talks", thay bằng "Audio: …". Vẫn lỗi thì đổi khung cho Thu nhìn vào đồ vật thay vì nhìn máy |
| Bấm lệch chỗ | Thanh thông báo của Chrome đẩy trang xuống. Chụp màn hình lại rồi mới bấm |
| Sản phẩm đổi hình ở cuối clip | Lấy đoạn đầu, làm chậm |
| Clip lỗi 2 lần | Dừng, báo chủ kênh. Không tự tạo thêm để thử |

Meta Muse không tạo được video ở Việt Nam (12/2026). Không tìm cách vượt chặn khu vực hay captcha.
