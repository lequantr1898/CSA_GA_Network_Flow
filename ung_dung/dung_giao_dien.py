"""Dựng các phần của cửa sổ: thanh trên cùng, dải Trình diễn, dải Tự thử, hộp tham số, sân khấu kết quả, trang Giới thiệu. Chỉ tạo widget và nối nút; việc xử lý nằm ở cua_so.py.

Lớp trộn (mixin) của CuaSo: dùng các thuộc tính và phương thức của cửa sổ qua self."""
from pathlib import Path
import re

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QImage, QTextDocument
from PySide6.QtWidgets import (QApplication, QButtonGroup, QComboBox, QDialog, QDoubleSpinBox, QFrame, QHBoxLayout,
                               QLabel, QMenu, QProgressBar, QSlider, QSpinBox, QStackedWidget, QTextBrowser,
                               QVBoxLayout, QWidget)
from luongmang import CO_MANG, TINH_HUONG

from . import hinh_ve, ma_nguon
from .hang_so import NGAN_SACH, SO_LAN, TEN_CO, TEN_LOAI, TEN_TINH_HUONG, THAM_SO
from .hinh_ve import so_vn
from .kich_ban import KICH_BAN
from .kieu import DO, MAU, NHAN, bieu_tuong, co
from .manh import TheDiem, khoi, nhom_nut, nut, thoi_gian, truong, vach


