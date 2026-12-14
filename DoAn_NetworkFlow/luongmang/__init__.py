"""GA và Crow Search Algorithm cho bài toán luồng chi phí nhỏ nhất có phí cố định."""
from .mang import CO_MANG, TINH_HUONG, Mang, sinh_mang
from .giai_ma import MucTieu, chi_phi, giai_ma, luong_hop_le, tuyen_tinh_hoa
from .tot_nhat import Moc, lech, moc_ban_dau, moc_tot_hon
from .ga import ga
from .csa import csa
from .thong_ke import doc_a12, mann_whitney

THUAT_TOAN = {"GA": ga, "CSA": csa}
