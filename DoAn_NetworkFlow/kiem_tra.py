"""Tự kiểm tra: chạy  python kiem_tra.py  sau mỗi lần sửa mã. Mất khoảng nửa phút."""
import random
import sys

from luongmang import (THUAT_TOAN, TINH_HUONG, MucTieu, chi_phi, giai_ma, lech, luong_hop_le, moc_ban_dau, moc_tot_hon,
                       sinh_mang, tuyen_tinh_hoa)
from luongmang.tot_nhat import doc_bang, van_tay

sys.stdout.reconfigure(encoding="utf-8")

# 1. Sinh mạng: cùng hạt giống thì ra cùng mạng; mỗi cỡ có đúng số cạnh
m = sinh_mang("nho", 1)
assert sinh_mang("nho", 1) == m and sinh_mang("nho", 2) != m
assert m.D == 2 * 3 + 3 * 4 and sinh_mang("vua", 1).D == 36
assert sum(m.cung_cau.values()) == 0

# 2. Bộ giải mã: khoá bất kỳ đều cho luồng hợp lệ, và chi phí trả về đúng là chi phí của luồng đó
rng = random.Random(0)
for _ in range(50):
    c, luong = giai_ma(m, [rng.random() for _ in range(m.D)])
    assert luong_hop_le(m, luong) and c == chi_phi(m, luong)

# 2b. Bộ giải luồng tự viết cho cùng chi phí tối ưu với networkx (networkx chỉ dùng ở đây để đối chiếu)
import networkx as nx
from luongmang.giai_ma import luong_nho_nhat
for co in ("nho", "vua", "lon"):
    mg = sinh_mang(co, 1)
    for _ in range(20):
        canh = [(u, v, cap, rng.randint(1, 5000)) for u, v, cap, _, _ in mg.canh]
        G = nx.DiGraph()
        G.add_nodes_from((n, {"demand": -b}) for n, b in mg.cung_cau.items())
        G.add_edges_from((u, v, {"capacity": cap, "weight": w}) for u, v, cap, w in canh)
        luong = luong_nho_nhat(mg.cung_cau, canh)
        assert sum(w * x for (*_, w), x in zip(canh, luong)) == nx.network_simplex(G)[0]

# 3. Bản không phí cố định là bài luồng thường: tuyến tính hoá cho đúng nghiệm tối ưu (đối chiếu networkx)
lin = m.khong_phi_co_dinh()
G = nx.DiGraph()
G.add_nodes_from((n, {"demand": -b}) for n, b in lin.cung_cau.items())
G.add_edges_from((u, v, {"capacity": cap, "weight": c}) for u, v, cap, c, _ in lin.canh)
assert tuyen_tinh_hoa(lin)[0] == nx.network_simplex(G)[0]

# 4. Bảng lời giải tốt nhất đã biết: mỗi mục giải mã lại ra đúng chi phí đã ghi; mọi mạng chuẩn đều có mục;
#    mốc không bao giờ đắt hơn tuyến tính hoá
bang = doc_bang()
chuan = {van_tay(mg): mg for c in ("nho", "vua", "lon") for h in (1, 2, 3) for t in TINH_HUONG
         for mg in [sinh_mang(c, h).tinh_huong(t)]}
assert set(bang) == set(chuan)
for k, d in bang.items():
    assert giai_ma(chuan[k], d["khoa"])[0] == d["chi_phi"], d["ten"]
moc = moc_ban_dau(m)
assert moc.nguon == "bảng tính sẵn" and moc.chi_phi <= tuyen_tinh_hoa(m)[0]

# 5. GA và CSA: dùng đúng ngân sách, điểm tốt nhất không tăng, mốc mới không bao giờ đắt hơn mốc cũ,
#    và ra đúng tối ưu ở bản không phí cố định
for ten, thuat_toan in THUAT_TOAN.items():
    mt = MucTieu(m, 1500)
    thuat_toan(mt, m.D, random.Random(1))
    assert mt.so_lan == 1500 == len(mt.lich_su), ten
    assert all(a >= b for a, b in zip(mt.lich_su, mt.lich_su[1:])), ten
    assert moc_tot_hon(moc, [mt]).chi_phi == min(moc.chi_phi, mt.tot_nhat), ten
    assert luong_hop_le(m, giai_ma(m, mt.khoa_tot)[1]), ten
    mt = MucTieu(lin, 600)
    thuat_toan(mt, lin.D, random.Random(2))
    assert abs(mt.tot_nhat - tuyen_tinh_hoa(lin)[0]) < 1e-6, ten
    print(f"{ten}: đạt · mạng {m.ten}, tốt nhất {mt.tot_nhat:g} ở bản tuyến tính")

# 5b. Kiểm định Mann-Whitney U tự viết: hai mẫu tách hẳn nhau cho p ≈ 0,0122 (xấp xỉ chuẩn có hiệu chỉnh liên tục),
#     hai mẫu giống hệt cho p = 1, đổi chỗ hai mẫu thì z đổi dấu và A12 đối xứng qua 0,5
from luongmang import mann_whitney
u, z, p, a12 = mann_whitney([1, 2, 3, 4, 5], [6, 7, 8, 9, 10])
assert u == 0 and abs(p - 0.012186) < 1e-5 and a12 == 1
assert mann_whitney([0] * 5, [0] * 5)[2] == 1
x, y = [rng.random() for _ in range(12)], [rng.random() + 0.2 for _ in range(15)]
(u1, z1, p1, a1), (u2, z2, p2, a2) = mann_whitney(x, y), mann_whitney(y, x)
assert abs(z1 + z2) < 1e-9 and abs(p1 - p2) < 1e-9 and abs(a1 + a2 - 1) < 1e-9 and u1 + u2 == 12 * 15

# 6. Chạy nền của giao diện: đủ số lần chạy, gom đúng nhóm, mốc là lời giải rẻ nhất nên mọi độ lệch đều ≥ 0
import time
from ung_dung.chay_nen import ChayNen, Viec
cn = ChayNen([Viec(tt, tt, m, {}, f"kt-{tt}-{i}", "#000") for tt in THUAT_TOAN for i in range(2)], 300)
while not cn.xong:
    time.sleep(0.05)
tk = cn.thong_ke()
assert [d["nhom"] for d in tk] == list(THUAT_TOAN) and all(d["so_lan"] == 2 for d in tk) and cn.tien_do() == 1
assert all(min(d["lech"]) >= -1e-9 for d in tk) and cn.moc(m.ten).chi_phi <= min(d["tot"] for d in tk)
assert cn.moc(m.ten).chi_phi <= moc.chi_phi and lech(moc.chi_phi, moc) == 0

print("Tất cả kiểm tra đều đạt.")
