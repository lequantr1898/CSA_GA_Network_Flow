"""Bảng số liệu, xuất CSV và lưu hình của lượt chạy hiện tại.

Lớp trộn (mixin) của CuaSo: dùng các thuộc tính và phương thức của cửa sổ qua self."""
import csv
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (QDialog, QFileDialog, QHBoxLayout, QHeaderView, QLabel, QMenu, QMessageBox,
                               QStackedWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from . import hinh_ve
from .hang_so import TEN_TINH_HUONG
from .hinh_ve import so_vn
from .kieu import co
from .manh import khoi, nhom_nut, nut


class BangSo:
    """Phần bảng số, CSV và lưu hình của cửa sổ chính."""
    def menu_luu(self):
        """Mở menu chọn hình cần lưu của sân khấu đang hiện, hoặc lưu tất cả vào một thư mục."""
        menu = QMenu(self)
        xem = {0: "lần chạy tốt nhất của GA", 1: "lần chạy tốt nhất của CSA", 2: "mốc (lời giải tốt nhất đã biết)"}[self.nhom_xem.checkedId()]
        cac = {"chay": [(f"Luồng hàng trên mạng · {xem}", self.hinh_mang, "luong_hang"), ("Đường hội tụ", self.hinh_hoi_tu, "hoi_tu")],
               "khao_sat": [("Biểu đồ khảo sát", self.hinh_ks, "khao_sat"), ("Bảng xếp hạng", self.xep_ks, "xep_hang")],
               "tinh_huong": [("Biểu đồ tình huống", self.hinh_th, "tinh_huong"), ("Bảng so sánh", self.xep_th, "so_sanh")]}
        ds = cac[self.loai()]
        mo_ta = self.nhan_tom_tat.text()
        for ten, hinh, goi_y in ds:
            menu.addAction(ten, lambda h=hinh, g=goi_y, t=ten: h.luu(g, t, mo_ta))
        menu.addSeparator()
        menu.addAction("Lưu tất cả (PNG) vào thư mục…", lambda: self.luu_tat_ca(ds, mo_ta))
        menu.exec(self.nut_luu.mapToGlobal(self.nut_luu.rect().bottomLeft()))

    def luu_tat_ca(self, ds, mo_ta):
        """Lưu mọi hình của sân khấu đang hiện thành PNG vào thư mục người dùng chọn."""
        thu_muc = QFileDialog.getExistingDirectory(self, "Chọn thư mục lưu hình")
        if not thu_muc:
            return
        for ten, hinh, goi_y in ds:
            hinh.xuat(str(Path(thu_muc) / f"{goi_y}.png"), ten, mo_ta)
        QMessageBox.information(self, "Đã lưu", f"Đã lưu {len(ds)} hình vào {thu_muc}.")

    def mo_bang_so(self):
        """Mở hộp Bảng số cho lượt chạy hiện tại; báo nếu chưa chạy."""
        c = self.chay if self.chay and self.loai_chay == self.loai() else None
        if not c or not c.ket_qua:
            QMessageBox.information(self, "Chưa có kết quả", "Hãy chạy trước rồi mới xem bảng số.")
            return
        self.hop_bang_so(c).exec()

    def hop_bang_so(self, c):
        """Dựng hộp thoại Bảng số gồm các trang: tổng hợp, kiểm định GA – CSA, từng lần chạy, và hình phân bố khi đua."""
        trang = [self._trang_tong_hop(c.thong_ke()), self._trang_kiem_dinh(c.kiem_dinh()), self._trang_tung_lan(c.tung_lan())]
        hop = QDialog(self)
        hop.setWindowTitle("Bảng số")
        hop.resize(int(self.width() * 0.85), int(self.height() * 0.8))
        lop = QVBoxLayout(hop)
        lop.setContentsMargins(co(18), co(18), co(18), co(18))
        khung, l, dau = khoi("Bảng số")
        ten_trang = [t["ten"] for t in trang]
        dong = c.thong_ke()
        co_hinh = self.loai_chay == "chay" and all(d["lech"] for d in dong)
        if co_hinh:
            ten_trang.append("Phân bố")
        khung_tab, nhom = nhom_nut(ten_trang)
        nhom.button(0).setChecked(True)
        dau.insertWidget(1, khung_tab)
        dau.insertSpacing(1, co(16))
        dau.addWidget(nut("Xuất CSV", bam=lambda: self.xuat_csv(trang[min(nhom.checkedId(), 2)]), icon="luu"))
        l.addWidget(QLabel(self.mo_ta_lan, objectName="ghi_chu", wordWrap=True))
        ngan = QStackedWidget()
        for t in trang:
            ngan.addWidget(self._trang_widget(t))
        if co_hinh:
            w = QWidget()
            lw = QVBoxLayout(w)
            lw.setContentsMargins(0, 0, 0, 0)
            hinh = hinh_ve.DoThiDiem()
            hinh.dat([dict(nhan=d["nhom"], mau=d["mau"], ds=d["lech"], tb=d["lech_tb"], dlc=d["lech_dlc"]) for d in dong])
            hang = QHBoxLayout()
            hang.addWidget(QLabel("Mỗi chấm là kết quả cuối của một lần chạy; vạch ngang là trung bình, thanh dọc là ± độ lệch "
                                  "chuẩn.", objectName="ghi_chu", wordWrap=True), 1)
            hang.addWidget(nut("Lưu hình", "nut_mo", lambda: hinh.luu("phan_bo", "Phân bố độ lệch của từng lần chạy",
                                                                     self.mo_ta_lan), "luu"))
            lw.addLayout(hang)
            lw.addWidget(hinh, 1)
            ngan.addWidget(w)
        nhom.idClicked.connect(ngan.setCurrentIndex)
        l.addWidget(ngan, 1)
        lop.addWidget(khung)
        return hop

    def _trang_widget(self, t):
        """Một trang của hộp Bảng số: dòng lưu ý (nếu có), bảng, rồi giải thích các cột."""
        w = QWidget()
        l = QVBoxLayout(w)
        l.setContentsMargins(0, 0, 0, 0)
        l.setSpacing(co(10))
        if t.get("luu_y"):
            l.addWidget(QLabel(t["luu_y"], objectName="ghi_chu", wordWrap=True))
        if t["hien"]:
            bang = QTableWidget(len(t["hien"]), len(t["cot"]), alternatingRowColors=True, showGrid=False)
            bang.setHorizontalHeaderLabels(t["cot"])
            bang.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
            bang.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)   # cột tên giãn, cột số vừa khít
            bang.verticalHeader().setVisible(False)
            bang.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            bang.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            bang.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
            for r, (o, ma) in enumerate(zip(t["hien"], t["mau"])):
                for k, gt in enumerate(o):
                    item = QTableWidgetItem(str(gt))
                    trai = k in t["trai"]
                    item.setTextAlignment((Qt.AlignmentFlag.AlignLeft if trai else Qt.AlignmentFlag.AlignRight)
                                          | Qt.AlignmentFlag.AlignVCenter)
                    if k == 0 and ma:
                        item.setForeground(QColor(ma))
                    bang.setItem(r, k, item)
            l.addWidget(bang, 1)
        else:
            l.addStretch(1)
        l.addWidget(QLabel(t["giai_thich"], objectName="ghi_chu", wordWrap=True))
        return w

    @staticmethod
    def _trang_tong_hop(dong):
        """Mỗi nhóm một dòng: chi phí tốt nhất, trung vị, trung bình, xấu nhất, độ lệch so với mốc, tốc độ tìm ra."""
        phan_tram = lambda x, le=2: "—" if x is None else f"{so_vn(x, le)}%"
        hien = [[d["nhom"], d["so_lan"], so_vn(d["moc"]), so_vn(d["tot"]),
                 so_vn(d["trung_vi"], 1), so_vn(d["tb"], 1), so_vn(d["xau"]), so_vn(d["dlc"], 1), phan_tram(d["lech_tb"]),
                 f"{phan_tram(d['lech_tot'])} – {phan_tram(d['lech_xau'])}", f"{d['trung']}/{d['so_lan']}",
                 so_vn(d["lan_tim"]), so_vn(d["giay"], 2)]
                for d in dong]
        tho = [[d["nhom"], d["tt"], d["mang"], d["so_lan"], d["moc"], d["tot"], d["trung_vi"], round(d["tb"], 3), d["xau"],
                round(d["dlc"], 3), round(d["lech_tb"], 4), round(d["lech_tot"], 4), round(d["lech_xau"], 4), d["trung"],
                round(d["lan_tim"], 1), round(d["giay"], 3)] for d in dong]
        return dict(ten="Tổng hợp", tep="tong_hop", trai={0}, mau=[d["mau"] for d in dong], hien=hien, tho=tho,
                    cot=["Nhóm", "Số lần", "Mốc", "Tốt nhất", "Trung vị", "Trung bình", "Xấu nhất", "Độ lệch chuẩn",
                         "Lệch TB", "Lệch tốt – xấu nhất", "Trúng mốc", "Tìm ra ở lần chấm", "Giây / lần"],
                    cot_tho=["nhom", "thuat_toan", "mang", "so_lan", "moc", "tot_nhat", "trung_vi", "trung_binh",
                             "xau_nhat", "do_lech_chuan", "lech_tb_phan_tram", "lech_tot_nhat", "lech_xau_nhat",
                             "trung_moc", "lan_cham_tim_ra_tb", "giay_moi_lan"],
                    giai_thich="<b>Mốc</b>: lời giải rẻ nhất GA và CSA từng tìm được trên mạng này (bảng tính sẵn bằng "
                    "những lần chạy rất dài, hoặc chính lượt chạy này nếu rẻ hơn), dùng làm thước đo. "
                    "<b>Tốt nhất / Trung vị / Trung bình / Xấu nhất</b>: chi phí cuối của các lần chạy; trung vị là lần "
                    "đứng giữa khi xếp từ rẻ tới đắt, ít bị một lần chạy hỏng kéo lệch. <b>Độ lệch chuẩn</b>: kết quả dao "
                    "động bao nhiêu giữa các lần. <b>Lệch</b>: cao hơn mốc bao nhiêu phần trăm, 0% là trúng mốc. "
                    "<b>Trúng mốc</b>: số lần tìm ra đúng chi phí của mốc. <b>Tìm ra ở lần chấm</b>: trung bình lần chấm "
                    "điểm thứ mấy thì thuật toán tìm ra lời giải cuối cùng của nó; nhỏ là hội tụ sớm.")

    @staticmethod
    def _trang_kiem_dinh(dong):
        """Mỗi mạng có đủ GA và CSA một dòng: U, z, p, A12 và kết luận."""
        ten = lambda m: next((f"{m[:-len(k) - 1]} · {v}" for k, v in TEN_TINH_HUONG.items() if m.endswith("-" + k)), m)
        gia_p = lambda p: "< 0,0001" if p < 1e-4 else so_vn(p, 4)
        hien = [[ten(d["mang"]), d["n_ga"], d["n_csa"], so_vn(d["u"], 1), so_vn(d["z"], 2), gia_p(d["p"]), so_vn(d["a12"], 2),
                 d["hieu_ung"], d["ket_luan"]] for d in dong]
        tho = [[d["mang"], d["n_ga"], d["n_csa"], d["u"], round(d["z"], 4), round(d["p"], 6), round(d["a12"], 4), d["hieu_ung"],
                d["ket_luan"]] for d in dong]
        n = min((min(d["n_ga"], d["n_csa"]) for d in dong), default=0)
        if not dong:
            luu_y = ("Chưa có cặp để kiểm định: cần chạy cả GA và CSA trên cùng một mạng (Đua GA và CSA với cả hai thuật "
                     "toán, hoặc So sánh 6 tình huống).")
        elif n < 10:
            luu_y = (f"Mỗi thuật toán mới chạy {n} lần trên một mạng. Kiểm định cần khoảng 10 lần trở lên mới đáng tin; "
                     "với ít lần chạy, p hiếm khi nhỏ hơn 0,05 dù hai thuật toán khác nhau thật.")
        else:
            luu_y = ""
        return dict(ten="Kiểm định GA – CSA", tep="kiem_dinh", trai={0, 7, 8}, mau=[None] * len(dong), hien=hien, tho=tho,
                    luu_y=luu_y,
                    cot=["Mạng", "Số lần GA", "Số lần CSA", "U", "z", "p", "A12 (GA tốt hơn)", "Hiệu ứng", "Kết luận"],
                    cot_tho=["mang", "so_lan_ga", "so_lan_csa", "U", "z", "p", "A12_GA_tot_hon", "hieu_ung", "ket_luan"],
                    giai_thich="Kiểm định Mann-Whitney U so chi phí cuối của các lần chạy GA với các lần chạy CSA, không cần "
                    "giả định phân phối chuẩn. <b>p</b>: xác suất thấy chênh lệch lớn cỡ này nếu hai thuật toán thật ra "
                    "ngang nhau; p < 0,05 thì kết luận khác biệt có ý nghĩa. <b>A12</b>: xác suất một lần chạy GA cho chi "
                    "phí thấp hơn một lần chạy CSA; 0,5 là ngang nhau, gần 1 là GA hơn, gần 0 là CSA hơn. <b>Hiệu ứng</b> "
                    "đọc theo ngưỡng Vargha-Delaney: |A12 − 0,5| dưới 0,06 không đáng kể, dưới 0,14 nhỏ, dưới 0,21 vừa, "
                    "còn lại lớn.")

    @staticmethod
    def _trang_tung_lan(dong):
        """Mỗi lần chạy một dòng, kèm hạt giống để chạy lại đúng lần đó."""
        hien = [[d["nhom"], d["lan"], so_vn(d["chi_phi"]), f"{so_vn(d['lech'], 2)}%", "có" if d["trung"] else "không",
                 so_vn(d["lan_tim"]), d["so_cai_thien"],
                 so_vn(d["giay"], 2), d["hat"]] for d in dong]
        tho = [[d["nhom"], d["tt"], d["mang"], d["lan"], d["hat"],
                "; ".join(f"{k}={v}" for k, v in d["tham_so"].items()), d["chi_phi"],
                round(d["lech"], 4), int(d["trung"]),
                d["lan_tim"], d["so_cai_thien"], round(d["giay"], 3)] for d in dong]
        return dict(ten="Từng lần chạy", tep="tung_lan", trai={0, 8}, mau=[d["mau"] for d in dong], hien=hien, tho=tho,
                    cot=["Nhóm", "Lần", "Chi phí", "Lệch", "Trúng mốc", "Tìm ra ở lần chấm", "Số lần cải thiện", "Giây",
                         "Hạt giống"],
                    cot_tho=["nhom", "thuat_toan", "mang", "lan", "hat_giong", "tham_so", "chi_phi", "lech_phan_tram",
                             "trung_moc", "lan_cham_tim_ra", "so_lan_cai_thien", "giay"],
                    giai_thich="<b>Tìm ra ở lần chấm</b>: lần chấm điểm thứ mấy thì tìm ra lời giải cuối. <b>Số lần cải "
                    "thiện</b>: bao nhiêu lần thuật toán tìm được lời giải rẻ hơn lời giải tốt nhất trước đó. "
                    "<b>Hạt giống</b>: cùng hạt giống và cùng thiết lập thì chạy lại ra đúng kết quả này. Tệp CSV có thêm "
                    "tham số của từng lần.")

    def xuat_csv(self, t):
        """Ghi số liệu gốc (chưa làm tròn để hiển thị) của trang t ra tệp CSV người dùng chọn."""
        tep, _ = QFileDialog.getSaveFileName(self, "Lưu bảng kết quả", f"{t['tep']}_{self.loai_chay}.csv", "CSV (*.csv)")
        if not tep:
            return
        with open(tep, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            w.writerow(t["cot_tho"])
            w.writerows([["" if x is None else x for x in hang] for hang in t["tho"]])
