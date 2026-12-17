"""Cửa sổ chính.

Thanh trên cùng có ba chế độ:
- Trình diễn: đi qua 12 kịch bản bằng nút ◀ ▶ hoặc phím mũi tên; mỗi kịch bản tự điền thiết lập và tự chạy.
- Tự thử: mọi thiết lập nằm trên một dải ngang phía trên, nút Chạy ở cuối dải.
- Giới thiệu: bài toán và hai thuật toán.
Hai chế độ đầu dùng chung một "sân khấu" kết quả: đua GA và CSA, khảo sát tham số, hoặc so sánh 6 tình huống. Dưới sân
khấu là dải kết luận viết bằng một câu.

Phím tắt: ← → đổi kịch bản, Space chạy hoặc dừng, F11 toàn màn hình.

Mã giao diện chia thành các tệp:
  cua_so.py         trạng thái và điều khiển (tệp này)
  dung_giao_dien.py dựng các phần của cửa sổ
  ve_san_khau.py    vẽ kết quả và viết câu kết luận
  bang_so.py        bảng số, CSV, lưu hình
  manh.py           các mảnh giao diện nhỏ; hang_so.py: hằng số; hinh_ve.py: các hình vẽ QPainter
"""
import inspect

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QMainWindow, QMessageBox, QVBoxLayout, QWidget
from luongmang import CO_MANG, THUAT_TOAN, TINH_HUONG, sinh_mang
from matplotlib import colormaps
from matplotlib.colors import to_hex

from .chay_nen import ChayNen, Viec
from .hang_so import LOAI, NGAN_SACH, SO_LAN, SO_NGUYEN, TEN_CO, TEN_LOAI, TEN_TINH_HUONG, THAM_SO
from .hinh_ve import so_vn
from .kich_ban import KICH_BAN
from .kieu import MAU, co
from .manh import gia_tri_vn, nhom_nut, thoi_gian
from .bang_so import BangSo
from .dung_giao_dien import DungGiaoDien
from .ve_san_khau import VeSanKhau


