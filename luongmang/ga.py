"""Thuật toán di truyền mã hoá số thực (phụ trách: B).

Mỗi cá thể là một bộ D khoá trong [0, 1]. Chọn lọc giải đấu, lai BLX-alpha, đột biến Gauss, giữ cá thể tốt nhất.
"""


def ga(muc_tieu, D, rng, kich_thuoc=60, p_lai=0.9, alpha=0.5, sigma=0.3, giai_dau=2, p_dot_bien=0.02):
    """Chạy tới khi muc_tieu hết ngân sách. Kết quả nằm trong muc_tieu.tot_nhat và muc_tieu.khoa_tot.

    p_dot_bien: xác suất đột biến mỗi gen; None nghĩa là 1/D.
    Mặc định chọn bằng chinh_tham_so.py trên lon-1, kiểm lại trên lon-2, lon-3, vua-2
    (cũ: quần thể 30, giải đấu 3, sigma 0.15, đột biến 1/D; GA chững sớm ở mạng 136 cạnh).
    """
    kep = lambda v: min(1.0, max(0.0, v))
    if p_dot_bien is None:
        p_dot_bien = 1 / D
    quan_the = [[rng.random() for _ in range(D)] for _ in range(kich_thuoc)]
    diem = []
    for ca_the in quan_the:
        if muc_tieu.het:
            return
        diem.append(muc_tieu(ca_the))

    def chon():                                          # chọn lọc giải đấu: bốc vài con, lấy con tốt nhất
        """Chọn lọc giải đấu: bốc ngẫu nhiên giai_dau cá thể, trả về con có chi phí thấp nhất."""
        ung_vien = rng.sample(range(len(quan_the)), giai_dau)
        return quan_the[min(ung_vien, key=diem.__getitem__)]

    while not muc_tieu.het:
        tot = min(range(len(quan_the)), key=diem.__getitem__)
        the_he_moi, diem_moi = [quan_the[tot][:]], [diem[tot]]          # tinh hoa: giữ cá thể tốt nhất
        while len(the_he_moi) < kich_thuoc and not muc_tieu.het:
            cha, me = chon(), chon()
            if rng.random() < p_lai:                     # lai BLX-alpha: gen con nằm quanh khoảng giữa gen cha và mẹ
                con = []
                for a, b in zip(cha, me):
                    lo, hi = min(a, b), max(a, b)
                    con.append(rng.uniform(lo - alpha * (hi - lo), hi + alpha * (hi - lo)))
            else:
                con = cha[:]
            con = [kep(v + rng.gauss(0, sigma)) if rng.random() < p_dot_bien else kep(v) for v in con]   # đột biến Gauss
            the_he_moi.append(con)
            diem_moi.append(muc_tieu(con))
        quan_the, diem = the_he_moi, diem_moi
