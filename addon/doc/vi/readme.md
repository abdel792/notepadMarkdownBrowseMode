# Notepad Markdown Browse Mode

Tiện ích bổ sung dành cho trình đọc màn hình NVDA giúp bật chế độ duyệt chuẩn (bộ đệm ảo) và điều hướng nhanh trong các tài liệu Markdown được chỉnh sửa bằng Microsoft Notepad.

## Khả năng tương thích

* Phiên bản NVDA: 2019.3 trở lên
* Windows Notepad: Tương thích với cả các phiên bản cũ (sử dụng lớp điều khiển `Edit`) và các bản phát hành Windows 11 hiện đại (sử dụng lớp điều khiển `RichEditD2DPT`).

## Điều kiện tiên quyết cho Notepad hiện đại (Windows 11)

Dành cho người dùng chạy các bản dựng gần đây của Windows 11 Notepad có hỗ trợ Markdown tích hợp sẵn:
Bạn phải đặt chế độ xem thành Syntax để các lệnh chế độ duyệt hoạt động chính xác.

1. Mở một tài liệu có phần mở rộng .md (tùy chọn menu Markdown chỉ xuất hiện khi tệp `.md` đang mở).
2. Vào thanh menu: View > Markdown.
3. Chọn và đánh dấu Syntax.

### Quan trọng

Với các bản dựng hiện đại của Windows 11 Notepad, các thành phần của chế độ duyệt không thể được phân tích cú pháp hoặc điều hướng nếu Notepad vẫn ở chế độ xem đã định dạng hoặc chế độ xem văn bản thô tiêu chuẩn.

## Tính năng & Phím tắt điều hướng

Khi chế độ duyệt được bật, bạn có thể tương tác với tài liệu bằng điều hướng nhanh một phím:

* H / Shift+H | Di chuyển tới tiêu đề tiếp theo / trước đó (mọi cấp);
* 1 đến 6 / Shift+1 đến 6 | Di chuyển tới tiêu đề tiếp theo / trước đó ở cấp được chỉ định (từ 1 đến 6);
* K / Shift+K | Di chuyển tới liên kết tiếp theo / trước đó;
* Q / Shift+Q | Di chuyển tới đoạn trích dẫn khối tiếp theo / trước đó;
* L / Shift+L | Di chuyển tới danh sách tiếp theo / trước đó;
* I / Shift+I | Di chuyển tới mục danh sách tiếp theo / trước đó.

### Hộp thoại Danh sách thành phần

Nhấn NVDA+F7 khi đang ở chế độ duyệt để mở hộp thoại Danh sách thành phần. Tính năng này cho phép bạn kiểm tra và chuyển thẳng tới:
- Tiêu đề
- Liên kết
- Đoạn trích dẫn khối
- Danh sách
