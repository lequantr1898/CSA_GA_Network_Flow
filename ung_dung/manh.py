"""Các mảnh giao diện nhỏ dùng lại nhiều nơi: khối nền trắng, nút, nhóm nút chọn, ô có nhãn, thẻ điểm."""
from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout,
                               QWidget)

from .hinh_ve import so_vn
from .kieu import CHU_PHU, CHU_TT, NEN_TT, TEN_DAY_DU, bieu_tuong, co


def khoi(tieu_de=None):
    """Khối nền trắng bo góc. Trả về (khung, layout bên trong, hàng tiêu đề)."""
    khung = QFrame(objectName="the")
    lop = QVBoxLayout(khung)
    lop.setContentsMargins(co(18), co(14), co(18), co(14))
    lop.setSpacing(co(10))
    hang = QHBoxLayout()
    if tieu_de:
        hang.addWidget(QLabel(tieu_de, objectName="tieu_de_khoi"))
        hang.addStretch()
        lop.addLayout(hang)
    return khung, lop, hang


def nut(chu, ten="", bam=None, icon=None, mau_icon=CHU_PHU):
    """Nút bấm có con trỏ bàn tay, không nhận phím Space, có thể kèm biểu tượng và hàm khi bấm."""
    b = QPushButton(chu, objectName=ten)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setFocusPolicy(Qt.FocusPolicy.NoFocus)                # phím Space dành cho Chạy / Dừng, không bấm nhầm nút
    if icon:
        b.setIcon(bieu_tuong(icon, "white" if ten == "chinh" else mau_icon))
        b.setIconSize(QSize(co(16), co(16)))
    if bam:
        b.clicked.connect(bam)
    return b


def nhom_nut(cac_chu, chip=False, nhieu=False):
    """Hàng nút bấm để chọn: dạng đoạn hoặc dạng chip; nhieu=True cho chọn nhiều. Trả về (khung, QButtonGroup), id = vị trí."""
    khung = QFrame(objectName="" if chip else "nhom_doan")
    lop = QHBoxLayout(khung)
    lop.setContentsMargins(*((0, 0, 0, 0) if chip else (co(3),) * 4))
    lop.setSpacing(co(6) if chip else co(2))
    nhom = QButtonGroup(khung, exclusive=not nhieu)
    for i, chu in enumerate(cac_chu):
        b = nut(chu, "chip" if chip else "doan")
        b.setCheckable(True)
        nhom.addButton(b, i)
        lop.addWidget(b)
    return khung, nhom


def truong(nhan, o):
    """Nhãn nhỏ đặt trên ô nhập."""
    bao = QWidget()
    lop = QVBoxLayout(bao)
    lop.setContentsMargins(0, 0, 0, 0)
    lop.setSpacing(co(5))
    lop.addWidget(QLabel(nhan, objectName="nhan_truong"))
    lop.addWidget(o)
    return bao


def vach():
    """Vạch kẻ đứng mảnh ngăn hai cụm."""
    v = QFrame(objectName="vach")
    v.setFixedWidth(1)
    return v


def gia_tri_vn(g):
    """Viết số kiểu Việt Nam, dấu phẩy thập phân, bỏ số 0 thừa."""
    return f"{g:g}".replace(".", ",")


def thoi_gian(giay):
    """Thời gian chạy ước lượng dạng chữ: khoảng N giây hoặc khoảng N phút."""
    return f"khoảng {giay} giây" if giay < 60 else f"khoảng {so_vn(round(giay / 30) / 2, 1).rstrip('0').rstrip(',')} phút"


class TheDiem(QFrame):
    """Thẻ điểm của một thuật toán: độ lệch lớn, số lần trúng mốc, thanh tiến độ."""

    def __init__(self, tt):
        """Dựng thẻ với nền và màu chữ riêng của thuật toán tt."""
        super().__init__(objectName="the_diem")
        self.setStyleSheet(f"QFrame#the_diem {{ background: {NEN_TT[tt]}; }} QLabel {{ color: {CHU_TT[tt]}; }}")
        lop = QVBoxLayout(self)
        lop.setContentsMargins(co(18), co(14), co(18), co(14))
        lop.setSpacing(co(4))
        dau = QHBoxLayout()
        dau.addWidget(QLabel(f"{tt} · {TEN_DAY_DU[tt]}", objectName="ten_tt"), 1)
        self.huy_hieu = QLabel(objectName="huy_hieu")
        dau.addWidget(self.huy_hieu)
        lop.addLayout(dau)
        self.so = QLabel("—", objectName="so_diem")
        self.phu = QLabel(objectName="ghi_chu")
        self.thanh = QProgressBar(maximum=1000, textVisible=False, objectName=f"tien_do_{tt}")
        self.tien_do = QLabel(objectName="ghi_chu")
        for w in (self.so, self.phu, self.thanh, self.tien_do):
            lop.addWidget(w)

    def dat(self, so, phu, tien_do, chu_tien_do, huy_hieu=""):
        """Cập nhật số lớn, dòng phụ, thanh tiến độ, dòng tiến độ và huy hiệu."""
        self.so.setText(so)
        self.phu.setText(phu)
        self.thanh.setValue(int(1000 * tien_do))
        self.tien_do.setText(chu_tien_do)
        self.huy_hieu.setText(huy_hieu)
        self.huy_hieu.setVisible(bool(huy_hieu))