class DungGiaoDien:
    """Phần dựng widget của cửa sổ chính."""
    def _thanh_tren(self):
        """Thanh navy trên cùng: logo, ba chế độ, nhắc phím tắt, nút toàn màn hình."""
        khung = QFrame(objectName="thanh_tren")
        hang = QHBoxLayout(khung)
        hang.setContentsMargins(co(22), co(10), co(18), co(10))
        hang.setSpacing(co(12))
        logo = QLabel()
        logo.setPixmap(bieu_tuong("mang", "#8fb0ff", kich=co(24)).pixmap(co(24), co(24)))
        hang.addWidget(logo)
        hang.addWidget(QLabel("Network Flow", objectName="ten_app"))
        hang.addWidget(QLabel("GA và Crow Search Algorithm"))
        hang.addSpacing(co(20))
        doan = QFrame(objectName="che_do")
        ld = QHBoxLayout(doan)
        ld.setContentsMargins(co(3), co(3), co(3), co(3))
        ld.setSpacing(co(2))
        self.nhom_che_do = QButtonGroup(self)
        for i, ten in enumerate(("Trình diễn", "Tự thử", "Giới thiệu")):
            b = nut(ten, "muc_che_do")
            b.setCheckable(True)
            self.nhom_che_do.addButton(b, i)
            ld.addWidget(b)
        self.nhom_che_do.idClicked.connect(self.doi_che_do)
        hang.addWidget(doan)
        hang.addStretch()
        hang.addWidget(QLabel("← → đổi kịch bản   ·   Space chạy / dừng   ·   F11 toàn màn hình"))
        hang.addWidget(nut("Toàn màn hình", "nut_toi", self.toan_man_hinh, "phong_to", "#c9d2e3"))
        return khung

    def _dai_trinh_dien(self):
        """Dải Trình diễn: nút trước / sau, tên kịch bản, chấm vị trí, danh sách kịch bản, Chạy lại / Dừng."""
        khung, lop, _ = khoi()
        hang = QHBoxLayout()
        hang.setSpacing(co(14))
        self.nut_truoc = nut("", "nut_tron", lambda: self.buoc_kich_ban(-1), "trai", NHAN)
        self.nut_sau = nut("", "nut_tron", lambda: self.buoc_kich_ban(1), "phai", NHAN)
        self.nut_truoc.setToolTip("Kịch bản trước (phím ←)")
        self.nut_sau.setToolTip("Kịch bản sau (phím →)")
        hang.addWidget(self.nut_truoc)
        chu = QVBoxLayout()
        chu.setSpacing(co(2))
        self.nhan_so_kb = QLabel(objectName="so_thu_tu")
        self.nhan_ten_kb = QLabel(objectName="ten_kich_ban")
        chu.addWidget(self.nhan_so_kb)
        chu.addWidget(self.nhan_ten_kb)
        hang.addLayout(chu)
        hang.addWidget(self.nut_sau)
        hang.addSpacing(co(10))
        # chấm chỉ vị trí, chia ba cụm theo loại kịch bản
        cham = QHBoxLayout()
        cham.setSpacing(co(5))
        self.nhom_cham = QButtonGroup(self)
        truoc = None
        for i, kb in enumerate(KICH_BAN):
            if truoc and kb["che_do"] != truoc:
                cham.addSpacing(co(12))
            truoc = kb["che_do"]
            b = nut("", "cham")
            b.setCheckable(True)
            b.setFixedWidth(co(10))
            b.setToolTip(kb["ten"])
            self.nhom_cham.addButton(b, i)
            cham.addWidget(b, 0, Qt.AlignmentFlag.AlignVCenter)
        self.nhom_cham.idClicked.connect(self.nap_kich_ban)
        hang.addLayout(cham)
        hang.addStretch()
        ds = nut("Tất cả kịch bản", "nut_mo", icon="ds")
        menu = QMenu(ds)
        truoc = None
        for i, kb in enumerate(KICH_BAN):
            if kb["che_do"] != truoc:
                menu.addSection(TEN_LOAI[kb["che_do"]])
                truoc = kb["che_do"]
            menu.addAction(f"{kb['ten']}   ·   {thoi_gian(kb['giay'])}", lambda i=i: self.nap_kich_ban(i))
        ds.setMenu(menu)
        hang.addWidget(ds)
        self.nut_chay_lai = nut("Chạy lại", "chinh", self.bat_dau, "chay_lai")
        self.nut_dung_1 = nut("Dừng", "nut_dung", self.dung, "dung", DO)
        hang.addWidget(self.nut_chay_lai)
        hang.addWidget(self.nut_dung_1)
        lop.addLayout(hang)
        self.nhan_quan_sat = QLabel(objectName="quan_sat", wordWrap=True, textFormat=Qt.TextFormat.RichText)
        lop.addWidget(self.nhan_quan_sat)
        return khung

    def _dai_tu_thu(self):
        """Dải Tự thử: hàng thiết lập chung và hàng thay đổi theo loại thí nghiệm."""
        khung, lop, _ = khoi()
        lop.setSpacing(co(12))
        hang = QHBoxLayout()
        hang.setSpacing(co(16))
        k, self.nhom_loai = nhom_nut(list(TEN_LOAI.values()))
        self.nhom_loai.button(0).setChecked(True)
        hang.addWidget(truong("Thí nghiệm", k))
        hang.addWidget(vach())
        k, self.nhom_co = nhom_nut([TEN_CO[c] for c in CO_MANG])
        for i, (a, b, c) in enumerate(CO_MANG.values()):
            self.nhom_co.button(i).setToolTip(f"{a} nhà máy, {b} kho, {c} cửa hàng")
        self.nhom_co.button(0).setChecked(True)
        hang.addWidget(truong("Mạng", k))
        self.o_tinh_huong = QComboBox()
        for k_th, mo_ta in TINH_HUONG.items():
            self.o_tinh_huong.addItem(TEN_TINH_HUONG[k_th], k_th)
            self.o_tinh_huong.setItemData(self.o_tinh_huong.count() - 1, mo_ta, Qt.ItemDataRole.ToolTipRole)
        self.bao_tinh_huong = truong("Tình huống", self.o_tinh_huong)
        hang.addWidget(self.bao_tinh_huong)
        self.o_ngan_sach = QComboBox()
        for n in NGAN_SACH:
            self.o_ngan_sach.addItem(f"{so_vn(n)} lần", n)
        self.o_ngan_sach.setCurrentIndex(1)
        self.o_ngan_sach.setToolTip("Chấm điểm là giải mã một lời giải và tính chi phí. GA và CSA dùng cùng ngân sách nên so được "
                                    "công bằng.")
        hang.addWidget(truong("Ngân sách chấm điểm", self.o_ngan_sach))
        k, self.nhom_so_lan = nhom_nut([str(n) for n in SO_LAN])
        self.nhom_so_lan.button(0).setChecked(True)
        k.setToolTip("Mỗi thuật toán (hoặc mỗi giá trị tham số) chạy bấy nhiêu lần, mỗi lần một hạt giống ngẫu nhiên khác.")
        hang.addWidget(truong("Số lần chạy", k))
        hang.addStretch()
        self.nut_tham_so = nut("Tham số", bam=lambda: self.hop_tham_so.exec(), icon="tham_so")
        hang.addWidget(self.nut_tham_so, 0, Qt.AlignmentFlag.AlignBottom)
        self.nut_chay = nut("Chạy", "chinh", self.bat_dau, "chay")
        self.nut_dung_2 = nut("Dừng", "nut_dung", self.dung, "dung", DO)
        hang.addWidget(self.nut_chay, 0, Qt.AlignmentFlag.AlignBottom)
        hang.addWidget(self.nut_dung_2, 0, Qt.AlignmentFlag.AlignBottom)
        lop.addLayout(hang)

        # hàng hai: thay đổi theo loại thí nghiệm
        hai = QHBoxLayout()
        hai.setSpacing(co(16))
        k, self.nhom_tt = nhom_nut(["GA", "CSA", "Cả hai"])
        self.nhom_tt.button(2).setChecked(True)
        self.bao_tt = truong("Thuật toán", k)
        k, self.nhom_ks_tt = nhom_nut(["GA", "CSA"])
        self.nhom_ks_tt.button(1).setChecked(True)
        self.bao_ks_tt = truong("Thuật toán", k)
        self.o_ks_ts = QComboBox()
        self.bao_ks_ts = truong("Tham số muốn khảo sát", self.o_ks_ts)
        self.bao_chip = QWidget()
        self.lop_chip = QHBoxLayout(self.bao_chip)
        self.lop_chip.setContentsMargins(0, 0, 0, 0)
        self.bao_gia_tri = truong("Các giá trị muốn thử (bấm để chọn hoặc bỏ)", self.bao_chip)
        self.o_tuyen_cat = QComboBox(minimumContentsLength=24)
        self.o_tuyen_cat.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.bao_tuyen_cat = truong("Tuyến bị cắt", self.o_tuyen_cat)
        self.giai_thich = QLabel(objectName="ghi_chu", wordWrap=True)
        for w in (self.bao_tt, self.bao_ks_tt, self.bao_ks_ts, self.bao_gia_tri, self.bao_tuyen_cat):
            hai.addWidget(w)
        hai.addWidget(self.giai_thich, 1, Qt.AlignmentFlag.AlignBottom)
        lop.addLayout(hai)
        return khung

    def _hop_tham_so(self):
        """Hộp thoại tham số GA, CSA và hạt giống. Mở từ nút Tham số."""
        hop = QDialog(self)
        hop.setWindowTitle("Tham số thuật toán")
        hang = QHBoxLayout(hop)
        hang.setContentsMargins(co(18), co(18), co(18), co(18))
        hang.setSpacing(co(14))
        self.o_tham_so = {}

        def dong(l, nhan, giai_thich, o):
            """Một dòng trong hộp tham số: tên và giải thích bên trái, ô số bên phải."""
            d = QHBoxLayout()
            chu = QVBoxLayout()
            chu.setSpacing(1)
            chu.addWidget(QLabel(f"<b>{nhan}</b>"))
            chu.addWidget(QLabel(giai_thich, objectName="ghi_chu", wordWrap=True))
            d.addLayout(chu, 1)
            d.addWidget(o, 0, Qt.AlignmentFlag.AlignTop)
            l.addLayout(d)

        for tt in THAM_SO:
            khung, l, dau = khoi(f"Tham số {tt}")
            dau.itemAt(0).widget().setStyleSheet(f"color: {MAU[tt]};")
            dau.addWidget(nut("Khôi phục mặc định", bam=lambda _=False, t=tt: self.mac_dinh(t)))
            for ten, nhan, nho, lon, buoc, so_le, _, giai_thich in THAM_SO[tt]:
                o = QSpinBox() if so_le == 0 else QDoubleSpinBox(decimals=so_le)
                o.setRange(nho, lon)
                o.setSingleStep(buoc)
                o.setFixedWidth(co(110))
                self.o_tham_so[(tt, ten)] = o
                dong(l, nhan, giai_thich, o)
            l.addStretch()
            khung.setMinimumWidth(co(380))
            hang.addWidget(khung)
            self.mac_dinh(tt)
        khung, l, _ = khoi("Hạt giống ngẫu nhiên")
        self.o_hat_mang = QSpinBox(minimum=1, maximum=999, value=1)
        self.o_hat = QSpinBox(minimum=0, maximum=9999)
        for o in (self.o_hat_mang, self.o_hat):
            o.setFixedWidth(co(110))
        dong(l, "Hạt giống sinh mạng", "Cùng hạt giống thì sinh ra đúng cùng một mạng.", self.o_hat_mang)
        dong(l, "Hạt giống ngẫu nhiên", "Cùng hạt giống thì GA và CSA chạy lại ra đúng kết quả cũ.", self.o_hat)
        l.addStretch()
        l.addWidget(nut("Xong", "chinh", hop.accept), 0, Qt.AlignmentFlag.AlignRight)
        khung.setMinimumWidth(co(320))
        hang.addWidget(khung)
        return hop

    def _san_khau(self):
        """Sân khấu kết quả: dòng tóm tắt, thanh tiến độ, ba trang kết quả, dải kết luận."""
        san = QWidget()
        lop = QVBoxLayout(san)
        lop.setContentsMargins(0, 0, 0, 0)
        lop.setSpacing(co(10))
        dau = QHBoxLayout()
        self.nhan_tom_tat = QLabel(objectName="tom_tat")
        dau.addWidget(self.nhan_tom_tat, 1)
        dau.addWidget(nut("Mã nguồn", "nut_mo", lambda: ma_nguon.hop(self).exec(), "ma"))
        dau.addWidget(nut("Bảng số", "nut_mo", self.mo_bang_so, "bang"))
        self.nut_luu = nut("Lưu hình", "nut_mo", self.menu_luu, "luu")
        dau.addWidget(self.nut_luu)
        lop.addLayout(dau)
        self.thanh = QProgressBar(maximum=1000, textVisible=False)
        lop.addWidget(self.thanh)
        self.cac_san = QStackedWidget()
        self.cac_san.addWidget(self._san_dua())
        self.hinh_ks, self.xep_ks = hinh_ve.DoThiDiem(), hinh_ve.XepHang()
        self.cac_san.addWidget(self._san_hai("Ảnh hưởng của tham số", self.hinh_ks, "Xếp hạng các giá trị", self.xep_ks))
        self.hinh_th, self.xep_th = hinh_ve.DoThiCot(), hinh_ve.XepHang()
        self.cac_san.addWidget(self._san_hai("GA và CSA trên từng tình huống", self.hinh_th, "Ai tốt hơn ở từng tình huống",
                                             self.xep_th))
        lop.addWidget(self.cac_san, 1)
        self.dai_ket_luan = QFrame(objectName="ket_luan")
        hang = QHBoxLayout(self.dai_ket_luan)
        hang.setContentsMargins(co(18), co(12), co(18), co(12))
        hang.setSpacing(co(12))
        self.icon_ket_luan = QLabel()
        hang.addWidget(self.icon_ket_luan, 0, Qt.AlignmentFlag.AlignTop)
        self.chu_ket_luan = QLabel(objectName="chu_ket_luan", wordWrap=True, textFormat=Qt.TextFormat.RichText)
        hang.addWidget(self.chu_ket_luan, 1)
        lop.addWidget(self.dai_ket_luan)
        return san

    def _san_dua(self):
        """Trang Đua GA và CSA: mạng luồng hàng có phát lại, hai thẻ điểm, đường hội tụ."""
        san = QWidget()
        hang = QHBoxLayout(san)
        hang.setContentsMargins(0, 0, 0, 0)
        hang.setSpacing(co(14))
        khung, l, dau = khoi("Luồng hàng trên mạng")
        k, self.nhom_xem = nhom_nut(["GA", "CSA", "Mốc"])
        self.nhom_xem.button(0).setChecked(True)
        self.nhom_xem.idClicked.connect(self.chon_xem)
        dau.addWidget(k)
        self.nhan_mang_tt = QLabel(objectName="tieu_de_mang")
        l.addWidget(self.nhan_mang_tt)
        self.hinh_mang = hinh_ve.HinhMang()
        l.addWidget(self.hinh_mang, 1)
        duoi = QHBoxLayout()
        self.nut_phat = nut("Phát lại", bam=self.phat_lai, icon="chay_lai")
        self.nut_phat.setToolTip("Xem lại luồng hàng qua từng lần thuật toán tìm được lời giải tốt hơn")
        self.thanh_truot = QSlider(Qt.Orientation.Horizontal)
        self.thanh_truot.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.thanh_truot.valueChanged.connect(self.ve_luong)
        self.nhan_buoc = QLabel(objectName="ghi_chu", minimumWidth=co(120))
        duoi.addWidget(self.nut_phat)
        duoi.addWidget(self.thanh_truot, 1)
        duoi.addWidget(self.nhan_buoc)
        l.addLayout(duoi)
        hang.addWidget(khung, 11)

        phai = QVBoxLayout()
        phai.setSpacing(co(12))
        self.nhan_moc = QLabel(objectName="tom_tat", textFormat=Qt.TextFormat.RichText, wordWrap=True)
        phai.addWidget(self.nhan_moc)
        diem = QHBoxLayout()
        diem.setSpacing(co(12))
        self.the_diem = {tt: TheDiem(tt) for tt in THAM_SO}
        for w in self.the_diem.values():
            diem.addWidget(w, 1)
        phai.addLayout(diem)
        khung, l, _ = khoi("Lời giải tốt dần lên")
        self.hinh_hoi_tu = hinh_ve.DoThiHoiTu()
        l.addWidget(self.hinh_hoi_tu, 1)
        phai.addWidget(khung, 1)
        hang.addLayout(phai, 9)
        return san

    def _san_hai(self, ten_trai, hinh_trai, ten_phai, hinh_phai):
        """Trang hai khối cạnh nhau (khảo sát và tình huống): hình bên trái, bảng xếp hạng bên phải."""
        san = QWidget()
        hang = QHBoxLayout(san)
        hang.setContentsMargins(0, 0, 0, 0)
        hang.setSpacing(co(14))
        for ten, hinh, gian in ((ten_trai, hinh_trai, 3), (ten_phai, hinh_phai, 2)):
            khung, l, _ = khoi(ten)
            l.addWidget(hinh, 1)
            hang.addWidget(khung, gian)
        return san

    def _gioi_thieu(self):
        """Trang giới thiệu: mục lục bên trái, nội dung gioi_thieu.html (có hình trong ung_dung/hinh) bên phải."""
        khung, lop, _ = khoi()
        lop.setContentsMargins(co(8), co(8), co(8), co(14))
        hang = QHBoxLayout()
        hang.setSpacing(co(10))
        gt = QTextBrowser(openExternalLinks=True)
        html = Path(__file__).with_name("gioi_thieu.html").read_text(encoding="utf-8")
        dpr = QApplication.primaryScreen().devicePixelRatio()

        def anh(m):
            """Ảnh to theo tỉ lệ màn hình như chữ, giữ đúng tỉ lệ khung. Thu nhỏ mượt trước, vì Qt tự thu thì nét bị răng cưa."""
            src, w = m.group(1), co(int(m.group(2)))
            goc = QImage(str(Path(__file__).parent / src))
            nho = goc.scaledToWidth(round(w * dpr), Qt.TransformationMode.SmoothTransformation)
            nho.setDevicePixelRatio(dpr)
            gt.document().addResource(QTextDocument.ResourceType.ImageResource, QUrl(src), nho)
            return f'<img src="{src}" width="{w}" height="{round(w * goc.height() / max(1, goc.width()))}">'
        html = re.sub(r'<img src="([^"]+)" width="(\d+)">', anh, html)
        gt.setHtml(html)
        gt.zoomIn(round((co(100) - 100) / 12))                 # chữ trang giới thiệu to theo tỉ lệ màn hình
        muc = QVBoxLayout()
        muc.setSpacing(co(2))
        muc.addWidget(QLabel("Nội dung", objectName="nhan_truong"))
        nhom = QButtonGroup(khung)
        for ten, chu in (("tong-quan", "1. Ứng dụng làm gì"), ("bai-toan", "2. Bài toán luồng mạng"), ("vi-sao-kho", "3. Vì sao khó"),
                         ("ma-hoa", "4. Mã hoá bằng khoá"), ("ga", "5. Thuật toán di truyền"), ("csa", "6. Crow Search"),
                         ("so-sanh", "7. GA khác CSA ở đâu"), ("moc", "8. Mốc và độ lệch"), ("ket-qua", "9. Kết quả chính"),
                         ("cach-dung", "10. Cách dùng ứng dụng"), ("ben-trong", "11. Bên trong ứng dụng")):
            b = nut(chu, "muc_gt", lambda _=False, a=ten: gt.scrollToAnchor(a))
            b.setCheckable(True)
            nhom.addButton(b)
            muc.addWidget(b)
        nhom.buttons()[0].setChecked(True)
        muc.addStretch()
        muc.addWidget(nut("Bắt đầu trình diễn", "chinh", lambda: self.doi_che_do(0), "chay"))
        hang.addLayout(muc)
        hang.addWidget(vach())
        hang.addWidget(gt, 1)
        lop.addLayout(hang, 1)
        return khung
