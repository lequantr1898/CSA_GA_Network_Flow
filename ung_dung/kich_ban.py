"""Các kịch bản demo dựng sẵn: bấm thẻ của một kịch bản là mọi thiết lập tự điền, ứng dụng chuyển tới đúng trang và chạy.

Mỗi kịch bản:
  che_do      "chay" (chạy GA/CSA), "khao_sat" (đổi một tham số) hoặc "tinh_huong" (chạy mọi tình huống)
  co, hat     cỡ mạng và hạt giống sinh mạng
  tinh_huong  khoá trong luongmang.TINH_HUONG
  ngan_sach   số lần chấm điểm mỗi lần chạy, một trong cua_so.NGAN_SACH
  so_lan      số lần chạy mỗi thuật toán (hoặc mỗi giá trị tham số), một trong cua_so.SO_LAN
  thuat_toan  với "chay": thuật toán nào;  khao_sat: (thuật toán, tên tham số, các giá trị)
  mo_ta       một câu ngắn trên thẻ;  giay: thời gian chạy đo được (giây)
  quan_sat    điều cần chỉ cho người nghe. Số liệu trong đây là kết quả thật khi chạy với hạt giống ngẫu nhiên 0:
              mọi lần chạy đều có hạt giống nên chạy lại ra đúng những con số này.
"""

