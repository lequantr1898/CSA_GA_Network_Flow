"""Hằng số dùng chung của giao diện: tên hiển thị, bảng tham số GA và CSA, các mức ngân sách và số lần chạy."""


TEN_CO = {"nho": "Nhỏ", "vua": "Vừa", "lon": "Lớn"}
TEN_TINH_HUONG = {"co_ban": "Mạng gốc", "phi_cao": "Phí cố định cao", "phi_thap": "Phí cố định thấp",
                  "chat": "Sức chứa chặt", "cat_tuyen": "Cắt một tuyến", "khong_phi": "Không phí cố định"}
TEN_LOAI = {"chay": "Đua GA và CSA", "khao_sat": "Khảo sát tham số", "tinh_huong": "So sánh 6 tình huống"}
LOAI = list(TEN_LOAI)
# Tham số: (tên trong hàm, nhãn, nhỏ nhất, lớn nhất, bước, số chữ số thập phân (0: số nguyên), giá trị gợi ý khi khảo sát,
# giải thích). Giá trị mặc định lấy từ chữ ký hàm ga() và csa(): sửa mặc định trong thuật toán thì giao diện tự theo.
THAM_SO = {
    "GA": [("kich_thuoc", "Kích thước quần thể", 4, 500, 10, 0, [10, 30, 60, 100, 200], "Số cá thể trong mỗi thế hệ."),
           ("p_lai", "Xác suất lai", 0, 1, 0.05, 2, [0.5, 0.7, 0.9, 1.0], "Xác suất hai cha mẹ được lai thay vì sao chép."),
           ("alpha", "Hệ số lai BLX-α", 0, 2, 0.1, 2, [0, 0.25, 0.5, 1.0], "Gen con lấy giữa gen cha và gen mẹ, nới rộng thêm α."),
           ("sigma", "Độ lệch đột biến σ", 0.01, 1, 0.05, 2, [0.05, 0.1, 0.3, 0.5], "Độ lớn bước nhảy khi một gen bị đột biến."),
           ("giai_dau", "Số cá thể mỗi giải đấu", 2, 10, 1, 0, [2, 3, 5, 8], "Bốc ngẫu nhiên bấy nhiêu cá thể, con tốt nhất làm cha mẹ."),
           ("p_dot_bien", "Xác suất đột biến mỗi gen", 0, 1, 0.005, 3, [0.005, 0.02, 0.05, 0.1],
            "Xác suất mỗi gen bị cộng thêm nhiễu Gauss.")],
    "CSA": [("so_qua", "Số quạ N", 2, 500, 5, 0, [10, 30, 60, 100, 200], "Số con quạ; mỗi con là một lời giải và nhớ chỗ tốt nhất của nó."),
            ("AP", "Xác suất phát hiện AP", 0, 1, 0.01, 2, [0, 0.05, 0.1, 0.2, 0.4],
             "Xác suất quạ bị bám đuôi phát hiện và đánh lừa: kẻ bám đuôi nhảy tới chỗ ngẫu nhiên. Lớn thì khám phá nhiều."),
            ("fl", "Độ dài bay fl", 0.1, 5, 0.1, 2, [0.5, 1, 2, 3],
             "Quạ bay về phía chỗ giấu của con bị bám bao xa: nhỏ hơn 1 là tìm gần, lớn hơn 1 là bay vượt qua.")],
}
SO_NGUYEN = {ten for ds in THAM_SO.values() for ten, _, _, _, _, so_le, *_ in ds if so_le == 0}
NGAN_SACH = [1000, 2000, 3000, 4000, 8000]
SO_LAN = [1, 3, 5, 10]
GIAI_LECH = ("Mốc là lời giải rẻ nhất GA và CSA từng tìm được trên mạng này. Lệch là chi phí cao hơn mốc bao nhiêu phần "
             "trăm: càng nhỏ càng tốt, 0% là trúng mốc.")
