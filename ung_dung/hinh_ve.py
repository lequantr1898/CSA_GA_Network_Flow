"""Các hình vẽ thẳng bằng QPainter: mạng luồng hàng (có hàng chạy trên tuyến), đường hội tụ, biểu đồ điểm, biểu đồ cột,
bảng xếp hạng.

Vẽ bằng Qt thay cho matplotlib: nét sắc ở mọi tỉ lệ màn hình, vẽ lại đủ nhanh để cập nhật mượt trong lúc chạy, và cùng
một hàm vẽ dùng được để xuất PNG hoặc SVG cho báo cáo.
"""
import math
import random
from datetime import datetime

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFontMetricsF, QImage, QPainter, QPainterPath, QPen
from PySide6.QtSvg import QSvgGenerator
from PySide6.QtWidgets import QFileDialog, QToolTip, QWidget

from .kieu import CHU, CHU_MO, CHU_PHU, DO, MAU, NHAN, co, mau, phong

LUOI = "#edf0f5"


def so_vn(x, le=0):
    """Viết số kiểu Việt Nam: 12.345,6"""
    return f"{x:,.{le}f}".replace(",", " ").replace(".", ",").replace(" ", ".")


def gon(x):
    """Số trên trục: bỏ số 0 thừa, dấu phẩy thập phân, dấu chấm ngăn hàng nghìn."""
    return so_vn(x) if abs(x) >= 1000 else f"{x:.4g}".replace(".", ",")


def moc(a, b, n=5):
    """Các mốc tròn trên trục, phủ trọn đoạn [a, b]."""
    if b <= a:
        b = a + 1
    tho = (b - a) / n
    mu = 10 ** math.floor(math.log10(tho))
    buoc = next(k * mu for k in (1, 2, 2.5, 5, 10) if k * mu >= tho * 0.999)
    dau, cuoi = math.floor(a / buoc + 1e-9) * buoc, math.ceil(b / buoc - 1e-9) * buoc
    return [dau + i * buoc for i in range(round((cuoi - dau) / buoc) + 1)]


def but(ma, day=1.0, mo=1.0, net=Qt.PenStyle.SolidLine):
    """Bút vẽ nét tròn đầu với màu, độ dày, độ mờ và kiểu nét cho trước."""
    p = QPen(mau(ma, mo), day)
    p.setStyle(net)
    p.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    return p


def chu(p, x, y, noi_dung, f, ma=CHU, can=Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, rong=2000):
    """Viết chữ quanh điểm (x, y): can quyết định điểm đó là mép trái, giữa hay mép phải của chữ."""
    p.setFont(f)
    p.setPen(QColor(ma))
    h = QFontMetricsF(f).height() * (noi_dung.count("\n") + 1)
    x0 = x if can & Qt.AlignmentFlag.AlignLeft else x - rong if can & Qt.AlignmentFlag.AlignRight else x - rong / 2
    y0 = y - h / 2 if can & Qt.AlignmentFlag.AlignVCenter else y if can & Qt.AlignmentFlag.AlignTop else y - h
    p.drawText(QRectF(x0, y0, rong, h), int(can), noi_dung)


