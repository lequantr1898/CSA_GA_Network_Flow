"""Kiểm định thống kê để so GA và CSA (phụ trách: D). Tự cài đặt, chỉ dùng thư viện chuẩn.

Hai thuật toán chạy với các hạt giống khác nhau nên hai mẫu độ lệch là độc lập: dùng kiểm định Mann-Whitney U
(không giả định phân phối chuẩn, hợp với độ lệch thường dồn về 0). Kèm độ lớn hiệu ứng A12 của Vargha-Delaney.
"""
import math


def hang(gia_tri):
    """Hạng từ 1 tới n; các giá trị bằng nhau nhận hạng trung bình."""
    thu_tu = sorted(range(len(gia_tri)), key=gia_tri.__getitem__)
    h = [0.0] * len(gia_tri)
    i = 0
    while i < len(thu_tu):
        j = i
        while j + 1 < len(thu_tu) and gia_tri[thu_tu[j + 1]] == gia_tri[thu_tu[i]]:
            j += 1
        for k in range(i, j + 1):
            h[thu_tu[k]] = (i + j) / 2 + 1
        i = j + 1
    return h


def mann_whitney(a, b):
    """Kiểm định hai phía: a và b có cùng phân phối không.

    Trả về (U của a, z, p, A12). Dùng xấp xỉ chuẩn có hiệu chỉnh hạng bằng nhau và hiệu chỉnh liên tục 0,5,
    đủ tốt khi mỗi mẫu có từ khoảng 10 phần tử. A12 = xác suất một lần chạy của a cho giá trị NHỎ hơn b
    (cộng nửa xác suất bằng nhau); với độ lệch, A12 > 0,5 nghĩa là a thường tốt hơn b.
    """
    n1, n2 = len(a), len(b)
    h = hang(list(a) + list(b))
    u = sum(h[:n1]) - n1 * (n1 + 1) / 2
    n = n1 + n2
    dem = {}
    for v in list(a) + list(b):
        dem[v] = dem.get(v, 0) + 1
    phuong_sai = n1 * n2 / 12 * ((n + 1) - sum(t ** 3 - t for t in dem.values()) / (n * (n - 1)))
    a12 = 1 - u / (n1 * n2)
    if phuong_sai <= 0:                                   # mọi giá trị bằng nhau: không có khác biệt nào để kiểm
        return u, 0.0, 1.0, 0.5
    lech = u - n1 * n2 / 2
    z = (lech - math.copysign(0.5, lech)) / math.sqrt(phuong_sai) if lech else 0.0
    return u, z, math.erfc(abs(z) / math.sqrt(2)), a12


def doc_a12(a12):
    """Đọc độ lớn hiệu ứng theo ngưỡng thường dùng của Vargha-Delaney."""
    d = abs(a12 - 0.5)
    return "không đáng kể" if d < 0.06 else "nhỏ" if d < 0.14 else "vừa" if d < 0.21 else "lớn"
