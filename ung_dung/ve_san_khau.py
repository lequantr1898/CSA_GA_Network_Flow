"""Vẽ sân khấu kết quả từ lượt chạy hiện tại: thẻ điểm, đường hội tụ, luồng hàng, khảo sát, tình huống, và câu kết luận.

Lớp trộn (mixin) của CuaSo: dùng các thuộc tính và phương thức của cửa sổ qua self."""
from luongmang import CO_MANG, TINH_HUONG, giai_ma, lech, moc_ban_dau

from .hang_so import GIAI_LECH, LOAI, TEN_TINH_HUONG, THAM_SO
from .hinh_ve import so_vn
from .kieu import CHU_PHU, MAU, NHAN, bieu_tuong, co


class VeSanKhau:
    """Phần vẽ kết quả của cửa sổ chính."""
    def ve(self):
        """Vẽ sân khấu theo loại thí nghiệm đang chọn; chỉ dùng kết quả nếu nó đúng loại đó."""
        loai = self.loai()
        self.cac_san.setCurrentIndex(LOAI.index(loai))
        c = self.chay if self.chay and self.loai_chay == loai else None
        dong = c.thong_ke() if c else []
        if loai == "chay":
            self.ve_dua(c)
        elif loai == "khao_sat":
            dong = [d for d in dong if d["lech"] is not None]
            self.hinh_ks.dat([dict(nhan=d["nhom"].split("=")[-1].strip(), mau=d["mau"], ds=d["lech"], tb=d["lech_tb"],
                                   dlc=d["lech_dlc"]) for d in dong], self.ten_ks, noi=True)
            tot = min((d["lech_tb"] for d in dong), default=None)
            self.xep_ks.dat([dict(nhan=d["nhom"].split(" · ", 1)[1], phu=f"dao động ±{so_vn(d['lech_dlc'], 2)} · trúng mốc "
                                  f"{d['trung']}/{d['so_lan']}", thanh=[(d["lech_tb"], d["mau"], f"{so_vn(d['lech_tb'], 2)}%")],
                                  noi_bat=d["lech_tb"] == tot) for d in sorted(dong, key=lambda d: d["lech_tb"])])
        else:
            self.ve_tinh_huong([d for d in dong if d["lech"] is not None])
        self.nhan_tom_tat.setText(self.mo_ta_lan if c else self.tom_tat_thiet_lap())
        xong = bool(c and c.xong)
        self.dai_ket_luan.setProperty("xong", xong)
        for w in (self.dai_ket_luan, self.chu_ket_luan):
            w.style().unpolish(w)
            w.style().polish(w)
        self.icon_ket_luan.setPixmap(bieu_tuong("cup" if xong else "dong_ho", "#0c6b43" if xong else CHU_PHU, kich=co(22))
                                     .pixmap(co(22), co(22)))
        self.chu_ket_luan.setText(self.viet_ket_luan(c, loai))

    def tom_tat_thiet_lap(self):
        """Dòng tóm tắt mạng đang chọn khi chưa có lượt chạy."""
        a, b, c = CO_MANG[list(CO_MANG)[self.nhom_co.checkedId()]]
        tong = sum(x for x in self.mang.cung_cau.values() if x > 0)
        return f"Mạng {a} nhà máy, {b} kho, {c} cửa hàng · {self.mang.D} tuyến · {tong} đơn vị hàng cần chở · chưa chạy"

    def ve_dua(self, c):
        """Sân đua: hai thẻ điểm, đường hội tụ, mạng luồng hàng."""
        moc = self.moc_hien_tai()
        nguon = {"bảng tính sẵn": "lấy từ bảng tính sẵn bằng GA và CSA chạy rất lâu",
                 "khoá trung tính": "mạng chưa có trong bảng tính sẵn, tạm lấy lời giải của bộ khoá trung tính (mọi khoá 0,5)",
                 "lượt chạy này": "tìm được ngay trong lượt chạy này"}[moc.nguon]
        self.nhan_moc.setText(f"Mốc (lời giải tốt nhất đã biết): <b>{so_vn(moc.chi_phi)}</b> · {nguon}")
        goc = moc.chi_phi
        dang = c.dang if c else None
        dong = {d["tt"]: d for d in c.thong_ke()} if c else {}
        thang = None
        if c and c.xong and len(dong) == 2 and all(d["lech_tb"] is not None for d in dong.values()):
            a, b = sorted(dong.values(), key=lambda d: (round(d["lech_tb"], 2), -d["trung"]))
            if (round(a["lech_tb"], 2), a["trung"]) != (round(b["lech_tb"], 2), b["trung"]):
                thang = a["tt"]
        duong = []
        for tt, the in self.the_diem.items():
            n_tt = sum(v.tt == tt for v in c.cac_viec) if c else 0
            if not n_tt:
                the.dat("—", "chưa chạy" if not c else "không chạy trong lượt này", 0, "")
                continue
            ds = [mt for v, mt, _ in c.ket_qua if v.tt == tt]
            xong_tt = len(ds)
            dang_tt = bool(dang and dang[0].tt == tt)
            if dang_tt and dang[1].lich_su:
                ds = ds + [dang[1]]
            phan = dang[1].so_lan / c.ngan_sach if dang_tt else 0
            chu_td = (f"lần chạy {xong_tt + 1}/{n_tt} · {so_vn(dang[1].so_lan)}/{so_vn(c.ngan_sach)} lần chấm điểm" if dang_tt
                      else f"xong {xong_tt}/{n_tt} lần chạy")
            hh = "Đang chạy" if dang_tt else "Tốt hơn" if thang == tt else ""
            if not ds:
                the.dat("—", "đang chờ tới lượt", (xong_tt + phan) / n_tt, chu_td, hh)
                continue
            ds_lech = [lech(mt.tot_nhat, moc) for mt in ds]
            the.dat(f"{so_vn(sum(ds_lech) / len(ds_lech), 2)}%", f"lệch trung bình so với mốc · trúng mốc "
                    f"{sum(abs(x) < 1e-9 for x in ds_lech)}/{len(ds)}", (xong_tt + phan) / n_tt, chu_td, hh)
            doi = lambda x: 100 * (x - goc) / goc
            nhieu = len(ds) > 1
            for mt in ds:
                duong.append(([doi(x) for x in mt.lich_su], MAU[tt], 0.9 if nhieu else 2.4, 0.3 if nhieu else 1, None if nhieu else tt))
            if nhieu:                                           # đường trung bình đậm
                ngan = min(len(mt.lich_su) for mt in ds)
                duong.append(([doi(sum(mt.lich_su[i] for mt in ds) / len(ds)) for i in range(ngan)], MAU[tt], 2.6, 1,
                              f"{tt} · trung bình {len(ds)} lần"))
        self.hinh_hoi_tu.trong_chu = "Đang chạy…" if c else "Chưa có lần chạy nào.\nBấm Chạy để xem lời giải tốt dần lên."
        self.hinh_hoi_tu.dat(duong, c.ngan_sach if c else 1, True)
        if self.theo_doi and dang and dang[0].tt in THAM_SO:     # đang chạy: mạng đi theo thuật toán đang chạy
            self.nhom_xem.button(list(THAM_SO).index(dang[0].tt)).setChecked(True)
        elif self.theo_doi and c and c.xong and dong:             # chạy xong: hiện lời giải của thuật toán tốt hơn
            self.nhom_xem.button(list(THAM_SO).index(thang or next(iter(dong)))).setChecked(True)
        self.chon_xem(tu_nguoi_dung=False)

    def moc_hien_tai(self):
        """Mốc của mạng đang xem: theo lượt đua đang có nếu nó chạy trên mạng này, không thì mốc ban đầu."""
        c = self.chay if self.loai_chay == "chay" else None
        return c.moc(self.mang.ten) if c and self.mang.ten in c.moc_dau else moc_ban_dau(self.mang)

    def lan_tot_nhat(self, tt):
        """Lần chạy tốt nhất của thuật toán tt (nếu đang chạy: chính lần đang chạy)."""
        c = self.chay if self.loai_chay == "chay" else None
        if not c:
            return None
        if c.dang and c.dang[0].tt == tt:
            return c.dang[1]
        return min((mt for v, mt, _ in c.ket_qua if v.tt == tt and mt.cai_thien), key=lambda mt: mt.tot_nhat, default=None)

    def chon_xem(self, *_, tu_nguoi_dung=True):
        """Đổi nguồn luồng hàng: thanh trượt chạy qua các lần cải thiện của lần chạy tốt nhất."""
        dang_chay = bool(self.chay and not self.chay.xong)
        if tu_nguoi_dung and dang_chay:
            self.theo_doi = False                     # người xem tự chọn: thôi tự đổi theo thuật toán đang chạy
        chon = ["GA", "CSA", "MOC"][self.nhom_xem.checkedId()]
        mt = self.lan_tot_nhat(chon) if chon in THAM_SO else None
        self.thanh_truot.blockSignals(True)
        self.thanh_truot.setMaximum(max(0, len(mt.cai_thien) - 1) if mt else 0)
        if not self.timer_phat.isActive():
            self.thanh_truot.setValue(self.thanh_truot.maximum())
        self.thanh_truot.blockSignals(False)
        self.thanh_truot.setEnabled(bool(mt) and not dang_chay)
        self.nut_phat.setEnabled(bool(mt) and not dang_chay)
        self.ve_luong()

    def ve_luong(self):
        """Vẽ luồng hàng của lời giải đang chọn trên thanh trượt (GA, CSA) hoặc của mốc."""
        chon, m = ["GA", "CSA", "MOC"][self.nhom_xem.checkedId()], self.mang
        c = self.chay if self.loai_chay == "chay" else None
        mt = self.lan_tot_nhat(chon) if chon in THAM_SO else None
        moc = self.moc_hien_tai()
        if mt and mt.cai_thien:
            so_lan, diem, khoa = mt.cai_thien[min(self.thanh_truot.value(), len(mt.cai_thien) - 1)]
            _, luong = giai_ma(m, khoa)
            self.nhan_mang_tt.setText(f"{chon} · lần chấm điểm thứ {so_vn(so_lan)} · chi phí {so_vn(diem)} · "
                                      f"lệch {so_vn(lech(diem, moc), 2)}% · "
                                      f"mở {sum(x > 0 for x in luong)}/{m.D} tuyến")
            self.hinh_mang.dat(m, luong, MAU[chon], self.tuyen_cat(m))
            self.nhan_buoc.setText(f"cải thiện {self.thanh_truot.value() + 1}/{len(mt.cai_thien)}")
            return
        if chon == "MOC":
            _, luong = giai_ma(m, moc.khoa)
            self.nhan_mang_tt.setText(f"Mốc ({moc.nguon}) · chi phí {so_vn(moc.chi_phi)} · mở {sum(x > 0 for x in luong)}/{m.D} tuyến")
            self.hinh_mang.dat(m, luong, MAU["MOC"], self.tuyen_cat(m))
        else:
            khong_chay = c and chon in THAM_SO and not any(v.tt == chon for v in c.cac_viec)
            self.nhan_mang_tt.setText(f"{m.D} tuyến · chưa có luồng hàng" if not c else
                                      f"{chon} không chạy trong lượt này" if khong_chay else "Đang chờ kết quả…")
            self.hinh_mang.dat(m, None, NHAN, self.tuyen_cat(m))
        self.nhan_buoc.setText("")

    def phat_lai(self):
        """Đưa thanh trượt về lần cải thiện đầu tiên rồi cho chạy dần tới cuối."""
        self.thanh_truot.setValue(0)
        self.timer_phat.start()

    def buoc_phat_lai(self):
        """Một nhịp phát lại: tiến thanh trượt một bước, dừng ở cuối."""
        if self.thanh_truot.value() >= self.thanh_truot.maximum():
            self.timer_phat.stop()
        else:
            self.thanh_truot.setValue(self.thanh_truot.value() + 1)

    def ve_tinh_huong(self, dong):
        """Vẽ cột đôi theo tình huống và bảng ai tốt hơn ở từng tình huống."""
        theo = {}
        for d in dong:
            theo.setdefault(d["nhom"].split(" · ")[1], {})[d["tt"]] = d
        ds_th = [th for th in TINH_HUONG if th in theo]
        nhan = lambda d: f"{so_vn(d['lech_tb'], 2)}%"
        self.hinh_th.dat([TEN_TINH_HUONG[th] for th in ds_th],
                         [(tt, MAU[tt], [(theo[th][tt]["lech_tb"], theo[th][tt]["lech_dlc"], nhan(theo[th][tt]))
                                         if tt in theo[th] else None for th in ds_th]) for tt in THAM_SO])
        hang = []
        for th in ds_th:
            v = theo[th]
            hh = None
            if len(v) == 2:
                g, s = round(v["GA"]["lech_tb"], 2), round(v["CSA"]["lech_tb"], 2)
                hh = ("GA tốt hơn", MAU["GA"]) if g < s else ("CSA tốt hơn", MAU["CSA"]) if s < g else ("Ngang nhau", MAU["MOC"])
            phu = "trúng mốc: " + " · ".join(f"{tt} {d['trung']}/{d['so_lan']}" for tt, d in v.items())
            hang.append(dict(nhan=TEN_TINH_HUONG[th], phu=phu,
                             thanh=[(d["lech_tb"], MAU[tt], f"{so_vn(d['lech_tb'], 2)}%") for tt, d in v.items()], huy_hieu=hh))
        self.xep_th.dat(hang, danh_so=False)

    def viet_ket_luan(self, c, loai):
        """Một câu tiếng Việt nói kết quả nghĩa là gì, để người xem không phải tự đọc biểu đồ."""
        if not c:
            return "Chưa chạy. Bấm <b>Chạy</b> (hoặc phím Space) để bắt đầu."
        if not c.xong:
            return f"Đang chạy: xong {len(c.ket_qua)}/{len(c.cac_viec)} lần chạy. Kết luận hiện ra khi chạy xong."
        dong = [d for d in c.thong_ke() if d["lech_tb"] is not None]
        if not dong:
            return "Đã dừng trước khi có kết quả nào."
        pt = lambda d: f"{so_vn(d['lech_tb'], 2)}%"
        if loai == "chay":
            if len(dong) == 1:
                d = dong[0]
                return f"<b>{d['tt']}</b> lệch trung bình <b>{pt(d)}</b>, trúng mốc {d['trung']}/{d['so_lan']} lần. {GIAI_LECH}"
            a, b = sorted(dong, key=lambda d: (round(d["lech_tb"], 2), -d["trung"]))
            if round(a["lech_tb"], 2) == round(b["lech_tb"], 2) and a["trung"] == b["trung"]:
                cau = f"<b>GA và CSA ngang nhau</b>: cùng lệch {pt(a)}, cùng trúng mốc {a['trung']}/{a['so_lan']} lần."
            else:
                cau = (f"<b>{a['tt']} tốt hơn {b['tt']}</b> trên mạng này: lệch trung bình <b>{pt(a)}</b> so với {pt(b)}, "
                       f"trúng mốc {a['trung']}/{a['so_lan']} so với {b['trung']}/{b['so_lan']} lần.")
            return f"{cau} {GIAI_LECH}"
        if loai == "khao_sat":
            tot, xau = min(dong, key=lambda d: d["lech_tb"]), max(dong, key=lambda d: d["lech_tb"])
            ten = lambda d: d["nhom"].split(" · ", 1)[1]
            return (f"Tốt nhất: <b>{ten(tot)}</b>, lệch trung bình <b>{pt(tot)}</b>. Kém nhất: {ten(xau)}, lệch {pt(xau)}. "
                    "Thanh dọc là độ dao động giữa các lần chạy; hai thanh chồng lên nhau nhiều thì khác biệt chưa chắc chắn.")
        theo = {}
        for d in dong:
            theo.setdefault(d["nhom"].split(" · ")[1], {})[d["tt"]] = d
        du = {t: v for t, v in theo.items() if len(v) == 2}
        kho = max(theo, key=lambda t: sum(d["lech_tb"] for d in theo[t].values()) / len(theo[t]))
        ga = sum(round(v["GA"]["lech_tb"], 2) < round(v["CSA"]["lech_tb"], 2) for v in du.values())
        csa = sum(round(v["CSA"]["lech_tb"], 2) < round(v["GA"]["lech_tb"], 2) for v in du.values())
        return (f"Khó nhất: <b>{TEN_TINH_HUONG[kho]}</b>. GA tốt hơn ở <b>{ga}</b> tình huống, CSA tốt hơn ở <b>{csa}</b>, "
                f"ngang nhau ở {len(du) - ga - csa}. Lệch càng nhỏ càng tốt.")