class HinhVe(QWidget):
    """Lớp chung: tự vẽ trạng thái trống, xuất PNG/SVG bằng chính hàm vẽ."""
    trong_chu = ""

    def __init__(self):
        """Kích thước nhỏ nhất theo tỉ lệ màn hình."""
        super().__init__()
        self.setMinimumSize(co(220), co(150))

    def co_du_lieu(self):
        """Lớp con trả True khi có gì để vẽ; mặc định là chưa."""
        return False

    def paintEvent(self, _):
        """Qt gọi khi cần vẽ lại: vẽ bằng ve() hoặc dòng chữ trạng thái trống."""
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._ve_het(p, QRectF(self.rect()))
        p.end()

    def _ve_het(self, p, r):
        """Vẽ toàn bộ lên một QPainter bất kỳ (màn hình, ảnh PNG hoặc SVG)."""
        if self.co_du_lieu():
            self.ve(p, r)
        else:
            chu(p, r.center().x(), r.center().y(), self.trong_chu, phong(10.5), CHU_PHU,
                Qt.AlignmentFlag.AlignCenter, r.width())

    def luu(self, goi_y, tieu_de="", mo_ta=""):
        """Hỏi tên tệp rồi xuất hình ra PNG hoặc SVG, kèm tiêu đề và mô tả thiết lập nếu có."""
        tep, _ = QFileDialog.getSaveFileName(self, "Lưu hình", f"{goi_y}.png", "Ảnh PNG (*.png);;Ảnh vector SVG (*.svg)")
        if tep:
            self.xuat(tep, tieu_de, mo_ta)

    def xuat(self, tep, tieu_de="", mo_ta=""):
        """Ghi hình ra tệp: tiêu đề và mô tả ở trên, hình ở giữa, dòng nguồn và thời điểm xuất ở dưới.

        PNG vẽ gấp 3 độ phân giải (đủ nét khi in trong báo cáo); SVG là ảnh vector, phóng to bao nhiêu cũng nét."""
        w, h, le = self.width(), self.height(), co(16)
        f_td, f_mt, f_cuoi = phong(12.5, True), phong(9), phong(8)
        cao = lambda f, chu: QFontMetricsF(f).boundingRect(QRectF(0, 0, w - 2 * le, 10000),
                                                           int(Qt.TextFlag.TextWordWrap), chu).height() if chu else 0
        h_td, h_mt, h_cuoi = cao(f_td, tieu_de), cao(f_mt, mo_ta), QFontMetricsF(f_cuoi).height()
        tren = le + h_td + (co(4) if tieu_de and mo_ta else 0) + h_mt + (co(10) if tieu_de or mo_ta else 0)
        H = int(tren + h + co(6) + h_cuoi + le)
        if tep.lower().endswith(".svg"):
            g = QSvgGenerator()
            g.setFileName(tep)
            g.setSize(QSize(w, H))
            g.setViewBox(QRectF(0, 0, w, H))
            g.setTitle(tieu_de or "Hình")
            g.setDescription(mo_ta)
        else:
            g = QImage(w * 3, H * 3, QImage.Format.Format_ARGB32)
            g.setDevicePixelRatio(3)
        p = QPainter(g)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        p.fillRect(QRectF(0, 0, w, H), QColor("white"))
        bao = int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap)
        if tieu_de:
            p.setFont(f_td)
            p.setPen(QColor(CHU))
            p.drawText(QRectF(le, le, w - 2 * le, h_td), bao, tieu_de)
        if mo_ta:
            p.setFont(f_mt)
            p.setPen(QColor(CHU_PHU))
            p.drawText(QRectF(le, le + h_td + (co(4) if tieu_de else 0), w - 2 * le, h_mt), bao, mo_ta)
        p.save()
        p.translate(0, tren)
        self._ve_het(p, QRectF(0, 0, w, h))
        p.restore()
        cuoi = f"GA và Crow Search Algorithm cho bài toán luồng mạng · Nhóm 4 · xuất lúc {datetime.now():%H:%M %d/%m/%Y}"
        chu(p, w - le, tren + h + co(6) + h_cuoi / 2, cuoi, f_cuoi, CHU_MO, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            w - 2 * le)
        p.end()
        if isinstance(g, QImage):
            g.save(tep)


