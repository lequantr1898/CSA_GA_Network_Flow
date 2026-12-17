"""Màu sắc, cỡ chữ, biểu tượng và kiểu dáng dùng chung: đổi giao diện chỉ cần sửa tệp này.

Mọi cỡ chữ và khoảng cách nhân với TL (tỉ lệ), tính theo chiều cao màn hình đang hiện cửa sổ: màn hình lớn thì chữ to
hơn, không còn cảnh chữ nhỏ xíu giữa một vùng trống mênh mông.
"""
from pathlib import Path

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

# ---- bảng màu ----
# GA xanh dương, CSA cam: tương phản rõ, người mù màu đỏ-lục vẫn phân biệt được. Mốc (tốt nhất đã biết) xanh lá.
MAU = {"GA": "#3d6fe0", "CSA": "#e07a1f", "MOC": "#12965f"}
NEN_TT = {"GA": "#eaf0fd", "CSA": "#fdf0e3"}         # nền thẻ điểm của từng thuật toán
CHU_TT = {"GA": "#1f3f91", "CSA": "#84420c"}         # chữ đậm trên nền đó
TEN_DAY_DU = {"GA": "Thuật toán di truyền", "CSA": "Bầy quạ (Crow Search)"}
NEN, THE, VIEN, CHU, CHU_PHU, CHU_MO = "#f2f4f8", "#ffffff", "#e2e7ef", "#172033", "#56607a", "#8a93a6"
NAVY, NAVY_2, NAVY_3 = "#111c33", "#1d2b4a", "#2d3f68"   # thanh trên cùng
NHAN = "#1f2d52"                                     # nút chính
VIEN_CHON = "#5b7cfa"                                # ô đang được chọn
DO = "#d0413e"                                       # dừng, tuyến bị cắt
NEN_THANG, CHU_THANG = "#e6f5ee", "#0c6b43"          # dải kết luận khi chạy xong

_THU_MUC = Path(__file__).parent.as_posix()          # ảnh mũi tên của ô chọn và ô số nằm cạnh tệp này
TL = 1.0                                             # tỉ lệ chữ và khoảng cách, đặt bởi dat_ti_le()


def dat_ti_le(chieu_cao):
    """Chiều cao vùng làm việc của màn hình (điểm logic) -> tỉ lệ. Laptop khoảng 1, màn 27 inch 1440p khoảng 1,3."""
    global TL
    TL = max(1.0, min(1.35, chieu_cao / 1020))
    return TL


def co(n):
    """Kích thước điểm ảnh đã nhân tỉ lệ."""
    return round(n * TL)


def phong(pt, dam=False):
    """Phông Segoe UI cỡ pt (đã nhân tỉ lệ), đậm hoặc thường."""
    f = QFont("Segoe UI")
    f.setPointSizeF(pt * TL)
    f.setWeight(QFont.Weight.DemiBold if dam else QFont.Weight.Normal)
    return f


def mau(ma, mo=1.0):
    """QColor từ mã màu, kèm độ mờ."""
    c = QColor(ma)
    c.setAlphaF(mo)
    return c


# ---- biểu tượng: nét vẽ 24×24, cùng độ dày, cùng kiểu đầu nét ----
_HINH = {
    "mang": '<circle cx="5" cy="6" r="2"/><circle cx="5" cy="18" r="2"/><circle cx="19" cy="12" r="2"/><path d="m7 7 10 4M7 17l10-4"/>',
    "chay": '<path d="M7 4.5v15l12-7.5z"/>',
    "dung": '<rect x="6" y="6" width="12" height="12" rx="2"/>',
    "chay_lai": '<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>',
    "luu": '<path d="M12 4v11"/><path d="m7 10 5 5 5-5"/><path d="M5 20h14"/>',
    "trai": '<path d="m15 6-6 6 6 6"/>',
    "phai": '<path d="m9 6 6 6-6 6"/>',
    "ds": '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
    "bang": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M3 15h18M10 4v16"/>',
    "ma": '<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
    "tham_so": '<path d="M20 7h-9M14 17H4"/><circle cx="17" cy="17" r="3"/><circle cx="7" cy="7" r="3"/>',
    "phong_to": '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    "cup": '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 6h3v2a3 3 0 0 1-3 3M7 6H4v2a3 3 0 0 0 3 3"/>',
    "dong_ho": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
}


