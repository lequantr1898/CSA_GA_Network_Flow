"""Sinh mạng phân phối 3 tầng: nhà máy -> kho -> cửa hàng (phụ trách: A)."""
import math
import random
from dataclasses import dataclass, replace

# Ba cỡ mạng của thí nghiệm: (số nhà máy, số kho, số cửa hàng)
CO_MANG = {"nho": (2, 3, 4), "vua": (3, 4, 6), "lon": (5, 8, 12)}


@dataclass(frozen=True)
class Mang:
    """Một mạng 3 tầng: cung cầu ở mỗi nút và danh sách tuyến (u, v, sức chứa, cước, phí mở)."""
    ten: str
    cung_cau: dict          # nút -> cung (số dương ở nhà máy), cầu (số âm ở cửa hàng), 0 ở kho
    canh: tuple             # mỗi cạnh: (u, v, sức chứa, chi phí mỗi đơn vị, phí cố định khi mở tuyến)

    @property
    def D(self):
        """Số chiều của bài toán với GA và CSA: mỗi cạnh một khoá."""
        return len(self.canh)

    def khong_phi_co_dinh(self):
        """Cùng mạng nhưng mọi phí cố định bằng 0: bài toán luồng chi phí nhỏ nhất thường, dùng để kiểm chứng."""
        return replace(self, ten=self.ten + "-khong_phi", canh=tuple((u, v, cap, c, 0) for u, v, cap, c, _ in self.canh))

    def tinh_huong(self, ten, bo=None):
        """Biến thể của mạng theo một tình huống trong TINH_HUONG. Báo ValueError nếu mạng mới không chở đủ hàng.

        bo: với "cat_tuyen", số thứ tự tuyến cần cắt; bỏ trống thì cắt tuyến chở nhiều hàng nhất khi mọi khoá bằng 0.5.
        """
        from .giai_ma import giai_ma
        if ten == "co_ban":
            return self
        if ten == "khong_phi":
            return self.khong_phi_co_dinh()
        if ten == "phi_cao":
            canh = [(u, v, cap, c, 3 * f) for u, v, cap, c, f in self.canh]
        elif ten == "phi_thap":
            canh = [(u, v, cap, c, round(0.3 * f)) for u, v, cap, c, f in self.canh]
        elif ten == "chat":
            canh = [(u, v, math.ceil(0.7 * cap), c, f) for u, v, cap, c, f in self.canh]
        elif ten == "cat_tuyen":
            if bo is None:
                luong = giai_ma(self, [0.5] * self.D)[1]
                bo = max(range(self.D), key=luong.__getitem__)
            canh = [e for i, e in enumerate(self.canh) if i != bo]
        else:
            raise KeyError(ten)
        m = replace(self, ten=f"{self.ten}-{ten}", canh=tuple(canh))
        giai_ma(m, [0.5] * m.D)                      # thử chở hàng: không đủ thì báo lỗi ngay
        return m


# Các tình huống để khai thác GA và CSA trên cùng một mạng
TINH_HUONG = {
    "co_ban": "Mạng gốc",
    "phi_cao": "Phí cố định ×3: mở tuyến rất đắt, nên dồn hàng vào ít tuyến",
    "phi_thap": "Phí cố định ×0.3: gần với bài luồng thường",
    "chat": "Sức chứa ×0.7: hàng phải chia ra nhiều đường",
    "cat_tuyen": "Cắt một tuyến (giả lập đường bị chặn), mặc định tuyến chở nhiều hàng nhất",
    "khong_phi": "Không phí cố định: bài luồng thường, có lời giải chính xác để kiểm chứng",
}


def sinh_mang(co="vua", hat_giong=0):
    """Sinh một mạng khả thi, cùng hạt giống thì ra cùng mạng."""
    from .giai_ma import giai_ma            # tránh vòng lặp import

    so_nm, so_kho, so_ch = CO_MANG[co]
    R = random.Random(f"{co}-{hat_giong}")
    for _ in range(100):                     # sinh lại nếu lỡ ra mạng không chở đủ hàng
        cau = [R.randint(20, 40) for _ in range(so_ch)]
        tong = sum(cau)
        ty_le = [R.uniform(1, 2) for _ in range(so_nm)]
        cung = [int(tong * t / sum(ty_le)) for t in ty_le]
        cung[0] += tong - sum(cung)          # làm tròn để tổng cung đúng bằng tổng cầu
        NM = [f"NM{i + 1}" for i in range(so_nm)]
        KHO = [f"K{i + 1}" for i in range(so_kho)]
        CH = [f"CH{i + 1}" for i in range(so_ch)]
        cung_cau = {**dict(zip(NM, cung)), **{k: 0 for k in KHO}, **{c: -d for c, d in zip(CH, cau)}}
        canh = [(a, k, math.ceil(tong / so_kho * R.uniform(0.8, 1.4)), R.randint(2, 9), R.randint(200, 600)) for a in NM for k in KHO]
        canh += [(k, c, math.ceil(max(cau) * R.uniform(1.2, 2.0)), R.randint(2, 9), R.randint(150, 450)) for k in KHO for c in CH]
        m = Mang(f"{co}-{hat_giong}", cung_cau, tuple(canh))
        try:
            giai_ma(m, [0.5] * m.D)
            return m
        except ValueError:                   # bộ giải báo không chở đủ hàng
            continue
    raise RuntimeError("không sinh được mạng khả thi")