class Truc:
    """Khung trục: đổi toạ độ dữ liệu sang điểm ảnh, vẽ lưới, mốc và nhãn trục."""

    def __init__(self, p, r, x0, x1, y0, y1, nhan_y="", nhan_x="", nhan_loai=None):
        """Tính khung vẽ từ khoảng giá trị, vẽ lưới, mốc, nhãn trục."""
        self.p, f = p, phong(8.5)
        fm = QFontMetricsF(f)
        self.moc_y = moc(y0, y1)
        self.y0, self.y1 = self.moc_y[0], self.moc_y[-1]
        if nhan_loai is not None:                      # trục x là các nhóm 0, 1, ..., n-1
            self.x0, self.x1, self.moc_x = -0.5, len(nhan_loai) - 0.5, list(range(len(nhan_loai)))
            nhan_moc_x = nhan_loai
        else:
            self.moc_x = [m for m in moc(x0, x1, 6) if x0 - 1e-9 <= m <= x1 + 1e-9]
            self.x0, self.x1 = x0, x1
            nhan_moc_x = [gon(m) for m in self.moc_x]
        rong_y = max(fm.horizontalAdvance(gon(m)) for m in self.moc_y)
        trai = r.left() + rong_y + co(10) + (fm.height() + co(6) if nhan_y else 0)
        duoi = r.bottom() - fm.height() * (2.3 if nhan_x else 1.4) - co(4)
        phai = r.right() - max(co(10), fm.horizontalAdvance(nhan_moc_x[-1]) / 2 + co(4)) if nhan_moc_x else r.right() - co(10)
        self.khung = QRectF(trai, r.top() + co(8), phai - trai, duoi - r.top() - co(8))
        k = self.khung
        p.setPen(but(LUOI, 1))
        for m in self.moc_y:
            y = self.Y(m)
            p.drawLine(QPointF(k.left(), y), QPointF(k.right(), y))
            chu(p, k.left() - co(8), y, gon(m), f, CHU_PHU, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, 200)
            p.setPen(but(LUOI, 1))
        for m, nhan in zip(self.moc_x, nhan_moc_x):
            chu(p, self.X(m), k.bottom() + co(6), nhan, f, CHU_PHU, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, 300)
        p.setPen(but("#cfd6e2", 1))
        p.drawLine(k.bottomLeft(), k.bottomRight())
        if nhan_x:
            chu(p, k.center().x(), r.bottom(), nhan_x, f, CHU_PHU, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, k.width())
        if nhan_y:
            p.save()
            p.translate(r.left() + fm.height() / 2, k.center().y())
            p.rotate(-90)
            chu(p, 0, 0, nhan_y, f, CHU_PHU, Qt.AlignmentFlag.AlignCenter, k.height())
            p.restore()

    def X(self, v):
        """Toạ độ điểm ảnh theo chiều ngang của giá trị v."""
        return self.khung.left() + (v - self.x0) / (self.x1 - self.x0) * self.khung.width()

    def Y(self, v):
        """Toạ độ điểm ảnh theo chiều dọc của giá trị v."""
        return self.khung.bottom() - (v - self.y0) / (self.y1 - self.y0) * self.khung.height()

    def duong_moc(self, nhan="mốc"):
        """Đường đứt nét xanh lá ở mức 0% (đúng mốc: lời giải tốt nhất đã biết)."""
        y = self.Y(0)
        self.p.setPen(but(MAU["MOC"], co(1.5), 1, Qt.PenStyle.DashLine))
        self.p.drawLine(QPointF(self.khung.left(), y), QPointF(self.khung.right(), y))
        chu(self.p, self.khung.right() - co(4), y - co(9), nhan, phong(8, True), MAU["MOC"],
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, 300)


def chu_giai(p, k, muc):
    """Chú giải góc trên bên phải: muc là danh sách (tên, màu, kiểu nét)."""
    f = phong(8.5)
    fm = QFontMetricsF(f)
    y = k.top() + co(6)
    for ten, ma, net in muc:
        rong = fm.horizontalAdvance(ten)
        x = k.right() - rong - co(30)
        p.setPen(but(ma, co(3), 1, net))
        p.drawLine(QPointF(x, y + fm.height() / 2), QPointF(x + co(18), y + fm.height() / 2))
        chu(p, x + co(24), y + fm.height() / 2, ten, f, CHU)
        y += fm.height() + co(4)


