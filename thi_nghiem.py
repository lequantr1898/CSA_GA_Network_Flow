"""Chạy thí nghiệm GA và CSA, đo độ lệch so với lời giải tốt nhất đã biết và so với cách tuyến tính hoá.

Mốc của mỗi mạng là lời giải rẻ nhất giữa bảng tính sẵn (tim_tot_nhat.py), cách tuyến tính hoá và mọi lần chạy GA, CSA
của chính thí nghiệm này (xem luongmang/tot_nhat.py). Không dùng bộ giải nào ngoài GA và CSA.

Ví dụ:
  python thi_nghiem.py                                         # mạng vừa, 1 mạng, 10 lần chạy: chạy thử nhanh
  python thi_nghiem.py --co nho,vua,lon --hat-giong 1,2,3 --so-lan 30 --ngan-sach 4000 --tinh-huong co_ban,khong_phi
  python thi_nghiem.py --co vua --tinh-huong co_ban,phi_cao,phi_thap,chat,cat_tuyen   # khai thác các tình huống

Ghi vào thư mục ket_qua/:
  chi_tiet.csv     mỗi lần chạy một dòng
  tong_hop.csv     mỗi mạng × thuật toán một dòng
  kiem_dinh.csv    mỗi mạng một dòng: kiểm định Mann-Whitney U so độ lệch của GA và CSA, kèm độ lớn hiệu ứng A12
  hoi_tu_<mạng>.png  đường hội tụ trung bình của GA và CSA
"""
import argparse
import csv
import random
import statistics
import sys
import time
from pathlib import Path

from luongmang import (THUAT_TOAN, TINH_HUONG, MucTieu, doc_a12, lech, mann_whitney, moc_ban_dau, moc_tot_hon, sinh_mang,
                       tuyen_tinh_hoa)

MAU = {"GA": "#c2257a", "CSA": "#c98200"}


