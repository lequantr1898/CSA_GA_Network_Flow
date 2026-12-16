"""Tạo bảng lời giải tốt nhất đã biết (luongmang/tot_nhat_da_biet.json) bằng chính GA và CSA, chạy rất lâu.

Mỗi mạng: GA và CSA mỗi thuật toán chạy --so-lan lần, mỗi lần --ngan-sach lần chấm điểm (gấp 10 lần thí nghiệm),
giữ lời giải rẻ nhất. Bảng chỉ được cập nhật khi tìm được lời giải rẻ hơn, nên chạy lại bao nhiêu lần cũng không làm
mốc kém đi. Chạy song song trên mọi nhân CPU.

Ví dụ:
  python tim_tot_nhat.py                                   # 3 cỡ × hạt giống 1, 2, 3 × 6 tình huống (khoảng 10 phút)
  python tim_tot_nhat.py --co lon --hat-giong 4 --so-lan 4
"""
import argparse
import json
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor

from luongmang import CO_MANG, THUAT_TOAN, TINH_HUONG, MucTieu, sinh_mang
from luongmang.tot_nhat import TEP_BANG, doc_bang, moc_ban_dau, van_tay


def cac_mang(co, hat_giong):
    """Mọi mạng cần có mốc: mỗi cỡ × hạt giống × tình huống (cắt tuyến theo mặc định)."""
    return [sinh_mang(c, h).tinh_huong(t) for c in co for h in hat_giong for t in TINH_HUONG]


def mot_lan(viec):
    """Một lần chạy dài của một thuật toán trên một mạng; trả về (vân tay, tên mạng, chi phí, khoá)."""
    co, hg, th, tt, lan, ngan_sach = viec
    m = sinh_mang(co, hg).tinh_huong(th)
    mt = MucTieu(m, ngan_sach)
    THUAT_TOAN[tt](mt, m.D, random.Random(f"moc-{tt}-{m.ten}-{lan}"))
    return van_tay(m), m.ten, mt.tot_nhat, mt.khoa_tot


def main():
    """Chạy song song mọi lần chạy dài, gộp lời giải rẻ nhất của mỗi mạng vào bảng."""
    p = argparse.ArgumentParser(description="Tạo bảng lời giải tốt nhất đã biết bằng GA và CSA chạy dài")
    p.add_argument("--co", default=",".join(CO_MANG))
    p.add_argument("--hat-giong", default="1,2,3")
    p.add_argument("--so-lan", type=int, default=6, help="số lần chạy mỗi thuật toán trên mỗi mạng")
    p.add_argument("--ngan-sach", type=int, default=40000, help="số lần chấm điểm mỗi lần chạy")
    a = p.parse_args()
    co, hat = a.co.split(","), [int(h) for h in a.hat_giong.split(",")]

    bang = dict(doc_bang())
    for m in cac_mang(co, hat):                                 # mốc khoá trung tính: luôn có, lần chạy dài chỉ có thể tốt hơn
        k = van_tay(m)
        if k not in bang:
            moc = moc_ban_dau(m)
            bang[k] = dict(ten=m.ten, chi_phi=moc.chi_phi, khoa=list(moc.khoa))
    viec = [(c, h, t, tt, lan, a.ngan_sach) for c in co for h in hat for t in TINH_HUONG for tt in THUAT_TOAN
            for lan in range(a.so_lan)]
    t0 = time.perf_counter()
    with ProcessPoolExecutor() as ho:
        for i, (k, ten, chi_phi, khoa) in enumerate(ho.map(mot_lan, viec, chunksize=1), 1):
            if chi_phi < bang[k]["chi_phi"] - 1e-9:
                bang[k] = dict(ten=ten, chi_phi=chi_phi, khoa=list(khoa))
            if i % 50 == 0 or i == len(viec):
                print(f"  {i}/{len(viec)} lần chạy · {time.perf_counter() - t0:.0f}s", flush=True)
    TEP_BANG.write_text(json.dumps(dict(sorted(bang.items(), key=lambda kv: kv[1]["ten"])), ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print(f"Đã ghi {len(bang)} mạng vào {TEP_BANG}")
    for d in sorted(bang.values(), key=lambda d: d["ten"]):
        print(f"  {d['ten']:<22} {d['chi_phi']:>10g}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
