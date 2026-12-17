"""Chạy một loạt lần chạy GA/CSA ở luồng phụ để giao diện không bị đứng.

Giao diện không cần chờ: nó đọc ket_qua, dang, tien_do() vài lần mỗi giây để vẽ tiến trình.
"""
import random
import statistics
import sys
import threading
import time
from dataclasses import dataclass

from luongmang import THUAT_TOAN, MucTieu, doc_a12, lech, mann_whitney, moc_ban_dau, moc_tot_hon

# Thuật toán ở luồng phụ giữ khoá GIL của Python. Với khoảng chuyển luồng mặc định (5 ms), một lần vẽ lại biểu đồ
# ở luồng giao diện có thể mất hàng chục giây; 0,5 ms đưa nó về khoảng 0,1 s, thuật toán chậm đi chừng 20%.
sys.setswitchinterval(0.0005)


@dataclass
class Viec:
    """Một lần chạy. Các lần chạy cùng `nhom` được gom lại khi vẽ và lập bảng."""
    nhom: str                # ví dụ "GA", "CSA · AP = 0.1", "GA · phi_cao"
    tt: str                  # "GA" hoặc "CSA"
    mang: object
    tham_so: dict
    hat: str                 # hạt giống ngẫu nhiên: cùng hạt giống thì chạy lại ra đúng kết quả cũ
    mau: str
    net: str = "-"           # kiểu nét khi vẽ đường hội tụ


