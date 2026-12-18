"""Dò lưới tham số cho GA hoặc CSA trên một mạng, rồi so cấu hình tốt nhất với cấu hình mặc định trên các mạng khác.

Ví dụ:
  python chinh_tham_so.py --thuat-toan GA --luoi "p_dot_bien=0.02,0.05,0.1;sigma=0.1,0.2,0.3" --mang lon-1 --kiem-lai lon-2,vua-2
  python chinh_tham_so.py --thuat-toan CSA --luoi "AP=0.05,0.1,0.2;fl=1.5,2,3" --mang lon-1 --kiem-lai lon-2,vua-2

Chỉnh trên một mạng, đánh giá trên mạng khác, để tham số không chỉ hợp với đúng một mạng.
"""
import argparse
import itertools
import random
import statistics
import sys

from luongmang import THUAT_TOAN, MucTieu, lech, moc_ban_dau, sinh_mang


def lech_tb(thuat_toan, ten, m, moc, tham_so, so_lan, ngan_sach):
    """Độ lệch trung bình so với mốc cố định của mạng (%) qua các lần chạy, và từng lần."""
    kq = []
    for lan in range(so_lan):
        mt = MucTieu(m, ngan_sach)
        thuat_toan(mt, m.D, random.Random(f"chinh-{ten}-{m.ten}-{lan}"), **tham_so)
        kq.append(lech(mt.tot_nhat, moc))
    return statistics.mean(kq), kq


def mang_tu_ten(ten):
    """Mạng từ tên dạng <cỡ>-<hạt giống>, ví dụ lon-1."""
    co, hg = ten.rsplit("-", 1)
    return sinh_mang(co, int(hg))


def main():
    """Dò lưới tham số trên một mạng, rồi kiểm lại cấu hình tốt nhất trên các mạng khác."""
    p = argparse.ArgumentParser(description="Dò lưới tham số")
    p.add_argument("--thuat-toan", choices=list(THUAT_TOAN), default="GA")
    p.add_argument("--luoi", required=True, help='ví dụ "p_dot_bien=0.02,0.05;sigma=0.1,0.2"')
    p.add_argument("--mang", default="lon-1", help="mạng dùng để chỉnh, dạng <cỡ>-<hạt giống>")
    p.add_argument("--kiem-lai", default="", help="các mạng để đánh giá lại, cách nhau dấu phẩy")
    p.add_argument("--so-lan", type=int, default=3, help="số lần chạy mỗi cấu hình khi dò")
    p.add_argument("--so-lan-kiem", type=int, default=5, help="số lần chạy khi đánh giá lại")
    p.add_argument("--ngan-sach", type=int, default=4000)
    a = p.parse_args()

    ten, thuat_toan = a.thuat_toan, THUAT_TOAN[a.thuat_toan]
    so = lambda v: None if v == "None" else int(v) if float(v).is_integer() else float(v)   # None: p_dot_bien = 1/D
    truc = [(k, [so(v) for v in vals.split(",")]) for k, vals in (muc.split("=") for muc in a.luoi.split(";"))]
    m = mang_tu_ten(a.mang)
    moc = moc_ban_dau(m)                       # mốc cố định suốt lần dò, để các cấu hình so được với nhau
    print(f"Dò {ten} trên mạng {m.ten} ({m.D} cạnh, mốc {moc.chi_phi:g} từ {moc.nguon}), {a.so_lan} lần mỗi cấu hình\n")
    ket_qua = []
    for gia_tri in itertools.product(*(vals for _, vals in truc)):
        tham_so = dict(zip((k for k, _ in truc), gia_tri))
        tb, _ = lech_tb(thuat_toan, ten, m, moc, tham_so, a.so_lan, a.ngan_sach)
        ket_qua.append((tb, tham_so))
        print(f"  {tham_so}: lệch TB {tb:.2f}%")
    tb_mac_dinh, _ = lech_tb(thuat_toan, ten, m, moc, {}, a.so_lan, a.ngan_sach)
    tb_tot, tot = min(ket_qua, key=lambda x: x[0])
    print(f"\nMặc định: {tb_mac_dinh:.2f}% · tốt nhất: {tot} với {tb_tot:.2f}%")

    for ten_mang in filter(None, a.kiem_lai.split(",")):
        mk = mang_tu_ten(ten_mang)
        mk_moc = moc_ban_dau(mk)
        cu, ds_cu = lech_tb(thuat_toan, ten, mk, mk_moc, {}, a.so_lan_kiem, a.ngan_sach)
        moi, ds_moi = lech_tb(thuat_toan, ten, mk, mk_moc, tot, a.so_lan_kiem, a.ngan_sach)
        print(f"Kiểm lại trên {mk.ten} ({mk.D} cạnh), {a.so_lan_kiem} lần: mặc định {cu:.2f}% (xấu nhất {max(ds_cu):.2f}%) "
              f"→ cấu hình mới {moi:.2f}% (xấu nhất {max(ds_moi):.2f}%)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
