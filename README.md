<div align="center">

# GA và CSA cho bài toán luồng mạng có phí cố định

**Đồ án cuối kỳ môn Trí tuệ nhân tạo · Nhóm 4**

Genetic Algorithm · Crow Search Algorithm · Python · PySide6

</div>

![Giao diện chính: đua GA và CSA trên mạng 136 tuyến](docs/anh/giao_dien_chinh.png)

<p align="center"><i>Giao diện chính: luồng hàng trên mạng, thẻ điểm và đường hội tụ của GA và CSA (kịch bản 3, mạng 136 tuyến).</i></p>

## Bài toán

Một công ty chở hàng từ **nhà máy** qua **kho** tới **cửa hàng**. Mỗi tuyến có sức chứa, cước trên mỗi đơn vị hàng và một **phí mở tuyến** phải trả ngay khi tuyến chở dù chỉ một đơn vị. Cần chọn tuyến nào mở và chở bao nhiêu hàng qua mỗi tuyến, sao cho mọi cửa hàng nhận đủ hàng, không tuyến nào quá tải và tổng chi phí thấp nhất.

Phí mở tuyến làm bài toán khó: tuyến có cước rẻ vẫn có thể làm tổng chi phí tăng nếu chở quá ít hàng. Đây là bài toán luồng chi phí nhỏ nhất có phí cố định (fixed-charge network flow), thuộc lớp NP-hard.

## Cách làm

Đồ án chỉ dùng và chỉ so sánh **hai thuật toán của đề tài: GA và CSA**, cả hai tự cài đặt, không gọi bộ giải tối ưu có sẵn.

```mermaid
flowchart LR
    A["GA hoặc CSA<br/>sinh dãy khoá trong [0, 1]"] --> B["Giải mã<br/>khoá → luồng hàng hợp lệ"]
    B --> C["Chi phí thật<br/>cước + phí mở tuyến"]
    C --> D["MucTieu<br/>đếm ngân sách chấm điểm"]
    D --> A
```

- **Mã hoá:** mỗi lời giải là một dãy khoá, mỗi tuyến một khoá trong [0, 1]. Khoá nhỏ làm tuyến rẻ đi, khoá lớn làm tuyến đắt lên.
- **Giải mã:** bộ giải luồng do nhóm tự viết đổi dãy khoá thành kế hoạch chở hàng luôn hợp lệ. Bước này không tự tìm kiếm: cùng một dãy khoá luôn cho cùng một luồng.
- **GA:** quần thể 60, chọn lọc giải đấu, lai BLX-α, đột biến Gauss, giữ cá thể tốt nhất.
- **CSA:** bầy 60 quạ, mỗi quạ nhớ chỗ giấu tốt nhất của nó; bám theo một quạ chọn ngẫu nhiên, hoặc bị dẫn tới chỗ ngẫu nhiên với xác suất AP (Algorithm 7, Slowik, chương 8).
- **So sánh công bằng:** GA và CSA dùng chung cách mã hoá, chung bộ giải mã và đúng cùng số lần chấm điểm.

### Mốc và độ lệch

Không có đáp án tối ưu đã chứng minh, nên kết quả được đo so với **mốc**: lời giải rẻ nhất mà chính GA và CSA từng tìm được trên mạng đó. Mốc của 54 mạng chuẩn lấy từ các lần chạy dài (mỗi thuật toán 6 lần × 40.000 lần chấm điểm, `tim_tot_nhat.py`).

> Lệch (%) = 100 × (chi phí tìm được − chi phí mốc) / chi phí mốc. Lệch 0% là tìm lại đúng mốc.

Mốc chỉ là thước đo chung cho cả hai thuật toán. Kiểm định Mann-Whitney U so thẳng chi phí của GA và CSA, nên kết luận không phụ thuộc mốc.

## Kết quả chính

18 mạng (3 cỡ × 3 hạt giống × 2 mức phí), mỗi thuật toán chạy 30 lần, 4.000 lần chấm điểm mỗi lần: tổng 1.080 lần chạy. Kiểm định Mann-Whitney U ở mức 0,05:

| Cỡ mạng | GA tốt hơn có ý nghĩa | Không khác biệt | CSA tốt hơn có ý nghĩa |
|---|:---:|:---:|:---:|
| Nhỏ (18 tuyến) | 0 | 6 | 0 |
| Vừa (36 tuyến) | 3 | 3 | 0 |
| Lớn (136 tuyến) | 4 | 2 | 0 |

- Mạng nhỏ: cả hai gần như luôn tìm lại đúng mốc.
- Mạng lớn: GA lệch ít hơn rõ (ví dụ lon-2: GA 2,34%, CSA 4,95%, A12 = 0,88). Sau hiệu chỉnh Holm cho 18 kiểm định, 4 kết quả ở mạng lớn vẫn có ý nghĩa.
- CSA giảm chi phí nhanh hơn ở phần đầu ngân sách, GA vượt lên ở phần sau (hình dưới).

<p align="center"><img src="docs/anh/hoi_tu_lon-2.png" width="640" alt="Đường hội tụ trên mạng lon-2"></p>

Số liệu đầy đủ: `ket_qua/tong_hop.csv`, `ket_qua/kiem_dinh.csv`, `ket_qua/chi_tiet.csv`.

## Ứng dụng PySide6

| Chế độ | Dùng để |
|---|---|
| **Trình diễn** | Đi qua 12 kịch bản dựng sẵn bằng nút ‹ › hoặc phím mũi tên; mỗi kịch bản tự điền thiết lập và tự chạy |
| **Tự thử** | Chọn thí nghiệm (đua GA và CSA, khảo sát tham số, so sánh 6 tình huống), mạng, tình huống, ngân sách, số lần chạy, tham số |
| **Giới thiệu** | Giải thích bài toán, cách mã hoá, GA, CSA, mốc và cách dùng ứng dụng |

