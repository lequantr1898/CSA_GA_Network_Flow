"""Crow Search Algorithm trên các bộ khoá trong [0, 1] (phụ trách: C).

Giữ đúng các bước của Algorithm 7 (sách của Slowik, chương 8) như ở seminar; chỉ khác là miền tìm kiếm là [0, 1]
và thuật toán dừng theo ngân sách lần chấm điểm để so công bằng với GA.
"""


def csa(muc_tieu, D, rng, so_qua=60, AP=0.2, fl=1.0):
    """Chạy tới khi muc_tieu hết ngân sách. Kết quả nằm trong muc_tieu.tot_nhat và muc_tieu.khoa_tot.

    Mặc định chọn bằng chinh_tham_so.py trên lon-1 (lưới AP 0.02–0.2, fl 1–3, số quạ 15–60). So với cấu hình cũ
    (30 quạ, AP 0.1, fl 2), lệch trung bình trên lon-2, lon-3, vua-2 giảm 3,55% → 2,90%
    (ket_qua/chinh_tham_so/csa_cu_va_moi.txt). Số quạ ảnh hưởng rõ nhất; AP và fl nằm trong độ nhiễu của 5 lần chạy.
    """
    # Bước 1: thả bầy quạ, mỗi con nhớ luôn chỗ đang đậu
    C = [[rng.random() for _ in range(D)] for _ in range(so_qua)]
    M = [c[:] for c in C]
    diem_nho = []
    for m in M:
        if muc_tieu.het:
            return
        diem_nho.append(muc_tieu(m))

    while not muc_tieu.het:
        # Bước 2 và 3: cả bầy bay, nhìn vào trí nhớ của lượt trước, rồi kéo về [0, 1]
        for i in range(so_qua):
            k = int(rng.random() * so_qua)               # chọn đại một con quạ k để bám
            if rng.random() >= AP:                       # quạ k không hay biết: bám theo (công thức 8.3)
                ri = rng.random()
                C[i] = [c + ri * fl * (m - c) for c, m in zip(C[i], M[k])]
            else:                                        # quạ k phát hiện: bị lừa, nhảy ngẫu nhiên (công thức 8.4)
                C[i] = [rng.random() for _ in range(D)]
            C[i] = [min(1.0, max(0.0, v)) for v in C[i]]
        # Bước 4: chấm điểm, chỗ mới tốt hơn thì nhớ
        for i in range(so_qua):
            if muc_tieu.het:
                return
            d = muc_tieu(C[i])
            if d < diem_nho[i]:
                M[i], diem_nho[i] = C[i][:], d