class ChayNen:
    """Một lượt chạy gồm nhiều Viec, chạy tuần tự ở luồng phụ."""
    def __init__(self, cac_viec, ngan_sach):
        """Nhận danh sách việc, ngân sách chấm điểm mỗi việc, lấy mốc ban đầu của từng mạng, và bắt đầu luồng phụ ngay."""
        self.cac_viec, self.ngan_sach = cac_viec, ngan_sach
        self.ket_qua = []                    # (Viec, MucTieu, số giây)
        self.moc_dau = {v.mang.ten: moc_ban_dau(v.mang) for v in cac_viec}   # tên mạng -> Moc trước khi chạy
        self.dang = None                     # (Viec, MucTieu) của lần đang chạy
        self.da_dung = False
        self._luong = threading.Thread(target=self._chay, daemon=True)
        self._luong.start()

    def _chay(self):
        """Thân luồng phụ: chạy lần lượt từng việc."""
        for v in self.cac_viec:
            if self.da_dung:
                break
            mt = MucTieu(v.mang, self.ngan_sach)
            self.dang, t0 = (v, mt), time.perf_counter()
            THUAT_TOAN[v.tt](mt, v.mang.D, random.Random(v.hat), **v.tham_so)
            self.ket_qua.append((v, mt, time.perf_counter() - t0))
        self.dang = None

    @property
    def xong(self):
        """True khi luồng phụ đã kết thúc."""
        return not self._luong.is_alive()

    def tien_do(self):
        """Tỉ lệ đã xong từ 0 tới 1, tính cả phần đã chấm của việc đang chạy."""
        dang = self.dang                     # đọc một lần: luồng phụ có thể đổi nó bất cứ lúc nào
        phan = dang[1].so_lan / self.ngan_sach if dang else 0
        return min(1.0, (len(self.ket_qua) + phan) / max(1, len(self.cac_viec)))

    def dung(self):
        """Xin dừng: việc đang chạy hết ngân sách ở lần chấm điểm kế tiếp, các việc sau bị bỏ."""
        self.da_dung = True
        dang = self.dang
        if dang:
            dang[1].ngan_sach = dang[1].so_lan   # hết ngân sách ngay: thuật toán tự dừng ở lần chấm điểm kế tiếp

    def moc(self, ten):
        """Mốc của mạng ten: rẻ nhất giữa mốc ban đầu và mọi lần chạy của lượt này, kể cả lần đang chạy."""
        dang = self.dang                     # đọc một lần: luồng phụ có thể đổi nó bất cứ lúc nào
        ds = [mt for v, mt, _ in self.ket_qua if v.mang.ten == ten] + ([dang[1]] if dang and dang[0].mang.ten == ten else [])
        return moc_tot_hon(self.moc_dau[ten], ds)

    def lech(self, mt):
        """Độ lệch (%) của lần chạy mt so với mốc của đúng mạng đó."""
        return lech(mt.tot_nhat, self.moc(mt.mang.ten))

    def theo_nhom(self):
        """nhóm -> danh sách (Viec, MucTieu, giây), giữ đúng thứ tự xuất hiện của nhóm."""
        nhom = {}
        for kq in self.ket_qua:
            nhom.setdefault(kq[0].nhom, []).append(kq)
        return nhom

    def thong_ke(self):
        """Mỗi nhóm một dòng số liệu cho bảng và biểu đồ."""
        dong, moc = [], {ten: self.moc(ten) for ten in self.moc_dau}
        for ten, ds in self.theo_nhom().items():
            v, cp = ds[0][0], [mt.tot_nhat for _, mt, _ in ds]
            lech_ds = [lech(mt.tot_nhat, moc[v.mang.ten]) for _, mt, _ in ds]
            dong.append(dict(
                nhom=ten, tt=v.tt, mang=v.mang.ten, mau=v.mau, so_lan=len(ds), tot=min(cp), tb=statistics.mean(cp),
                trung_vi=statistics.median(cp), xau=max(cp), dlc=statistics.pstdev(cp), moc=moc[v.mang.ten].chi_phi,
                lech=lech_ds, lech_tot=min(lech_ds), lech_xau=max(lech_ds), lech_tb=statistics.mean(lech_ds),
                lech_dlc=statistics.pstdev(lech_ds), trung=sum(abs(x) < 1e-9 for x in lech_ds),
                lan_tim=statistics.mean(mt.cai_thien[-1][0] if mt.cai_thien else 0 for _, mt, _ in ds),
                giay=statistics.mean(g for *_, g in ds)))
        return dong

    def tung_lan(self):
        """Mỗi lần chạy một dòng: chi phí, độ lệch, lần chấm điểm tìm ra lời giải cuối, số lần cải thiện, thời gian."""
        dem, dong, moc = {}, [], {ten: self.moc(ten) for ten in self.moc_dau}
        for v, mt, giay in self.ket_qua:
            dem[v.nhom] = dem.get(v.nhom, 0) + 1
            l = lech(mt.tot_nhat, moc[v.mang.ten])
            dong.append(dict(nhom=v.nhom, tt=v.tt, mang=v.mang.ten, mau=v.mau, lan=dem[v.nhom], hat=v.hat, tham_so=v.tham_so,
                             chi_phi=mt.tot_nhat, lech=l, trung=abs(l) < 1e-9,
                             lan_tim=mt.cai_thien[-1][0] if mt.cai_thien else 0, so_cai_thien=len(mt.cai_thien), giay=giay))
        return dong

    def kiem_dinh(self, muc=0.05):
        """Kiểm định Mann-Whitney U cho chi phí của GA và CSA trên từng mạng có đủ cả hai thuật toán."""
        theo_mang = {}
        for v, mt, _ in self.ket_qua:
            theo_mang.setdefault(v.mang.ten, {}).setdefault(v.tt, set()).add(v.nhom)
            theo_mang[v.mang.ten].setdefault((v.tt, "cp"), []).append(mt.tot_nhat)
        dong = []
        for mang, d in theo_mang.items():
            if len(d.get("GA", ())) != 1 or len(d.get("CSA", ())) != 1:
                continue                                  # khảo sát tham số chỉ có một thuật toán: không có cặp để so
            ga, csa = d[("GA", "cp")], d[("CSA", "cp")]
            u, z, p, a12 = mann_whitney(ga, csa)
            ket_luan = "không khác biệt có ý nghĩa" if p >= muc else ("GA" if a12 > 0.5 else "CSA") + " tốt hơn có ý nghĩa"
            dong.append(dict(mang=mang, n_ga=len(ga), n_csa=len(csa), u=u, z=z, p=p, a12=a12, hieu_ung=doc_a12(a12),
                             ket_luan=ket_luan))
        return dong
