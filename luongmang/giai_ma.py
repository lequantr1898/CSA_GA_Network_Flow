"""Bộ giải mã: bộ khoá -> chi phí đã nắn -> luồng chi phí nhỏ nhất chính xác -> luồng luôn hợp lệ (phụ trách: B).

Mỗi cạnh e có một khoá k_e trong [0, 1]. Chi phí nắn:  w_e = (c_e + f_e / u_e) × (0.25 + 1.5 × k_e).
Khi mọi khoá bằng 0.5, đây đúng là cách tuyến tính hoá cổ điển dùng chi phí c_e + f_e / u_e.
"""
from heapq import heappop, heappush

VO_CUC = float("inf")


def luong_nho_nhat(cung_cau, canh):
    """Luồng chi phí nhỏ nhất, tự cài đặt: tìm đường ngắn nhất liên tiếp (successive shortest path).

    cung_cau: nút -> cung (dương) / cầu (âm).  canh: danh sách (u, v, sức chứa, trọng số >= 0).
    Thêm nút nguồn S nối tới mọi nhà máy và nút đích T nhận từ mọi cửa hàng. Lặp lại: tìm đường rẻ nhất từ S tới T
    trên đồ thị còn dư (Dijkstra, dùng thế vị để cạnh ngược có trọng số âm vẫn chạy được), đẩy hàng hết mức
    đường đó còn chở được, cho tới khi đủ hàng. Trả về lượng hàng trên từng cạnh của `canh`.
    """
    so = {nut: i for i, nut in enumerate(cung_cau)}
    S, T = len(so), len(so) + 1
    ke = [[] for _ in range(len(so) + 2)]          # mỗi cung còn dư: [đỉnh tới, sức chứa còn dư, trọng số, vị trí cung ngược]

    def them(a, b, cap, w):
        """Thêm cung a → b và cung ngược của nó vào đồ thị còn dư; trả về vị trí cung xuôi."""
        ke[a].append([b, cap, w, len(ke[b])])
        ke[b].append([a, 0, -w, len(ke[a]) - 1])  # cung ngược: cho phép "trả hàng lại" khi tìm được đường tốt hơn
        return a, len(ke[a]) - 1

    vi_tri = [them(so[u], so[v], cap, w) for u, v, cap, w in canh]
    con_thieu = 0
    for nut, b in cung_cau.items():
        if b > 0:
            them(S, so[nut], b, 0)
            con_thieu += b
        elif b < 0:
            them(so[nut], T, -b, 0)

    the_vi = [0] * len(ke)                          # thế vị: giữ mọi trọng số đã điều chỉnh >= 0 cho Dijkstra
    while con_thieu:
        dist, truoc, heap = [VO_CUC] * len(ke), [None] * len(ke), [(0, S)]
        dist[S] = 0
        while heap:                                 # Dijkstra
            d, a = heappop(heap)
            if d > dist[a]:
                continue
            for j, (b, cap, w, _) in enumerate(ke[a]):
                if cap and d + w + the_vi[a] - the_vi[b] < dist[b]:
                    dist[b] = d + w + the_vi[a] - the_vi[b]
                    truoc[b] = (a, j)
                    heappush(heap, (dist[b], b))
        if dist[T] == VO_CUC:
            raise ValueError("mạng không chở đủ hàng từ nhà máy tới cửa hàng")
        for v in range(len(ke)):
            the_vi[v] += min(dist[v], dist[T])
        day, v = con_thieu, T                       # lượng đẩy được = sức chứa còn dư nhỏ nhất trên đường
        while v != S:
            a, j = truoc[v]
            day = min(day, ke[a][j][1])
            v = a
        v = T
        while v != S:                               # đẩy hàng, cập nhật cung xuôi và cung ngược
            a, j = truoc[v]
            cung = ke[a][j]
            cung[1] -= day
            ke[cung[0]][cung[3]][1] += day
            v = a
        con_thieu -= day
    return [cap - ke[a][j][1] for (a, j), (_, _, cap, _) in zip(vi_tri, canh)]


def chi_phi(mang, luong):
    """Chi phí thật: phí vận chuyển + phí cố định của mọi tuyến có hàng đi qua."""
    return sum(c * x + (f if x > 0 else 0) for (_, _, _, c, f), x in zip(mang.canh, luong))


def giai_ma(mang, khoa):
    """Trả về (chi phí thật, luồng trên từng cạnh)."""
    canh = [(u, v, cap, int(round(1000 * (c + f / cap) * (0.25 + 1.5 * k)))) for (u, v, cap, c, f), k in zip(mang.canh, khoa)]
    luong = luong_nho_nhat(mang.cung_cau, canh)
    return chi_phi(mang, luong), luong


def tuyen_tinh_hoa(mang):
    """Lời giải của bộ khoá trung tính (mọi khoá bằng 0.5): chi phí gốc c + f/u. Dùng làm mốc tạm và để tự kiểm tra, không dùng để so sánh."""
    return giai_ma(mang, [0.5] * mang.D)


def luong_hop_le(mang, luong):
    """Kiểm tra bảo toàn luồng ở mọi nút và sức chứa ở mọi cạnh."""
    can_bang = dict.fromkeys(mang.cung_cau, 0)
    for (u, v, cap, _, _), x in zip(mang.canh, luong):
        if x < 0 or x > cap:
            return False
        can_bang[u] += x
        can_bang[v] -= x
    return all(can_bang[n] == b for n, b in mang.cung_cau.items())


class MucTieu:
    """Hàm mục tiêu có đếm số lần chấm điểm, để GA và CSA dùng đúng cùng một ngân sách.

    Gọi muc_tieu(khoa) để chấm điểm một bộ khoá. Thuật toán dừng khi muc_tieu.het là True.
    """

    def __init__(self, mang, ngan_sach):
        """Mục tiêu trên mạng với ngân sách chấm điểm; chưa chấm lần nào."""
        self.mang, self.ngan_sach = mang, ngan_sach
        self.so_lan = 0
        self.tot_nhat, self.khoa_tot = float("inf"), None
        self.lich_su = []                    # điểm tốt nhất sau mỗi lần chấm điểm
        self.cai_thien = []                  # (lần chấm điểm thứ mấy, điểm, bộ khoá) mỗi khi tìm được lời giải tốt hơn

    @property
    def het(self):
        """True khi đã dùng hết ngân sách chấm điểm."""
        return self.so_lan >= self.ngan_sach

    def __call__(self, khoa):
        """Chấm điểm một bộ khoá: giải mã, đếm, ghi lại nếu tốt hơn; trả về chi phí thật."""
        diem, _ = giai_ma(self.mang, khoa)
        self.so_lan += 1
        if diem < self.tot_nhat:
            self.tot_nhat, self.khoa_tot = diem, list(khoa)
            self.cai_thien.append((self.so_lan, diem, self.khoa_tot))
        self.lich_su.append(self.tot_nhat)
        return diem
