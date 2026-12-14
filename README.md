<h1 align="center">GA VÀ CSA CHO BÀI TOÁN LUỒNG MẠNG CÓ CHI PHÍ CỐ ĐỊNH</h1><p align="center"><strong>Đồ án cuối kỳ môn Trí tuệ nhân tạo · Nhóm 4</strong><br>
Genetic Algorithm · Crow Search Algorithm · Python · PySide6</p>Bài toán
Một tuyến có cước vận chuyển thấp vẫn có thể làm tổng chi phí tăng. Nếu lượng hàng đi qua tuyến quá ít, phần cước tiết kiệm được có thể không bù nổi phí mở tuyến.

Với một mạng gồm nhà máy, kho và cửa hàng, bài toán là chọn tuyến nào để mở và đưa bao nhiêu hàng qua mỗi tuyến sao cho các cửa hàng nhận đủ hàng, các tuyến không quá tải và tổng chi phí thấp nhất.
So sánh GA và CSA
Nhóm triển khai thuật toán di truyền (GA) và thuật toán tìm kiếm theo đàn quạ (CSA) bằng Python để tìm phương án vận chuyển. Cả hai dùng chung bộ giải mã và được đánh giá cùng số lượng phương án. Qua nhiều lần chạy, nhóm xem thuật toán nào tìm được phương án rẻ hơn, chi phí giảm nhanh ra sao và kết quả có ổn định không.
Cách đọc kết quả. Mỗi mạng có một mốc là chi phí thấp nhất đã biết. Độ lệch 0% nghĩa là thuật toán đã tìm được phương án có chi phí bằng mốc đó.

Trải nghiệm demo
Ứng dụng desktop PySide6 có 12 kịch bản demo. Khi thay đổi phí mở tuyến, sức chứa hoặc cắt một tuyến, bạn có thể chạy lại GA và CSA để quan sát kết quả.

TRẢI NGHIỆM DEMO
| Trong ứng dụng | Bạn có thể làm gì? |
| --- | --- |
| Mô phỏng luồng hàng | Xem tuyến nào được mở và lượng hàng đi qua từng tuyến. |
| Biểu đồ hội tụ | Theo dõi chi phí tốt nhất giảm qua các lượt đánh giá và đối chiếu hai thuật toán. |
| Kết quả thí nghiệm | Xuất bảng số liệu ra CSV để phân tích. |

THÀNH VIÊN NHÓM
| Họ và tên | GitHub |
| --- | --- |
| Trần Lê Quân | [`lequantr1898`](https://github.com/lequantr1898) |
| Hồ Trọng Phúc | [`trongphuccc`](https://github.com/trongphuccc) |
| Phạm Tuấn Đạt | [`td22042006`](https://github.com/td22042006) |
| Lê Quân | [`pxshyn`](https://github.com/pxshyn) |
| Nguyễn Cao Điền | [`nguyencaodien`](https://github.com/nguyencaodien) |