def _ve(ten, ma, kich):
    """Vẽ một biểu tượng SVG ra ảnh độ phân giải gấp đôi."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{ma}" stroke-width="2" '
           f'stroke-linecap="round" stroke-linejoin="round">{_HINH[ten]}</svg>')
    anh = QPixmap(kich * 2, kich * 2)                 # vẽ gấp đôi rồi khai báo tỉ lệ 2 để nét sắc trên màn hình độ phân giải cao
    anh.fill(Qt.GlobalColor.transparent)
    p = QPainter(anh)
    QSvgRenderer(QByteArray(svg.encode())).render(p)
    p.end()
    anh.setDevicePixelRatio(2)
    return anh


def bieu_tuong(ten, ma, ma_khi_bat=None, kich=18):
    """QIcon từ một hình trong _HINH. ma_khi_bat: màu khi nút ở trạng thái được chọn (nút có thể bật/tắt)."""
    icon = QIcon()
    icon.addPixmap(_ve(ten, ma, kich), QIcon.Mode.Normal, QIcon.State.Off)
    icon.addPixmap(_ve(ten, ma_khi_bat or ma, kich), QIcon.Mode.Normal, QIcon.State.On)
    icon.addPixmap(_ve(ten, "#b9c1cf", kich), QIcon.Mode.Disabled, QIcon.State.Off)
    return icon


def qss():
    """Bảng kiểu Qt, tính lại mỗi khi đổi tỉ lệ."""
    pt = lambda x: f"{x * TL:.1f}pt"
    px = lambda x: f"{co(x)}px"
    return f"""
* {{ font-family: "Segoe UI"; font-size: {pt(10)}; color: {CHU}; }}
#nen {{ background: {NEN}; }}
QScrollArea, QWidget#qt_scrollarea_viewport, #trong_suot {{ background: transparent; border: none; }}

/* ---- thanh trên cùng ---- */
#thanh_tren {{ background: {NAVY}; }}
#thanh_tren QLabel {{ color: #aab6cc; background: transparent; }}
#thanh_tren QLabel#ten_app {{ color: white; font-size: {pt(12.5)}; font-weight: 700; }}
#che_do {{ background: #0a1325; border-radius: {px(9)}; }}
QPushButton#muc_che_do {{ background: transparent; border: none; border-radius: {px(7)}; padding: {px(7)} {px(18)};
                         color: #aab6cc; font-weight: 600; }}
QPushButton#muc_che_do:hover {{ color: white; }}
QPushButton#muc_che_do:checked {{ background: white; color: {NAVY}; }}
QPushButton#nut_toi {{ background: transparent; border: 1px solid {NAVY_3}; color: #c9d2e3; border-radius: {px(7)};
                      padding: {px(6)} {px(12)}; }}
QPushButton#nut_toi:hover {{ background: {NAVY_2}; color: white; }}

/* ---- chữ ---- */
#ghi_chu {{ color: {CHU_PHU}; font-size: {pt(9)}; }}
#nhan_truong {{ color: {CHU_PHU}; font-size: {pt(8.5)}; font-weight: 600; }}
#tieu_de_khoi {{ font-size: {pt(11)}; font-weight: 700; }}
#so_thu_tu {{ color: {CHU_PHU}; font-size: {pt(9)}; font-weight: 600; }}
#ten_kich_ban {{ font-size: {pt(17)}; font-weight: 700; }}
#quan_sat {{ color: #34405c; font-size: {pt(10)}; }}
#tom_tat {{ color: {CHU_PHU}; font-size: {pt(9.5)}; }}
#tieu_de_mang {{ font-size: {pt(9.5)}; font-weight: 600; color: {CHU}; }}