# ================= đường hội tụ =================
class DoThiHoiTu(HinhVe):
    """Đường hội tụ: chi phí (hoặc độ lệch) tốt nhất theo số lần chấm điểm, dạng bậc thang."""
    trong_chu = "Chưa có lần chạy nào.\nBấm Chạy để xem lời giải tốt dần lên."

    def __init__(self):
        """Chưa có đường nào."""
        super().__init__()
        self.duong, self.ngan_sach, self.theo_lech = [], 1, True

    def dat(self, duong, ngan_sach, theo_lech):
        """duong: danh sách (dãy giá trị theo từng lần chấm điểm, màu, độ dày, độ mờ, tên chú giải hoặc None)."""
        self.duong, self.ngan_sach, self.theo_lech = [d for d in duong if d[0]], ngan_sach, theo_lech
        self.update()

    def co_du_lieu(self):
        """Có ít nhất một đường để vẽ."""
        return bool(self.duong)

    def ve(self, p, r):
        # cắt phần đầu quá cao: trục dọc lấy theo giá trị ở khoảng 5% ngân sách
        """Vẽ trục, đường mốc (nếu đo theo độ lệch), các đường bậc thang và chú giải."""
        dau = [d[0][min(len(d[0]) - 1, max(20, self.ngan_sach // 20))] for d in self.duong]
        if self.theo_lech:
            t = Truc(p, r, 0, self.ngan_sach, 0, max(max(dau) * 1.08, 0.5), "lệch so với mốc (%)", "số lần chấm điểm")
        else:
            thap = min(min(d[0]) for d in self.duong)
            t = Truc(p, r, 0, self.ngan_sach, thap * 0.98, max(dau) * 1.02, "chi phí", "số lần chấm điểm")
        if self.theo_lech:
            t.duong_moc()
        p.save()
        p.setClipRect(t.khung.adjusted(0, -co(2), 0, co(2)))
        for gia_tri, ma, day, mo, _ in self.duong:
            buoc = max(1, len(gia_tri) // 500)
            duong = QPainterPath(QPointF(t.X(1), t.Y(gia_tri[0])))
            truoc = gia_tri[0]
            for i in range(buoc, len(gia_tri), buoc):     # bậc thang: chỉ giảm khi tìm được lời giải tốt hơn
                if gia_tri[i] != truoc:
                    duong.lineTo(QPointF(t.X(i + 1), t.Y(truoc)))
                    duong.lineTo(QPointF(t.X(i + 1), t.Y(gia_tri[i])))
                    truoc = gia_tri[i]
            duong.lineTo(QPointF(t.X(len(gia_tri)), t.Y(gia_tri[-1])))
            p.setPen(but(ma, co(day), mo))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(duong)
        p.restore()
        chu_giai(p, t.khung, [(ten, ma, Qt.PenStyle.SolidLine) for _, ma, _, _, ten in self.duong if ten])


# ================= biểu đồ điểm: mỗi nhóm một cột chấm =================
class DoThiDiem(HinhVe):
    """Biểu đồ điểm theo nhóm: chấm từng lần chạy, trung bình và độ lệch chuẩn, dải tô nhóm tốt nhất."""
    trong_chu = "Chưa có kết quả."

    def __init__(self):
        """Chưa có nhóm nào."""
        super().__init__()
        self.nhom, self.nhan_x, self.noi = [], "", False

    def dat(self, nhom, nhan_x="", noi=False):
        """nhom: danh sách dict(nhan, mau, ds: các giá trị, tb, dlc). noi: nối các trung bình bằng một đường."""
        self.nhom, self.nhan_x, self.noi = nhom, nhan_x, noi
        self.update()

    def co_du_lieu(self):
        """Có ít nhất một nhóm để vẽ."""
        return bool(self.nhom)

    def ve(self, p, r):
        """Vẽ dải tốt nhất, đường mốc, chấm từng lần chạy, trung bình và thanh độ lệch chuẩn."""
        cao = max(max(n["ds"]) for n in self.nhom)
        t = Truc(p, r, 0, 0, 0, max(cao * 1.15, 0.5), "lệch so với mốc (%)", self.nhan_x, [n["nhan"] for n in self.nhom])
        k = t.khung
        if len(self.nhom) > 1:                         # tô dải xanh nhạt sau nhóm tốt nhất
            tot = min(range(len(self.nhom)), key=lambda i: self.nhom[i]["tb"])
            x = t.X(tot)
            rong = k.width() / len(self.nhom) * 0.62
            p.fillRect(QRectF(x - rong / 2, k.top(), rong, k.height()), mau(MAU["MOC"], 0.07))
            chu(p, x, k.top() + co(4), "tốt nhất", phong(8.5, True), MAU["MOC"], Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, 200)
        t.duong_moc()
        if self.noi:
            duong = QPainterPath(QPointF(t.X(0), t.Y(self.nhom[0]["tb"])))
            for i, n in enumerate(self.nhom[1:], 1):
                duong.lineTo(QPointF(t.X(i), t.Y(n["tb"])))
            p.setPen(but(self.nhom[0]["mau"], co(2), 0.55))
            p.drawPath(duong)
        rng = random.Random(0)
        for i, n in enumerate(self.nhom):
            x = t.X(i)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(mau(n["mau"], 0.4))
            for v in n["ds"]:
                p.drawEllipse(QPointF(x + rng.uniform(-1, 1) * co(9), t.Y(v)), co(3.2), co(3.2))
            tren, duoi = t.Y(n["tb"] + n["dlc"]), t.Y(max(0, n["tb"] - n["dlc"]))
            p.setPen(but(n["mau"], co(1.8)))
            p.drawLine(QPointF(x, tren), QPointF(x, duoi))
            for y in (tren, duoi):
                p.drawLine(QPointF(x - co(6), y), QPointF(x + co(6), y))
            p.setPen(but("white", co(2)))
            p.setBrush(QColor(n["mau"]))
            p.drawEllipse(QPointF(x, t.Y(n["tb"])), co(7), co(7))
            chu(p, x + co(12), t.Y(n["tb"]), f"{so_vn(n['tb'], 2)}%", phong(9, True), CHU)


# ================= biểu đồ cột đôi =================
class DoThiCot(HinhVe):
    """Biểu đồ cột đôi GA / CSA theo từng nhóm, có thanh độ lệch chuẩn."""
    trong_chu = "Chưa có kết quả."

    def __init__(self):
        """Chưa có cột nào."""
        super().__init__()
        self.nhan, self.chuoi = [], []

    def dat(self, nhan, chuoi):
        """nhan: tên các nhóm trên trục x. chuoi: danh sách (tên, màu, [(trung bình, độ lệch chuẩn, chữ trên cột) hoặc None])."""
        self.nhan, self.chuoi = nhan, chuoi
        self.update()

    def co_du_lieu(self):
        """Có ít nhất một nhóm cột."""
        return bool(self.nhan)

    def ve(self, p, r):
        """Vẽ cột đôi, thanh độ lệch chuẩn, nhãn trên cột và chú giải."""
        cot = [c for _, _, ds in self.chuoi for c in ds if c]
        cao = max(tb + dlc for tb, dlc, _ in cot)
        t = Truc(p, r.adjusted(0, co(34), 0, 0), 0, 0, 0, max(cao * 1.3, 0.5), "lệch trung bình so với mốc (%)", "",
                 self.nhan)
        k = t.khung
        rong = k.width() / len(self.nhan) * 0.7 / len(self.chuoi)
        for j, (_, ma, ds) in enumerate(self.chuoi):
            for i, c in enumerate(ds):
                if not c:
                    continue
                tb, dlc, nhan = c
                x = t.X(i) + (j - (len(self.chuoi) - 1) / 2) * rong
                hop = QRectF(x - rong * 0.42, t.Y(tb), rong * 0.84, max(t.Y(0) - t.Y(tb), 1.5))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(ma))
                p.drawRoundedRect(hop, co(3), co(3))
                p.fillRect(QRectF(hop.left(), hop.bottom() - co(3), hop.width(), co(3)) if hop.height() > co(3) else QRectF(), QColor(ma))
                if dlc:
                    p.setPen(but("#8792a6", 1.2))
                    p.drawLine(QPointF(x, t.Y(tb + dlc)), QPointF(x, t.Y(max(0, tb - dlc))))
                    p.drawLine(QPointF(x - co(4), t.Y(tb + dlc)), QPointF(x + co(4), t.Y(tb + dlc)))
                chu(p, x, t.Y(tb + dlc) - co(4), nhan, phong(8), CHU, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, 200)
        # chú giải góc trên bên trái, phía trên khung
        x = r.left() + co(8)
        for ten, ma, _ in self.chuoi:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(ma))
            p.drawRoundedRect(QRectF(x, r.top() + co(8), co(14), co(14)), co(3), co(3))
            chu(p, x + co(20), r.top() + co(15), ten, phong(9, True), CHU)
            x += co(20) + QFontMetricsF(phong(9, True)).horizontalAdvance(ten) + co(18)


# ================= bảng xếp hạng =================
class XepHang(HinhVe):
    """Mỗi dòng: số thứ tự, tên, chữ phụ, một hoặc vài thanh ngang có số, và một huy hiệu bên phải."""
    trong_chu = "Chưa có kết quả."

    def __init__(self):
        """Chưa có dòng nào."""
        super().__init__()
        self.dong, self.danh_so = [], True

    def dat(self, dong, danh_so=True):
        """dong: danh sách dict(nhan, phu, thanh: [(giá trị, màu, chữ)], huy_hieu: (chữ, màu) hoặc None, noi_bat)."""
        self.dong, self.danh_so = dong, danh_so
        self.update()

    def co_du_lieu(self):
        """Có ít nhất một dòng."""
        return bool(self.dong)

    def ve(self, p, r):
        """Vẽ từng dòng: số thứ tự, tên cắt bớt cho vừa, thanh ngang có số, huy hiệu."""
        lon = max((v for d in self.dong for v, _, _ in d["thanh"]), default=1) or 1
        cao = min(co(78), r.height() / len(self.dong))
        f_ten, f_phu, f_so = phong(10, True), phong(8.5), phong(9, True)
        for i, d in enumerate(self.dong):
            y = r.top() + i * cao
            if d.get("noi_bat"):
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(mau(MAU["MOC"], 0.08))
                p.drawRoundedRect(QRectF(r.left(), y + co(2), r.width(), cao - co(4)), co(8), co(8))
            x = r.left() + co(10)
            if self.danh_so:
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor(MAU["MOC"] if d.get("noi_bat") else "#e9edf4"))
                p.drawEllipse(QPointF(x + co(12), y + cao / 2), co(12), co(12))
                chu(p, x + co(12), y + cao / 2, str(i + 1), f_so, "white" if d.get("noi_bat") else CHU,
                    Qt.AlignmentFlag.AlignCenter, 40)
                x += co(34)
            if d.get("huy_hieu"):
                chu_hh, ma_hh = d["huy_hieu"]
                rong_hh = QFontMetricsF(phong(8.5, True)).horizontalAdvance(chu_hh) + co(18)
                hop = QRectF(r.right() - rong_hh - co(8), y + cao / 2 - co(11), rong_hh, co(22))
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(mau(ma_hh, 0.14))
                p.drawRoundedRect(hop, co(11), co(11))
                chu(p, hop.center().x(), hop.center().y(), chu_hh, phong(8.5, True), ma_hh, Qt.AlignmentFlag.AlignCenter, hop.width())
                phai = hop.left() - co(12)
            else:
                phai = r.right() - co(10)
            rong_ten = min(co(230), (phai - x) * 0.45)
            cat = lambda s, f: QFontMetricsF(f).elidedText(s, Qt.TextElideMode.ElideRight, rong_ten)
            chu(p, x, y + cao / 2 - co(9), cat(d["nhan"], f_ten), f_ten, CHU)
            chu(p, x, y + cao / 2 + co(10), cat(d.get("phu", ""), f_phu), f_phu, CHU_PHU)
            x0, so_rong = x + rong_ten + co(10), co(58)
            rong_thanh = max(co(20), phai - x0 - so_rong)
            n = len(d["thanh"])
            for j, (v, ma, chu_so) in enumerate(d["thanh"]):
                yy = y + cao / 2 + (j - (n - 1) / 2) * co(14)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(QColor("#eef1f6"))
                p.drawRoundedRect(QRectF(x0, yy - co(4), rong_thanh, co(8)), co(4), co(4))
                p.setBrush(QColor(ma))
                p.drawRoundedRect(QRectF(x0, yy - co(4), max(co(8), rong_thanh * v / lon), co(8)), co(4), co(4))
                chu(p, x0 + rong_thanh + co(8), yy, chu_so, f_so, CHU)


# ================= mạng luồng hàng =================
TEN_TANG = {"NM": "nhà máy", "K": "kho", "CH": "cửa hàng"}


class HinhMang(HinhVe):
    """Mạng 3 tầng. Tuyến có hàng: nét dày theo lượng hàng, có chấm trắng chạy dọc tuyến như hàng đang được chở.
    Tuyến không dùng: mờ. Tuyến bị cắt: đỏ đứt nét."""
    trong_chu = "Chưa có mạng."

    def __init__(self):
        """Chưa có mạng; đồng hồ 33 ms cho chấm hàng chạy dọc tuyến."""
        super().__init__()
        self.mang, self.luong, self.ma, self.cat, self.pha = None, None, NHAN, None, 0.0
        self._vt, self._ban_kinh = {}, 10
        self.dong_ho = QTimer(self, interval=33)
        self.dong_ho.timeout.connect(self._buoc)
        self.setMouseTracking(True)

    def dat(self, mang, luong=None, ma=NHAN, cat=None):
        """Đặt mạng, luồng trên từng tuyến (hoặc None), màu và tuyến bị cắt; bật chạy chấm hàng nếu có luồng."""
        self.mang, self.luong, self.ma, self.cat = mang, luong, ma, cat
        self._bat_tat()
        self.update()

    def _bat_tat(self):
        """Chỉ chạy đồng hồ khi có luồng và hình đang hiện, để không tốn máy."""
        chay = bool(self.luong) and any(self.luong) and self.isVisible()
        if chay != self.dong_ho.isActive():
            self.dong_ho.start() if chay else self.dong_ho.stop()

    def showEvent(self, e):
        """Hình hiện ra: chạy lại chấm hàng nếu cần."""
        self._bat_tat()
        super().showEvent(e)

    def hideEvent(self, e):
        """Hình bị ẩn: dừng chấm hàng."""
        self.dong_ho.stop()
        super().hideEvent(e)

    def _buoc(self):
        """Một nhịp đồng hồ: dời pha của chấm hàng rồi vẽ lại."""
        self.pha = (self.pha + 0.008) % 1.0
        self.update()

    def co_du_lieu(self):
        """Đã có mạng để vẽ."""
        return self.mang is not None

    def ve(self, p, r):
        """Vẽ ba tầng nút, tuyến không dùng, tuyến có hàng, chấm hàng, nhãn lượng hàng, tuyến bị cắt, chú giải."""
        mang, luong = self.mang, self.luong
        tang = [[n for n in mang.cung_cau if n.startswith(t) and n[len(t):].isdigit()] for t in ("NM", "K", "CH")]
        f_tang, f_nho = phong(9.5, True), phong(8)
        dau = r.top() + QFontMetricsF(f_tang).height() + co(10)
        cuoi = r.bottom() - QFontMetricsF(f_nho).height() - co(12)
        cot_x = [r.left() + r.width() * k for k in (0.15, 0.5, 0.85)]
        dong = max(len(c) for c in tang)
        rk = self._ban_kinh = max(co(7), min(co(17), 0.36 * (cuoi - dau) / dong))
        vt = self._vt = {n: QPointF(cot_x[j], dau + (i + 0.5) / len(cot) * (cuoi - dau)) for j, cot in enumerate(tang)
                         for i, n in enumerate(cot)}
        for j, ten in enumerate(("Nhà máy", "Kho", "Cửa hàng")):
            chu(p, cot_x[j], r.top() + co(2), ten, f_tang, CHU_PHU, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, 300)
        lon = max(luong) if luong and max(luong) else 1
        dung = [(i, x) for i, x in enumerate(luong or []) if x > 0]
        # tuyến không dùng ở dưới cùng
        p.setPen(but("#d6dce6", 1, 0.8 if luong else 1))
        for i, (u, v, *_) in enumerate(mang.canh):
            if not luong or not luong[i]:
                p.drawLine(vt[u], vt[v])
        ghi_so = 0 < len(dung) <= 18
        for i, x in dung:
            u, v = mang.canh[i][:2]
            p.setPen(but(self.ma, co(1.6) + co(7) * x / lon, 0.85))
            p.drawLine(vt[u], vt[v])
        # hàng chạy dọc tuyến: số chấm theo lượng hàng
        p.setPen(but(self.ma, 1))
        p.setBrush(QColor("white"))
        for i, x in dung:
            u, v = mang.canh[i][:2]
            a, b = vt[u], vt[v]
            k = 1 + round(2 * x / lon)
            for s in range(k):
                t = (self.pha + s / k + i * 0.137) % 1.0
                p.drawEllipse(a + (b - a) * t, co(2.6), co(2.6))
        if ghi_so:
            f_so = phong(7.5, True)
            fm = QFontMetricsF(f_so)
            for i, x in dung:
                u, v = mang.canh[i][:2]
                a, b = vt[u], vt[v]
                diem = a + (b - a) * (0.24 if u.startswith("NM") else 0.76)
                hop = QRectF(0, 0, fm.horizontalAdvance(str(x)) + co(8), fm.height() + co(2))
                hop.moveCenter(diem)
                p.setPen(but(self.ma, 1))
                p.setBrush(QColor("white"))
                p.drawRoundedRect(hop, co(4), co(4))
                chu(p, diem.x(), diem.y(), str(x), f_so, self.ma, Qt.AlignmentFlag.AlignCenter, hop.width())
        if self.cat:
            a, b = vt[self.cat[0]], vt[self.cat[1]]
            p.setPen(but(DO, co(2.4), 1, Qt.PenStyle.DashLine))
            p.drawLine(a, b)
            giua = (a + b) / 2
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("white"))
            p.drawEllipse(giua, co(9), co(9))
            chu(p, giua.x(), giua.y(), "✕", phong(11, True), DO, Qt.AlignmentFlag.AlignCenter, 40)
        f_nut = phong(8 if rk >= co(14) else 7, True)
        for n, d in vt.items():
            p.setPen(but(NHAN, co(1.6)))
            p.setBrush(QColor("white"))
            p.drawEllipse(d, rk, rk)
            ten = n if rk >= co(15) else n.lstrip("NMKCH")
            chu(p, d.x(), d.y(), ten, f_nut, CHU, Qt.AlignmentFlag.AlignCenter, 2 * rk + co(10))
            b = mang.cung_cau[n]
            if b:
                trai = n.startswith("NM")
                chu(p, d.x() + (-1 if trai else 1) * (rk + co(6)), d.y(), f"{'cung' if b > 0 else 'cần'} {abs(b)}", f_nho, CHU_PHU,
                    (Qt.AlignmentFlag.AlignRight if trai else Qt.AlignmentFlag.AlignLeft) | Qt.AlignmentFlag.AlignVCenter, 200)
        # chú giải dưới cùng
        muc = [("tuyến có hàng, dày = nhiều hàng", self.ma, co(5))] if luong else []
        muc += [("tuyến không mở" if luong else "tuyến", "#c9d1dd", co(1.5))]
        muc += [("tuyến bị cắt", DO, co(2))] if self.cat else []
        fm = QFontMetricsF(f_nho)
        tong = sum(fm.horizontalAdvance(m[0]) + co(34) for m in muc)
        x = r.center().x() - tong / 2
        y = r.bottom() - fm.height() / 2
        for ten, ma, day in muc:
            p.setPen(but(ma, day, 1, Qt.PenStyle.DashLine if ma == DO else Qt.PenStyle.SolidLine))
            p.drawLine(QPointF(x, y), QPointF(x + co(18), y))
            chu(p, x + co(24), y, ten, f_nho, CHU_PHU)
            x += fm.horizontalAdvance(ten) + co(34)

    def mouseMoveEvent(self, e):
        """Rê chuột lên một nút: hiện tên tầng và lượng cung hoặc cầu."""
        for n, d in self._vt.items():
            if (QPointF(e.position()) - d).manhattanLength() <= self._ban_kinh * 1.4:
                tien_to = n.rstrip("0123456789")
                b = self.mang.cung_cau[n]
                them = f" · cung cấp {b} đơn vị" if b > 0 else f" · cần {-b} đơn vị" if b < 0 else " · trung chuyển"
                QToolTip.showText(e.globalPosition().toPoint(), f"{n}: {TEN_TANG[tien_to]}{them}", self)
                return
        QToolTip.hideText()
