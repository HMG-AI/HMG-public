---
sidebar_position: 2
---

# Bắt đầu nhanh

## Cài đặt HMG

Khi cài mới, hãy tải tập lệnh cho hệ điều hành của bạn từ [trang phát hành chính thức v1.7.8](https://github.com/HMG-AI/HMG-public/releases/tag/v1.7.8) vào một thư mục trống. Đọc nội dung trước khi chạy. Nếu bạn dùng bản tùy chỉnh, hãy kiểm tra xem bản công khai có thể ghi đè các thay đổi cục bộ hay không.

### macOS / Linux

```bash
HMG_RELEASE_BASE_URL=https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8 sh ./install.sh v1.7.8
```

### Windows PowerShell

```powershell
powershell.exe -NoProfile -Command {
    $env:HMG_RELEASE_BASE_URL = 'https://github.com/HMG-AI/HMG-public/releases/download/v1.7.8'
    .\install.ps1
}
```

## Kiểm tra bản cài đặt

Trình cài đặt chuẩn bị môi trường chạy và khởi động dịch vụ nền. Trên Windows, hãy đợi mọi thao tác bị hoãn hoàn tất. Sau đó mở một cửa sổ dòng lệnh mới.

```bash
hmg version
hmg doctor
hmg daemon status
```

Nếu quá trình thiết lập chưa hoàn tất, hãy xem trước các thay đổi bằng `hmg setup --dry-run`. Chỉ chạy `hmg setup` khi cần sửa lỗi cài đặt, rồi kiểm tra lại.

[Khắc phục sự cố](troubleshooting.md#install-failure)

## Kết nối tác tử

Trong thư mục dự án, dùng `hmg init --agent codex --dry-run` để xem trước thay đổi. Nếu dùng Codex và đồng ý với các thay đổi đó, hãy chạy `hmg init --agent codex` để áp dụng. Mức độ tự động hóa tùy thuộc vào tác tử và cấu hình.

[Tích hợp](integration.md)

## Sửa một quyết định

Hãy dùng một dự án thử nghiệm riêng. Các lệnh này lưu một bản ghi thực sự. Ghi lại ID do lệnh đầu tiên trả về và kiểm tra xem kết quả tìm kiếm có quyết định dùng CSV hay không.

```bash
hmg memorize "Dữ liệu được xuất dưới dạng CSV với mã hóa UTF-8." --source quick-start
hmg recall "Chúng ta xuất dữ liệu theo định dạng nào?"
```

Thay `ATOM_ID` bằng ID của bản ghi thử nghiệm. Chạy truy vấn cuối trong một phiên mới trên cùng dự án và nhánh Git. Kiểm tra xem định dạng hiện tại đã chuyển sang JSON Lines và mã hóa vẫn là UTF-8 hay chưa.

```bash
hmg correct ATOM_ID --action replace --reason "Công cụ nhập đọc một đối tượng JSON trên mỗi dòng" --new-content "Dữ liệu được xuất dưới dạng JSON Lines với mã hóa UTF-8."
```

```bash
hmg recall "Chúng ta xuất dữ liệu theo định dạng nào?"
```

## Tài khoản và bảo trì

Các tính năng cơ bản không yêu cầu đăng nhập. `hmg login` xác minh tài khoản qua mạng. `hmg update` bắt đầu cập nhật lên bản công khai. Hãy sao lưu dữ liệu trước. Để gỡ cài đặt, xóa thư mục chương trình và mục tương ứng trong `PATH`. Dữ liệu cục bộ được lưu riêng và vẫn còn sau khi gỡ.

---

Bước tiếp theo → [Sử dụng hằng ngày](daily-usage.md)