KICH_BAN = [
    dict(ten="1 · Làm quen: mạng nhỏ", che_do="chay", co="nho", hat=1, tinh_huong="co_ban",
         ngan_sach=1000, so_lan=1, thuat_toan=["GA", "CSA"], giay=1,
         mo_ta="Mạng 18 tuyến. Xem GA và CSA tìm ra lời giải tốt nhất đã biết, rồi phát lại luồng hàng tốt dần lên.",
         quan_sat="Mạng 18 tuyến. Cả GA và CSA chạm mốc (lời giải tốt nhất đã biết) chỉ sau khoảng 100 lần chấm điểm. "
                  "Sau khi chạy, bấm <b>Phát lại</b> dưới hình mạng để xem luồng hàng tốt dần lên."),
    dict(ten="2 · GA và CSA trên mạng vừa, 10 lần", che_do="chay", co="vua", hat=1, tinh_huong="co_ban",
         ngan_sach=2000, so_lan=10, thuat_toan=["GA", "CSA"], giay=15,
         mo_ta="Mỗi thuật toán chạy 10 lần với hạt giống khác nhau để so độ ổn định.",
         quan_sat="Mỗi thuật toán chạy 10 lần với hạt giống khác nhau. GA trúng mốc cả 10 lần, CSA 8 lần. "
                  "Bấm <b>Bảng số</b> để xem tốt nhất, trung bình, xấu nhất của từng thuật toán."),
    dict(ten="3 · Mạng lớn: bài khó", che_do="chay", co="lon", hat=1, tinh_huong="co_ban",
         ngan_sach=4000, so_lan=3, thuat_toan=["GA", "CSA"], giay=50,
         mo_ta="Mạng 136 tuyến, không thuật toán nào chạm mốc. Thuật toán nào lệch ít hơn?",
         quan_sat="Mạng 136 tuyến, không gian tìm kiếm rất lớn. Không thuật toán nào chạm mốc trong 4.000 lần chấm "
                  "điểm; GA lệch khoảng 3,4%, CSA khoảng 5,4%."),
    dict(ten="4 · Phí cố định cao", che_do="chay", co="lon", hat=1, tinh_huong="phi_cao",
         ngan_sach=3000, so_lan=3, thuat_toan=["GA", "CSA"], giay=30,
         mo_ta="Mở tuyến đắt gấp 3, phải dồn hàng vào ít tuyến. Ở đây CSA vượt GA.",
         quan_sat="Mở tuyến đắt gấp 3, lời giải tốt phải dồn hàng vào ít tuyến. Ở tình huống này CSA tốt hơn GA "
                  "(lệch khoảng 4,2% so với 6,1%). So số tuyến được mở với kịch bản 3."),
    dict(ten="5 · Đường bị chặn", che_do="chay", co="vua", hat=1, tinh_huong="cat_tuyen",
         ngan_sach=2000, so_lan=5, thuat_toan=["GA", "CSA"], giay=6,
         mo_ta="Tuyến chở nhiều hàng nhất bị cắt, thuật toán phải tìm đường vòng.",
         quan_sat="Tuyến chở nhiều hàng nhất bị cắt (đường đỏ đứt nét). Thuật toán phải tìm đường vòng và chi phí tốt nhất "
                  "tăng lên. Có thể chọn tuyến khác ở ô <b>Tuyến bị cắt</b> rồi chạy lại."),
    dict(ten="6 · Sức chứa chặt", che_do="chay", co="vua", hat=1, tinh_huong="chat",
         ngan_sach=2000, so_lan=5, thuat_toan=["GA", "CSA"], giay=7,
         mo_ta="Mỗi tuyến chỉ còn 70% sức chứa, hàng phải chia ra nhiều đường.",
         quan_sat="Sức chứa mỗi tuyến chỉ còn 70%, hàng buộc phải chia ra nhiều đường. Cùng cỡ mạng nhưng khó hơn mạng gốc: "
                  "số lần trúng mốc giảm rõ."),
    dict(ten="7 · Kiểm chứng: không phí cố định", che_do="chay", co="vua", hat=1, tinh_huong="khong_phi",
         ngan_sach=1000, so_lan=3, thuat_toan=["GA", "CSA"], giay=2,
         mo_ta="Bỏ phí mở tuyến thì cả hai phải ra đúng đáp án chính xác: kiểm chứng bộ giải mã.",
         quan_sat="Bỏ phí cố định thì bài trở thành luồng chi phí nhỏ nhất thường, bộ giải luồng cho ngay đáp án chính xác. Cả hai thuật toán "
                  "đều ra đúng đáp án đó: bằng chứng bộ giải mã hoạt động đúng."),
    dict(ten="8 · Khảo sát CSA: số quạ N", che_do="khao_sat", co="lon", hat=1, tinh_huong="co_ban",
         ngan_sach=2000, so_lan=3, thuat_toan=("CSA", "so_qua", [10, 30, 60, 100]), giay=35,
         mo_ta="10, 30, 60 hay 100 con quạ: bao nhiêu quạ là vừa?",
         quan_sat="Cùng ngân sách chấm điểm: ít quạ thì bay được nhiều lượt nhưng dò ít chỗ, nhiều quạ thì dò rộng nhưng ít "
                  "lượt. Kết quả: 30–60 quạ tốt hơn 10 hay 100 quạ."),
    dict(ten="9 · Khảo sát CSA: xác suất phát hiện AP", che_do="khao_sat", co="lon", hat=1, tinh_huong="co_ban",
         ngan_sach=2000, so_lan=3, thuat_toan=("CSA", "AP", [0.0, 0.05, 0.1, 0.2, 0.4]), giay=45,
         mo_ta="Quạ hay bị đánh lừa (khám phá nhiều) hay ít bị lừa (khai thác nhiều) thì tốt hơn?",
         quan_sat="AP = 0: quạ luôn bám theo nhau, chỉ khai thác. AP lớn: quạ hay bị lừa và nhảy ngẫu nhiên, khám phá nhiều. "
                  "Với ngân sách 2.000 lần chấm điểm, AP = 0 cho kết quả tốt nhất: ngân sách ít thì khai thác có lợi. "
                  "Ba lần chạy mỗi giá trị còn dao động, tăng <b>Số lần chạy</b> để kết luận chắc hơn."),
    dict(ten="10 · Khảo sát CSA: độ dài bay fl", che_do="khao_sat", co="lon", hat=1, tinh_huong="co_ban",
         ngan_sach=2000, so_lan=3, thuat_toan=("CSA", "fl", [0.5, 1.0, 2.0, 3.0]), giay=35,
         mo_ta="Quạ nên bay gần chỗ giấu hay bay vượt qua nó?",
         quan_sat="fl nhỏ: quạ chỉ nhích về phía chỗ giấu (tìm gần). fl lớn: quạ bay vượt qua chỗ giấu (tìm xa). "
                  "Kết quả: fl = 1 tốt nhất; fl = 3 bay vượt quá xa nên kém hẳn."),
    dict(ten="11 · Khảo sát GA: xác suất đột biến", che_do="khao_sat", co="lon", hat=1, tinh_huong="co_ban",
         ngan_sach=2000, so_lan=3, thuat_toan=("GA", "p_dot_bien", [0.005, 0.02, 0.05, 0.1]), giay=35,
         mo_ta="Đột biến nhiều hay ít thì GA tìm được lời giải tốt hơn?",
         quan_sat="Mỗi gen bị cộng nhiễu với xác suất này. Với ngân sách 2.000 lần chấm điểm, đột biến càng ít càng tốt: "
                  "đột biến nhiều làm hỏng các lời giải tốt đã tìm được."),
    dict(ten="12 · So sánh mọi tình huống", che_do="tinh_huong", co="vua", hat=1, tinh_huong="co_ban",
         ngan_sach=2000, so_lan=5, thuat_toan=["GA", "CSA"], giay=30,
         mo_ta="GA và CSA trên cả 6 tình huống của mạng vừa: tình huống nào khó nhất?",
         quan_sat="GA và CSA trên cả 6 tình huống của cùng một mạng. Sức chứa chặt và cắt tuyến là hai tình huống khó nhất; "
                  "không phí cố định thì cả hai luôn trúng đáp án chính xác."),
]


def so_lan_chay(kb):
    """Tổng số lần chạy của một kịch bản, ghi trên thẻ."""
    if kb["che_do"] == "khao_sat":
        return kb["so_lan"] * len(kb["thuat_toan"][2])
    return kb["so_lan"] * len(kb["thuat_toan"]) * (6 if kb["che_do"] == "tinh_huong" else 1)
