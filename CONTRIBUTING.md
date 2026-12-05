# Đưa file vào repo GA và CSA Network Flow

Cây thư mục bám theo ZIP đồ án cập nhật. Sau khi có khung trên `main`, mỗi thành viên lấy nhánh đã liên kết trong mục **Development** của issue và chỉ đưa vào các đường dẫn được liệt kê trong issue đó.

| Đường dẫn từ gốc repo | Nội dung |
| --- | --- |
| `luongmang/` | Mô hình mạng, MILP, giải mã, GA, CSA, thống kê và API của gói |
| `ung_dung/` | Mã PySide6 và tệp giao diện |
| `ung_dung/hinh/` | Hình được ứng dụng nạp trực tiếp |
| `ket_qua/` | CSV, nhật ký và đồ thị của lần chạy được chọn |
| `ket_qua/tinh_huong/` | Kết quả riêng của thí nghiệm các tình huống |
| `_hinh/` và `_hinh/so_tay/` | Mã dựng hình, sổ tay và tài liệu liên quan |
| `UI/` | Ảnh chụp hoặc thiết kế giao diện để bàn giao |
| Thư mục gốc | README, yêu cầu thư viện, kế hoạch phân công, kiểm thử, thí nghiệm và dò tham số |

Mở thư mục `DoAn_NetworkFlow/` trong ZIP, lấy từng tệp được giao và giữ nguyên đường dẫn từ bên trong thư mục đó. Ví dụ `DoAn_NetworkFlow/luongmang/ga.py` vào `luongmang/ga.py`. Kiểm tra rằng thư mục gốc của GitHub không có thêm lớp `DoAn_NetworkFlow/`. Bỏ qua `__pycache__/`, `*.pyc`, môi trường ảo và bảng kết quả cũ `ket_qua/tong_hop_ga_cu.csv`.

```bash
git fetch origin
git switch --track origin/<ten-nhanh-trong-issue>
# Chép file vào vị trí đã ghi trong issue rồi add từng đường dẫn.
git add -- <duong-dan-duoc-giao>
git diff --cached --name-only
```

Nếu nhánh đã có trên máy, dùng `git switch <ten-nhanh-trong-issue>`. Khi mở PR về `main`, ghi `Closes #<so-issue>`. Người review đối chiếu tab **Files changed** với đường dẫn trong issue rồi mới merge. Mỗi tệp mã dùng chung có một issue chịu trách nhiệm đưa bản gốc vào repo.