/* ---- khối ---- */
#the {{ background: {THE}; border: 1px solid {VIEN}; border-radius: {px(12)}; }}
#the QLabel, #the_diem QLabel, #ket_luan QLabel {{ background: transparent; }}
#vach {{ background: {VIEN}; }}
#ket_luan {{ background: white; border: 1px solid {VIEN}; border-radius: {px(12)}; }}
#ket_luan[xong="true"] {{ background: {NEN_THANG}; border-color: #bfe5d1; }}
#ket_luan QLabel#chu_ket_luan {{ font-size: {pt(11)}; }}
#ket_luan[xong="true"] QLabel#chu_ket_luan {{ color: {CHU_THANG}; }}
#the_diem {{ border-radius: {px(12)}; }}
#the_diem QLabel#so_diem {{ font-size: {pt(26)}; font-weight: 700; }}
#the_diem QLabel#ten_tt {{ font-size: {pt(10.5)}; font-weight: 700; }}
#the_diem QLabel#huy_hieu {{ background: white; border-radius: {px(9)}; padding: {px(2)} {px(9)}; font-size: {pt(8.5)};
                             font-weight: 700; }}

/* ---- ô nhập ---- */
QComboBox, QSpinBox, QDoubleSpinBox {{ background: white; border: 1px solid #d4dae4; border-radius: {px(7)};
    padding: {px(4)} {px(10)}; min-height: {px(26)}; }}