def ve_hoi_tu(lich, moc, tuyen_tinh, ten, duong_dan):
    """Độ lệch so với mốc (%) trung bình qua các lần chạy, theo số lần chấm điểm."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return
    fig, ax = plt.subplots(figsize=(7, 4))
    for tt, cac_lan in lich.items():
        n = min(len(l) for l in cac_lan)
        tb = [statistics.mean(lech(l[i], moc) for l in cac_lan) for i in range(n)]
        ax.plot(range(1, n + 1), tb, color=MAU[tt], lw=2, label=f"{tt} (trung bình {len(cac_lan)} lần)")
    ax.axhline(lech(tuyen_tinh, moc), color="#556275", ls="--", lw=1.2, label="tuyến tính hoá")
    ax.axhline(0, color="#087f5e", lw=1.2, label="tốt nhất đã biết (mốc)")
    ax.set_yscale("symlog", linthresh=1)
    ax.set_xlabel("số lần chấm điểm")
    ax.set_ylabel("lệch so với mốc (%)")
    ax.set_title(f"Hội tụ trên mạng {ten}")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(duong_dan, dpi=120)
    plt.close(fig)


def so_sanh(m, lech_ga, lech_csa, muc=0.05):
    """Kiểm định Mann-Whitney U trên độ lệch của GA và CSA ở một mạng, in kết luận và trả về một dòng cho kiem_dinh.csv."""
    u, z, p, a12 = mann_whitney(lech_ga, lech_csa)
    if p >= muc:
        ket_luan = "không khác biệt có ý nghĩa"
    else:
        ket_luan = ("GA" if a12 > 0.5 else "CSA") + " tốt hơn có ý nghĩa"
    print(f"  Mann-Whitney U = {u:g}, z = {z:+.2f}, p = {p:.4f} · A12 (GA tốt hơn) = {a12:.2f}, hiệu ứng {doc_a12(a12)} · {ket_luan}")
    return dict(mang=m.ten, D=m.D, so_lan_moi_tt=len(lech_ga), U=u, z=round(z, 3), p=round(p, 5), A12_GA_tot_hon=round(a12, 3),
                hieu_ung=doc_a12(a12), ket_luan=ket_luan)


def main():
    """Đọc tham số dòng lệnh, chạy GA và CSA trên mọi mạng × tình huống, đo lệch so với mốc, kiểm định, ghi CSV và hình."""
    p = argparse.ArgumentParser(description="Thí nghiệm GA và CSA cho luồng có phí cố định")
    p.add_argument("--co", default="vua", help="cỡ mạng, cách nhau dấu phẩy: nho, vua, lon")
    p.add_argument("--hat-giong", default="1", help="hạt giống sinh mạng, cách nhau dấu phẩy")
    p.add_argument("--tinh-huong", default="co_ban", help="tình huống, cách nhau dấu phẩy: " + ", ".join(TINH_HUONG))
    p.add_argument("--so-lan", type=int, default=10, help="số lần chạy mỗi thuật toán trên mỗi mạng")
    p.add_argument("--ngan-sach", type=int, default=4000, help="số lần chấm điểm mỗi lần chạy")
    p.add_argument("--ra", default="ket_qua", help="thư mục ghi kết quả")
    a = p.parse_args()

    ra = Path(a.ra)
    ra.mkdir(exist_ok=True)
    chi_tiet, tong_hop, kiem_dinh = [], [], []
    for co in a.co.split(","):
        for hg in a.hat_giong.split(","):
            goc = sinh_mang(co, int(hg))
            for m in [goc.tinh_huong(t) for t in a.tinh_huong.split(",")]:
                tt, _ = tuyen_tinh_hoa(m)
                chay = {}                                         # thuật toán -> [(lần, MucTieu, giây)]
                for ten, thuat_toan in THUAT_TOAN.items():
                    for lan in range(a.so_lan):
                        mt = MucTieu(m, a.ngan_sach)
                        t0 = time.perf_counter()
                        thuat_toan(mt, m.D, random.Random(f"{ten}-{m.ten}-{lan}"))
                        chay.setdefault(ten, []).append((lan, mt, time.perf_counter() - t0))
                moc = moc_tot_hon(moc_ban_dau(m), [mt for ds in chay.values() for _, mt, _ in ds])
                print(f"\n=== Mạng {m.ten}: {m.D} cạnh · mốc {moc.chi_phi:g} (từ {moc.nguon}) · tuyến tính hoá {tt:g} "
                      f"({lech(tt, moc):+.2f}%)")
                lech_tt = {}
                for ten, ds in chay.items():
                    cac_lan = [dict(mang=m.ten, D=m.D, thuat_toan=ten, lan=lan, chi_phi=mt.tot_nhat, moc=moc.chi_phi,
                                    nguon_moc=moc.nguon, tuyen_tinh_hoa=tt, lech_phan_tram=round(lech(mt.tot_nhat, moc), 4),
                                    trung_moc=abs(lech(mt.tot_nhat, moc)) < 1e-9, thoi_gian=round(giay, 3)) for lan, mt, giay in ds]
                    chi_tiet += cac_lan
                    lech_ds = lech_tt[ten] = [r["lech_phan_tram"] for r in cac_lan]
                    dong = dict(mang=m.ten, D=m.D, thuat_toan=ten, so_lan=a.so_lan, trung_moc=sum(r["trung_moc"] for r in cac_lan),
                                lech_tb=round(statistics.mean(lech_ds), 3), lech_do_lech_chuan=round(statistics.pstdev(lech_ds), 3),
                                lech_xau_nhat=round(max(lech_ds), 3), thoi_gian_tb=round(statistics.mean(r["thoi_gian"] for r in cac_lan), 2))
                    tong_hop.append(dong)
                    print(f"  {ten:>4}: trúng mốc {dong['trung_moc']}/{a.so_lan} · lệch TB {dong['lech_tb']}% "
                          f"(± {dong['lech_do_lech_chuan']}) · xấu nhất {dong['lech_xau_nhat']}% · {dong['thoi_gian_tb']}s/lần")
                kiem_dinh.append(so_sanh(m, lech_tt["GA"], lech_tt["CSA"]))
                ve_hoi_tu({ten: [mt.lich_su for _, mt, _ in ds] for ten, ds in chay.items()}, moc, tt, m.ten,
                          ra / f"hoi_tu_{m.ten}.png")

    for ten_tep, dong in (("chi_tiet.csv", chi_tiet), ("tong_hop.csv", tong_hop), ("kiem_dinh.csv", kiem_dinh)):
        with open(ra / ten_tep, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=list(dong[0]))
            w.writeheader()
            w.writerows(dong)
    print(f"\nĐã ghi kết quả vào {ra.resolve()}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")        # cửa sổ lệnh Windows mặc định không in được tiếng Việt
    main()
