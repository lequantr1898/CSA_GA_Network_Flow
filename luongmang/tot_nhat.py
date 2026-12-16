"""Mốc đo độ lệch: lời giải tốt nhất đã biết của mỗi mạng.

Đồ án chỉ dùng GA và CSA, không gọi bộ giải nào khác, nên không có nghiệm tối ưu chứng minh được để so. Thay vào đó,
mỗi mạng có một mốc là lời giải rẻ nhất từng tìm được, lấy từ ba nguồn:
  1. bảng tot_nhat_da_biet.json, do tim_tot_nhat.py tạo bằng cách cho GA và CSA chạy rất lâu (ngân sách lớn, nhiều lần);
  2. lời giải của bộ khoá trung tính (mọi khoá bằng 0.5), luôn có sẵn cho mạng bất kỳ;
  3. mọi lần chạy GA và CSA của lượt đang so sánh (người gọi tự đưa vào bằng moc_tot_hon).
Lệch (%) = 100 × (chi phí tìm được − chi phí mốc) / chi phí mốc; 0% là trúng mốc.
"""
import hashlib
import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

TEP_BANG = Path(__file__).with_name("tot_nhat_da_biet.json")


@dataclass(frozen=True)
class Moc:
    """Một lời giải dùng làm mốc: chi phí, bộ khoá sinh ra nó (giải mã lại được luồng), và nó lấy từ đâu."""
    chi_phi: float
    khoa: tuple
    nguon: str               # "bảng tính sẵn", "khoá trung tính" hoặc "lượt chạy này"


def van_tay(mang):
    """Mã nhận dạng nội dung mạng (cung cầu và mọi tuyến): hai mạng cùng tên mà khác tuyến bị cắt vẫn khác mã."""
    return hashlib.sha1(repr((sorted(mang.cung_cau.items()), mang.canh)).encode()).hexdigest()[:16]


@lru_cache(maxsize=1)
def doc_bang():
    """Bảng van_tay -> {ten, chi_phi, khoa}; rỗng nếu chưa tạo bảng."""
    return json.loads(TEP_BANG.read_text(encoding="utf-8")) if TEP_BANG.exists() else {}


def moc_ban_dau(mang):
    """Mốc trước khi chạy: rẻ hơn giữa bảng tính sẵn và lời giải của bộ khoá trung tính."""
    from .giai_ma import tuyen_tinh_hoa
    b = doc_bang().get(van_tay(mang))
    ung = [Moc(b["chi_phi"], tuple(b["khoa"]), "bảng tính sẵn")] if b else []       # bằng nhau thì ghi nguồn là bảng
    ung.append(Moc(tuyen_tinh_hoa(mang)[0], (0.5,) * mang.D, "khoá trung tính"))
    return min(ung, key=lambda m: m.chi_phi)


def moc_tot_hon(moc, cac_muc_tieu):
    """Mốc mới: rẻ nhất giữa mốc cũ và lời giải tốt nhất của các lần chạy (MucTieu) đưa vào."""
    tot = min((mt for mt in cac_muc_tieu if mt.khoa_tot), key=lambda mt: mt.tot_nhat, default=None)
    return Moc(tot.tot_nhat, tuple(tot.khoa_tot), "lượt chạy này") if tot and tot.tot_nhat < moc.chi_phi else moc


def lech(chi_phi, moc):
    """Độ lệch (%) của một chi phí so với mốc."""
    return 100 * (chi_phi - moc.chi_phi) / moc.chi_phi