QComboBox:hover, QSpinBox:hover, QDoubleSpinBox:hover {{ border-color: #b8c2d3; }}
QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {{ border-color: {VIEN_CHON}; }}
QComboBox:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled {{ color: #a3adbd; background: #f6f8fb; }}
QSpinBox, QDoubleSpinBox {{ padding: 0 0 0 {px(8)}; min-height: {px(32)}; }}
QAbstractSpinBox QLineEdit {{ border: none; padding: 0; background: transparent; }}
QComboBox::drop-down {{ border: none; width: {px(26)}; }}
QComboBox::down-arrow, QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{
    image: url({_THU_MUC}/mui_xuong.svg); width: {px(10)}; height: {px(6)}; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url({_THU_MUC}/mui_len.svg); width: {px(10)}; height: {px(6)}; }}
QSpinBox::up-button, QDoubleSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::down-button {{
    subcontrol-origin: padding; width: {px(24)}; border: none; border-left: 1px solid {VIEN}; background: #f6f8fb; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-position: top right; border-top-right-radius: {px(6)}; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-position: bottom right; border-bottom-right-radius: {px(6)}; }}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover, QSpinBox::down-button:hover,
QDoubleSpinBox::down-button:hover {{ background: #eaf0fe; }}
QComboBox QAbstractItemView {{ border: 1px solid {VIEN}; background: white; padding: {px(4)}; outline: none;
                              selection-background-color: #eaf0fe; selection-color: {CHU}; }}

/* ---- nút ---- */
QPushButton {{ background: white; border: 1px solid #d4dae4; border-radius: {px(8)}; padding: {px(7)} {px(14)}; font-weight: 600; }}
QPushButton:hover {{ background: #f3f6fc; border-color: #b8c2d3; }}
QPushButton:pressed {{ background: #e8edf7; }}
QPushButton:disabled {{ color: #a3adbd; background: #f6f8fb; border-color: {VIEN}; }}
QPushButton#chinh {{ background: {NHAN}; color: white; border: none; padding: {px(10)} {px(22)}; font-size: {pt(10.5)}; }}
QPushButton#chinh:hover {{ background: #2c3e6e; }}
QPushButton#chinh:pressed {{ background: #172241; }}
QPushButton#chinh:disabled {{ background: #c3cad7; }}
QPushButton#nut_dung {{ color: {DO}; border-color: #efc6c5; padding: {px(10)} {px(22)}; font-size: {pt(10.5)}; }}
QPushButton#nut_dung:hover {{ background: #fdf1f1; }}
QPushButton#nut_tron {{ border-radius: {px(20)}; padding: 0; min-width: {px(40)}; min-height: {px(40)};
                       max-width: {px(40)}; max-height: {px(40)}; }}
QPushButton#muc_gt {{ text-align: left; border: none; background: transparent; padding: {px(7)} {px(12)}; color: {CHU_PHU};
                     font-weight: 600; border-radius: {px(7)}; }}
QPushButton#muc_gt:hover {{ background: #eef2f8; color: {CHU}; }}
QPushButton#muc_gt:checked {{ background: #eaf0fe; color: {NHAN}; }}
QPushButton#nut_mo {{ border: none; background: transparent; color: {CHU_PHU}; padding: {px(6)} {px(10)}; }}
QPushButton#nut_mo:hover {{ background: #eef2f8; color: {CHU}; }}
QPushButton#cham {{ border: none; border-radius: {px(5)}; padding: 0; background: #d3d9e4; min-height: {px(10)};
                   max-height: {px(10)}; }}
QPushButton#cham:hover {{ background: #9fb1d9; }}
QPushButton#cham:checked {{ background: {NHAN}; }}
/* nút chọn dạng đoạn (GA | CSA | Cả hai) */
#nhom_doan {{ background: #e9edf4; border-radius: {px(9)}; }}
QPushButton#doan {{ background: transparent; border: none; border-radius: {px(7)}; padding: {px(6)} {px(14)}; color: {CHU_PHU}; }}
QPushButton#doan:hover {{ color: {CHU}; }}
QPushButton#doan:checked {{ background: white; color: {CHU}; border: 1px solid #d4dae4; }}
QPushButton#chip {{ padding: {px(6)} {px(10)}; border-radius: {px(7)}; color: {CHU_PHU}; }}
QPushButton#chip:checked {{ background: #eaf0fe; border: 1px solid {VIEN_CHON}; color: {NHAN}; }}

/* ---- khác ---- */
QProgressBar {{ border: none; background: #e3e8f0; border-radius: {px(3)}; max-height: {px(6)}; min-height: {px(6)}; }}
QProgressBar::chunk {{ background: {VIEN_CHON}; border-radius: {px(3)}; }}
QProgressBar#tien_do_GA::chunk {{ background: {MAU["GA"]}; }}
QProgressBar#tien_do_CSA::chunk {{ background: {MAU["CSA"]}; }}
QProgressBar#tien_do_GA, QProgressBar#tien_do_CSA {{ background: rgba(255, 255, 255, 0.75); }}
QSlider::groove:horizontal {{ height: 4px; background: #e2e7ef; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {NHAN}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: white; border: 2px solid {NHAN}; width: 12px; margin: -6px 0; border-radius: 8px; }}
QSlider::handle:horizontal:disabled {{ border-color: #c3cad7; }}
QTableWidget {{ background: white; border: none; gridline-color: transparent; alternate-background-color: #f8f9fc;
               selection-background-color: #eaf0fe; selection-color: {CHU}; }}
QTableWidget::item {{ padding: {px(4)} {px(8)}; border-bottom: 1px solid #eef1f6; }}
QHeaderView::section {{ background: white; border: none; border-bottom: 1px solid {VIEN}; padding: {px(8)};
                        font-weight: 600; color: {CHU_PHU}; font-size: {pt(9)}; }}
QTextBrowser {{ border: none; background: white; }}
QScrollBar:vertical {{ background: transparent; width: {px(10)}; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #cdd4df; border-radius: 3px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
QToolTip {{ background: {NAVY}; color: white; border: none; padding: {px(6)} {px(8)}; }}
QMenu {{ background: white; border: 1px solid {VIEN}; padding: {px(6)}; }}
QMenu::item {{ padding: {px(7)} {px(18)}; border-radius: {px(6)}; }}
QMenu::item:selected {{ background: #eaf0fe; }}
QMenu::section {{ color: {CHU_PHU}; font-weight: 700; padding: {px(8)} {px(12)} {px(4)}; font-size: {pt(8.5)}; }}
QMenu::separator {{ height: 1px; background: {VIEN}; margin: {px(4)} {px(8)}; }}
QDialog {{ background: {NEN}; }}
QMessageBox QLabel {{ color: {CHU}; }}
"""