Các nút trên màn kết quả:

- **Mã nguồn:** mã giả và mã Python thật (đọc thẳng từ tệp) của GA, CSA, giải mã, mục tiêu, mốc, kiểm định, chạy nền.
- **Bảng số:** tổng hợp, kiểm định GA – CSA (Mann-Whitney U, A12), từng lần chạy, phân bố; xuất CSV.
- **Lưu hình:** lưu từng hình hoặc tất cả hình ra PNG hoặc SVG.

| So sánh 6 tình huống | Bảng số: kiểm định GA – CSA |
|---|---|
| ![So sánh 6 tình huống](docs/anh/sau_tinh_huong.png) | ![Bảng số](docs/anh/bang_so_kiem_dinh.png) |

![Hộp Mã nguồn](docs/anh/ma_nguon.png)

Phím tắt: ← → đổi kịch bản, Space chạy hoặc dừng, F11 toàn màn hình.

## Cài đặt và chạy

Cần Python 3.10 trở lên.

```bash
pip install -r requirements.txt
python -m ung_dung            # mở ứng dụng
python kiem_tra.py            # tự kiểm tra, vài giây
```

Chạy lại thí nghiệm của báo cáo (khoảng một giờ) và các công cụ khác:

```bash
python thi_nghiem.py --co nho,vua,lon --hat-giong 1,2,3 --tinh-huong co_ban,phi_cao --so-lan 30 --ngan-sach 4000
python thi_nghiem.py --co vua --tinh-huong co_ban,phi_cao,phi_thap,chat,cat_tuyen,khong_phi --ra ket_qua/tinh_huong
python tim_tot_nhat.py        # tạo lại bảng mốc, khoảng 15 phút
python chinh_tham_so.py --thuat-toan CSA --luoi "AP=0.05,0.1,0.2;fl=1,2" --mang lon-1 --kiem-lai lon-2,vua-2
```

Mọi lần chạy đều có hạt giống ngẫu nhiên: chạy lại với cùng thiết lập ra đúng kết quả cũ. `networkx` chỉ dùng trong `kiem_tra.py` để đối chiếu bộ giải luồng tự viết.

## Cấu trúc thư mục

```
├── luongmang/                 thuật toán, không phụ thuộc giao diện
│   ├── mang.py                sinh mạng 3 cỡ có hạt giống, 6 tình huống
│   ├── giai_ma.py             giải mã khoá → luồng (bộ giải luồng tự viết), MucTieu
│   ├── ga.py                  thuật toán di truyền
│   ├── csa.py                 Crow Search Algorithm
│   ├── tot_nhat.py            mốc đo độ lệch
│   ├── tot_nhat_da_biet.json  bảng mốc của 54 mạng chuẩn
│   └── thong_ke.py            kiểm định Mann-Whitney U, độ lớn hiệu ứng A12
├── ung_dung/                  giao diện PySide6 (mở bằng python -m ung_dung)
├── ket_qua/                   kết quả thí nghiệm: CSV, hình hội tụ, nhật ký
├── docs/anh/                  ảnh chụp ứng dụng cho README
├── thi_nghiem.py              thí nghiệm GA so với CSA
├── tim_tot_nhat.py            tạo bảng mốc
├── chinh_tham_so.py           dò lưới tham số
├── kiem_tra.py                tự kiểm tra
└── requirements.txt
```

## Thành viên nhóm

| Họ và tên | GitHub | Nhiệm vụ chính |
|---|---|---|
| Hồ Trọng Phúc (nhóm trưởng) | [`trongphuccc`](https://github.com/trongphuccc) | Điều phối nhóm, quản lý repo; mã hoá khoá và bộ giải luồng; bộ tự kiểm tra; cửa sổ chính |
| Nguyễn Cao Điền | [`nguyencaodien`](https://github.com/nguyencaodien) | Bộ mạng thử nghiệm và 6 tình huống; mốc đo độ lệch; chạy nền, 12 kịch bản, bố cục giao diện |
| Trần Lê Quân | [`lequantr1898`](https://github.com/lequantr1898) | Cài đặt CSA; kiểu dáng giao diện; hiển thị kết quả và câu kết luận |
| Lê Quân | [`pxshyn`](https://github.com/pxshyn) | Cài đặt GA; tinh chỉnh tham số; các biểu đồ trên giao diện; hộp Mã nguồn |
| Phạm Tuấn Đạt | [`td22042006`](https://github.com/td22042006) | Kiểm định thống kê; chạy thí nghiệm và tổng hợp kết quả; bảng số, trang Giới thiệu, sổ tay |

## Tài liệu tham khảo chính

- Askarzadeh, A. (2016). A novel metaheuristic method for solving constrained engineering optimization problems: Crow search algorithm. *Computers & Structures*, 169, 1–12.
- Slowik, A., & Moldovan, D. (2020). Chapter 8: Crow Search Algorithm. In *Swarm Intelligence Algorithms: A Tutorial*. CRC Press.
- Bean, J. C. (1994). Genetic algorithms and random keys for sequencing and optimization. *ORSA Journal on Computing*, 6(2), 154–160.
- Ahuja, R. K., Magnanti, T. L., & Orlin, J. B. (1993). *Network flows: Theory, algorithms, and applications*. Prentice Hall.
- Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. *The Annals of Mathematical Statistics*, 18(1), 50–60.
