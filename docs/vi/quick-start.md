---
sidebar_position: 2
---

# Bắt đầu nhanh

## Cài đặt HMG

[HMG CLI v1.8.2-rc.3](https://github.com/HMG-AI/HMG-public/releases/tag/v1.8.2-rc.3) · Linux x86_64 · macOS ARM64 · Windows x86_64

Cài bản ứng viên phát hành CLI mới nhất vào thư mục mới với cơ sở dữ liệu trống. Bản này không có chữ ký phát hành chính thức và không hỗ trợ nâng cấp hoặc di chuyển dữ liệu.

### macOS / Linux

```bash
(
  set -eu
  f=$(mktemp)
  trap 'rm -f "$f"' EXIT
  curl -qfsSL --proto '=https' -o "$f" https://raw.githubusercontent.com/HMG-AI/HMG-public/5b5757a5a1ada2861f82cfc9188e4f9bb327982a/scripts/install.sh
  if command -v sha256sum >/dev/null; then sum=$(sha256sum <"$f"); else sum=$(shasum -a 256 <"$f"); fi
  [ "${sum%% *}" = d6717f7111a4c2b6deeb6bd88f517461d400a1ab4a781dc8637f00d921724c22 ] || exit 1
  sh "$f"
)
```

### Windows PowerShell

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $f = Join-Path ([IO.Path]::GetTempPath()) ("hmg-" + [guid]::NewGuid() + ".ps1")
    try {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/HMG-AI/HMG-public/5b5757a5a1ada2861f82cfc9188e4f9bb327982a/scripts/install.ps1' -OutFile $f
        if ((Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -ne '8e565c1524dcba04dc5c129f422ce496272eac0941ae9278a70b75fe552fa864') { throw 'SHA-256 mismatch' }
        & $f
    } finally {
        if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f }
    }
}
```

## Kiểm tra bản cài đặt

Kiểm tra xem phiên bản hiển thị có phải là `1.8.2-rc.3` hay không. Trong các ví dụ tiếp theo, thay `hmg` bằng lệnh khởi chạy môi trường biệt lập cho nền tảng của bạn.

**macOS / Linux**

```bash
"$HOME/HMG-1.8.2-rc.3/hmg" version
```

**Windows PowerShell**

```powershell
& "$env:USERPROFILE\HMG-1.8.2-rc.3\hmg.ps1" version
```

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

- Các tính năng cơ bản không yêu cầu đăng nhập. `hmg login` xác minh tài khoản qua mạng.
- Để quay lại môi trường cũ, hãy ngừng dùng trình khởi chạy này. Đừng xóa thư mục cài đặt vì thư mục này chứa cơ sở dữ liệu của bạn.

---

Bước tiếp theo → [Sử dụng hằng ngày](daily-usage.md)