class CuaSo(DungGiaoDien, VeSanKhau, BangSo, QMainWindow):
    """Cửa sổ chính: giữ trạng thái, đổi chế độ, nạp kịch bản, đọc thiết lập, chạy và theo dõi tiến độ."""

    def __init__(self):
        """Dựng cửa sổ, nối tín hiệu và phím tắt, sinh mạng đầu tiên, mở chế độ Trình diễn."""
        super().__init__()
        self.setWindowTitle("Ứng dụng GA và Crow Search Algorithm cho bài toán Network flow")
        self.setMinimumSize(1200, 720)
        self.goc = self.mang = self.chay = self.loai_chay = self.cho = None
        self.kb, self.kb_khop, self._dang_nap, self.theo_doi = 0, False, False, True
        self.ten_ks, self.mo_ta_lan, self.nhom_gia_tri, self.gia_tri_ks = "", "", None, []
        self.timer = QTimer(self, interval=250)
        self.timer.timeout.connect(self.cap_nhat)
        self.timer_phat = QTimer(self, interval=200)
        self.timer_phat.timeout.connect(self.buoc_phat_lai)

        goc = QWidget(objectName="nen")
        lop = QVBoxLayout(goc)
        lop.setContentsMargins(0, 0, 0, 0)
        lop.setSpacing(0)
        lop.addWidget(self._thanh_tren())
        than = QVBoxLayout()
        than.setContentsMargins(co(24), co(18), co(24), co(18))
        than.setSpacing(co(14))
        self.dai_trinh_dien = self._dai_trinh_dien()
        self.dai_tu_thu = self._dai_tu_thu()
        self.san = self._san_khau()
        self.gioi_thieu = self._gioi_thieu()
        for w, gian in ((self.dai_trinh_dien, 0), (self.dai_tu_thu, 0), (self.san, 1), (self.gioi_thieu, 1)):
            than.addWidget(w, gian)
        lop.addLayout(than, 1)
        self.setCentralWidget(goc)
        self.hop_tham_so = self._hop_tham_so()

        # nối tín hiệu khi mọi ô đã dựng xong
        self.nhom_loai.idClicked.connect(self.da_doi)
        self.nhom_co.idClicked.connect(self.doi_mang_goc)
        self.o_hat_mang.valueChanged.connect(self.doi_mang_goc)
        self.o_tinh_huong.currentIndexChanged.connect(self.doi_tinh_huong)
        self.o_tuyen_cat.currentIndexChanged.connect(self.doi_tinh_huong)
        for nhom in (self.nhom_tt, self.nhom_so_lan):
            nhom.idClicked.connect(self.da_doi)
        self.o_ngan_sach.currentIndexChanged.connect(self.da_doi)
        for o in self.o_tham_so.values():
            o.valueChanged.connect(self.da_doi)
        self.nhom_ks_tt.idClicked.connect(self.doi_tt_khao_sat)
        self.o_ks_ts.currentIndexChanged.connect(self.doi_ts_khao_sat)
        for phim, viec in ((Qt.Key.Key_Left, lambda: self.buoc_kich_ban(-1)), (Qt.Key.Key_Right, lambda: self.buoc_kich_ban(1)),
                           (Qt.Key.Key_Space, self.chay_hoac_dung), (Qt.Key.Key_F11, self.toan_man_hinh),
                           (Qt.Key.Key_Escape, self.thoat_toan_man_hinh)):
            QShortcut(QKeySequence(phim), self, viec, context=Qt.ShortcutContext.ApplicationShortcut)
        self.doi_tt_khao_sat()
        self.doi_mang_goc()
        self.khoa(False)
        self.doi_che_do(0)

    def doi_che_do(self, i):
        """Đổi giữa Trình diễn (0), Tự thử (1), Giới thiệu (2)."""
        self.nhom_che_do.button(i).setChecked(True)
        self.dai_trinh_dien.setVisible(i == 0)
        self.dai_tu_thu.setVisible(i == 1)
        self.san.setVisible(i != 2)
        self.gioi_thieu.setVisible(i == 2)
        if i == 0 and not self.kb_khop:
            self.nap_kich_ban(self.kb)                         # thiết lập đã đổi khi tự thử: nạp lại đúng kịch bản
        self.cap_nhat_dieu_khien()

    def buoc_kich_ban(self, d):
        """Sang kịch bản trước (d = -1) hoặc sau (d = 1); chỉ có tác dụng ở chế độ Trình diễn."""
        if self.nhom_che_do.checkedId() == 0:
            self.nap_kich_ban(max(0, min(len(KICH_BAN) - 1, self.kb + d)))

    def nap_kich_ban(self, i):
        """Điền mọi thiết lập theo kịch bản rồi chạy luôn. Đang chạy thì dừng trước, chạy xong lượt cũ mới nạp."""
        self.kb = i
        self.cap_nhat_trinh_dien()
        if self.chay and not self.chay.xong:
            self.cho = i
            self.chay.dung()
            return
        kb = KICH_BAN[i]
        self._dang_nap = True
        self.nhom_loai.button(LOAI.index(kb["che_do"])).setChecked(True)
        self.nhom_co.button(list(CO_MANG).index(kb["co"])).setChecked(True)
        self.o_tinh_huong.setCurrentIndex(self.o_tinh_huong.findData(kb["tinh_huong"]))
        self.o_hat_mang.setValue(kb["hat"])
        self.o_hat.setValue(0)
        self.o_ngan_sach.setCurrentIndex(NGAN_SACH.index(kb["ngan_sach"]))
        self.nhom_so_lan.button(SO_LAN.index(kb["so_lan"])).setChecked(True)
        for tt in THAM_SO:
            self.mac_dinh(tt)
        if kb["che_do"] == "chay":
            self.nhom_tt.button(2 if len(kb["thuat_toan"]) == 2 else list(THAM_SO).index(kb["thuat_toan"][0])).setChecked(True)
        elif kb["che_do"] == "khao_sat":
            tt, ten, gia_tri = kb["thuat_toan"]
            self.nhom_ks_tt.button(list(THAM_SO).index(tt)).setChecked(True)
            self.doi_tt_khao_sat()
            self.o_ks_ts.setCurrentIndex(self.o_ks_ts.findData(ten))
            for j, g in enumerate(self.gia_tri_ks):
                self.nhom_gia_tri.button(j).setChecked(g in gia_tri)
        self._dang_nap = False
        self.doi_mang_goc()
        self.kb_khop = True
        self.bat_dau()

    def cap_nhat_trinh_dien(self):
        """Ghi số thứ tự, tên, điều cần quan sát của kịch bản hiện tại lên dải Trình diễn."""
        kb = KICH_BAN[self.kb]
        self.nhom_cham.button(self.kb).setChecked(True)
        for i, b in enumerate(self.nhom_cham.buttons()):
            b.setFixedWidth(co(28) if i == self.kb else co(10))
        self.nhan_so_kb.setText(f"Kịch bản {self.kb + 1} / {len(KICH_BAN)}  ·  {TEN_LOAI[kb['che_do']]}  ·  "
                                f"{thoi_gian(kb['giay'])}")
        self.nhan_ten_kb.setText(kb["ten"].split(" · ", 1)[1])
        self.nhan_quan_sat.setText(f"<b>Điều cần quan sát:</b> {kb['quan_sat']}")
        self.nut_truoc.setEnabled(self.kb > 0)
        self.nut_sau.setEnabled(self.kb + 1 < len(KICH_BAN))

    def da_doi(self):
        """Người dùng tự đổi một thiết lập: kết quả trên sân khấu không còn ứng với kịch bản."""
        if not self._dang_nap:
            self.kb_khop = False
        self.cap_nhat_dieu_khien()

    def cap_nhat_dieu_khien(self):
        """Hiện đúng ô thiết lập mà loại thí nghiệm cần, ghi số lần chạy lên nút Chạy, đổi sân khấu theo loại."""
        loai = self.loai()
        self.bao_tinh_huong.setVisible(loai != "tinh_huong")
        self.bao_tt.setVisible(loai == "chay")
        for w in (self.bao_ks_tt, self.bao_ks_ts, self.bao_gia_tri):
            w.setVisible(loai == "khao_sat")
        self.bao_tuyen_cat.setVisible(self.o_tinh_huong.currentData() == "cat_tuyen" and loai != "tinh_huong")
        sua = [tt for tt in THAM_SO if self.tham_so(tt) != self.tham_so_mac_dinh(tt)]
        self.nut_tham_so.setText(f"Tham số · đã sửa {', '.join(sua)}" if sua else "Tham số")
        self.nut_chay.setText(f"Chạy  ·  {self.so_viec()} lần")
        self.giai_thich.setText({
            "chay": "GA và CSA cùng giải một mạng với cùng ngân sách chấm điểm. Xem ai lệch ít hơn so với mốc (lời giải tốt nhất đã biết).",
            "khao_sat": "Mỗi giá trị chạy một số lần như nhau; các tham số khác lấy ở nút Tham số.",
            "tinh_huong": "GA và CSA chạy trên cả 6 tình huống: mạng gốc, phí cố định cao, phí cố định thấp, sức chứa chặt, "
                          "cắt một tuyến, không phí cố định."}[loai])
        self.ve()

    def tham_so_mac_dinh(self, tt):
        """Tham số mặc định của GA hoặc CSA, đọc thẳng từ chữ ký hàm trong luongmang."""
        mac_dinh = inspect.signature(THUAT_TOAN[tt]).parameters
        return {ten: mac_dinh[ten].default for ten, *_ in THAM_SO[tt]}

    def mac_dinh(self, tt):
        """Đặt lại các ô tham số của một thuật toán về mặc định."""
        for ten, gt in self.tham_so_mac_dinh(tt).items():
            self.o_tham_so[(tt, ten)].setValue(gt)

    def tham_so(self, tt):
        """Tham số đang đặt trong hộp Tham số cho thuật toán tt."""
        return {ten: self.o_tham_so[(tt, ten)].value() for ten, *_ in THAM_SO[tt]}

    def loai(self):
        """Loại thí nghiệm đang chọn: chay, khao_sat hoặc tinh_huong."""
        return LOAI[self.nhom_loai.checkedId()]

    def so_lan(self):
        """Số lần chạy mỗi thuật toán (hoặc mỗi giá trị khảo sát)."""
        return SO_LAN[self.nhom_so_lan.checkedId()]

    def tt_ks(self):
        """Thuật toán đang chọn trong thí nghiệm khảo sát tham số."""
        return list(THAM_SO)[self.nhom_ks_tt.checkedId()]

    def gia_tri_chon(self):
        """Các giá trị tham số đang được bấm chọn để khảo sát."""
        return [g for i, g in enumerate(self.gia_tri_ks) if self.nhom_gia_tri.button(i).isChecked()]

    def so_viec(self):
        """Tổng số lần chạy mà nút Chạy sẽ bắt đầu, ghi lên nút."""
        return self.so_lan() * {"chay": 2 if self.nhom_tt.checkedId() == 2 else 1, "khao_sat": len(self.gia_tri_chon()),
                                "tinh_huong": 2 * len(TINH_HUONG)}[self.loai()]

    def doi_tt_khao_sat(self):
        """Đổi thuật toán khảo sát: nạp lại danh sách tham số của nó."""
        self.o_ks_ts.blockSignals(True)
        self.o_ks_ts.clear()
        for ten, nhan, *_ in THAM_SO[self.tt_ks()]:
            self.o_ks_ts.addItem(nhan, ten)
        self.o_ks_ts.blockSignals(False)
        self.doi_ts_khao_sat()

    def doi_ts_khao_sat(self):
        """Đổi tham số khảo sát: dựng lại các chip giá trị gợi ý, chọn sẵn tất cả."""
        tt, ten = self.tt_ks(), self.o_ks_ts.currentData()
        *_, self.gia_tri_ks, giai_thich = next(t for t in THAM_SO[tt] if t[0] == ten)
        self.o_ks_ts.setToolTip(giai_thich)
        if self.nhom_gia_tri:
            cu = self.nhom_gia_tri.parent()
            cu.setParent(None)                    # gỡ ngay khỏi giao diện; deleteLater chỉ xoá ở vòng sự kiện sau
            cu.deleteLater()
        khung, self.nhom_gia_tri = nhom_nut([gia_tri_vn(g) for g in self.gia_tri_ks], chip=True, nhieu=True)
        for b in self.nhom_gia_tri.buttons():
            b.setChecked(True)
        self.nhom_gia_tri.idClicked.connect(self.da_doi)
        self.lop_chip.addWidget(khung)
        if self.mang:
            self.da_doi()

    def doi_mang_goc(self):
        """Sinh lại mạng theo cỡ và hạt giống, dựng lại danh sách tuyến có thể cắt."""
        if self._dang_nap:
            return
        self.goc = sinh_mang(list(CO_MANG)[self.nhom_co.checkedId()], self.o_hat_mang.value())
        mac_dinh = self.goc.tinh_huong("cat_tuyen").canh           # tuyến mà tình huống cắt theo mặc định
        self.o_tuyen_cat.blockSignals(True)
        self.o_tuyen_cat.clear()
        for u, v, cap, c, f in self.goc.canh:
            self.o_tuyen_cat.addItem(f"{u} → {v}   sức chứa {cap} · cước {c} · phí mở {f}")
        self.o_tuyen_cat.setCurrentIndex(next(i for i, e in enumerate(self.goc.canh) if e not in mac_dinh))
        self.o_tuyen_cat.blockSignals(False)
        self.doi_tinh_huong()

    def doi_tinh_huong(self):
        """Áp tình huống đang chọn lên mạng gốc; kết quả cũ bị bỏ vì thuộc mạng khác."""
        if self._dang_nap:
            return
        th = self.o_tinh_huong.currentData()
        try:
            self.mang = self.goc.tinh_huong(th, bo=self.o_tuyen_cat.currentIndex())
        except ValueError as loi:
            QMessageBox.warning(self, "Không chở đủ hàng", f"{loi}. Hãy chọn tuyến khác.")
            return
        if not (self.chay and not self.chay.xong):
            self.chay = None                                      # kết quả cũ thuộc về mạng khác
        self.nhom_xem.button(0).setChecked(True)
        self.da_doi()

    def tuyen_cat(self, mang):
        """Tuyến (u, v) bị cắt nếu mạng là tình huống cắt tuyến, không thì None."""
        if mang.ten.endswith("cat_tuyen"):
            return next(e[:2] for e in self.goc.canh if e not in mang.canh)
        return None

    def bat_dau(self):
        """Lập danh sách việc theo loại thí nghiệm và thiết lập hiện tại, rồi chạy ở luồng phụ."""
        if self.chay and not self.chay.xong:
            return
        loai, hat, so_lan = self.loai(), self.o_hat.value(), self.so_lan()
        ts = {tt: self.tham_so(tt) for tt in THAM_SO}
        dai = lambda tt, i, n: to_hex(colormaps[{"GA": "Blues", "CSA": "Oranges"}[tt]](0.45 + 0.5 * i / max(1, n - 1)))
        if loai == "chay":
            cac_tt = [["GA"], ["CSA"], ["GA", "CSA"]][self.nhom_tt.checkedId()]
            viec = [Viec(tt, tt, self.mang, ts[tt], f"{tt}-{self.mang.ten}-{hat}-{lan}", MAU[tt])
                    for lan in range(so_lan) for tt in cac_tt]
            mo_ta = f"{' và '.join(cac_tt)} · {so_lan} lần mỗi thuật toán"
        elif loai == "khao_sat":
            tt, ten, gia_tri = self.tt_ks(), self.o_ks_ts.currentData(), self.gia_tri_chon()
            if len(gia_tri) < 2:
                QMessageBox.information(self, "Chọn thêm giá trị", "Hãy chọn ít nhất hai giá trị để so sánh.")
                return
            gia_tri = [int(g) if ten in SO_NGUYEN else float(g) for g in gia_tri]
            self.ten_ks = self.o_ks_ts.currentText()
            viec = [Viec(f"{tt} · {self.ten_ks} = {gia_tri_vn(g)}", tt, self.mang, {**ts[tt], ten: g},
                         f"ks-{tt}-{ten}-{g}-{hat}-{lan}", dai(tt, i, len(gia_tri)))
                    for i, g in enumerate(gia_tri) for lan in range(so_lan)]
            mo_ta = f"{tt} · {self.ten_ks} = {'; '.join(map(gia_tri_vn, gia_tri))} · {so_lan} lần mỗi giá trị"
        else:
            viec = []
            for th in TINH_HUONG:
                m = self.goc.tinh_huong(th, bo=self.o_tuyen_cat.currentIndex())
                viec += [Viec(f"{tt} · {th}", tt, m, ts[tt], f"th-{tt}-{m.ten}-{hat}-{lan}", MAU[tt])
                         for tt in THAM_SO for lan in range(so_lan)]
            mo_ta = f"GA và CSA · 6 tình huống · {so_lan} lần mỗi thuật toán"
        th = "" if loai == "tinh_huong" else f" · {TEN_TINH_HUONG[self.o_tinh_huong.currentData()].lower()}"
        self.mo_ta_lan = (f"Mạng {TEN_CO[list(CO_MANG)[self.nhom_co.checkedId()]].lower()} ({self.mang.D} tuyến){th} · {mo_ta}"
                          f" · ngân sách {so_vn(self.o_ngan_sach.currentData())} lần chấm điểm")
        self.loai_chay, self.theo_doi = loai, True
        self.chay = ChayNen(viec, self.o_ngan_sach.currentData())
        self.khoa(True)
        self.timer.start()
        self.cap_nhat()

    def chay_hoac_dung(self):
        """Phím Space: dừng nếu đang chạy, chạy nếu đang nghỉ."""
        if self.chay and not self.chay.xong:
            self.dung()
        elif self.nhom_che_do.checkedId() != 2:
            self.bat_dau()

    def khoa(self, dang):
        """Khoá các ô thiết lập khi đang chạy; đổi nút Chạy thành Dừng và hiện thanh tiến độ."""
        for w in (self.nhom_loai, self.nhom_co, self.nhom_so_lan, self.nhom_tt, self.nhom_ks_tt):
            for b in w.buttons():
                b.setEnabled(not dang)
        for w in (self.o_tinh_huong, self.o_ngan_sach, self.o_ks_ts, self.o_tuyen_cat, self.bao_chip, self.nut_tham_so):
            w.setEnabled(not dang)
        for w in (self.nut_chay, self.nut_chay_lai):
            w.setVisible(not dang)
        for w in (self.nut_dung_1, self.nut_dung_2, self.thanh):
            w.setVisible(dang)

    def dung(self):
        """Xin luồng phụ dừng sớm."""
        if self.chay:
            self.chay.dung()

    def cap_nhat(self):
        """Gọi bởi QTimer mỗi 250 ms: cập nhật tiến độ, vẽ lại, mở kịch bản đang chờ khi chạy xong."""
        c = self.chay
        self.thanh.setValue(int(1000 * c.tien_do()))
        if c.xong:
            self.timer.stop()
            self.khoa(False)
            if self.cho is not None:
                i, self.cho = self.cho, None
                self.nap_kich_ban(i)
                return
            self.thanh_truot.setValue(self.thanh_truot.maximum())
        self.ve()

    def toan_man_hinh(self):
        """F11: bật hoặc tắt toàn màn hình."""
        self.thoat_toan_man_hinh() if self.isFullScreen() else self.showFullScreen()

    def thoat_toan_man_hinh(self):
        """Esc: thoát toàn màn hình nếu đang bật."""
        if self.isFullScreen():
            self.showMaximized()

