"""Hộp "Mã nguồn": mã giả và mã Python thật của từng phần thuật toán.

Mã Python đọc thẳng từ luongmang/ và ung_dung/ bằng inspect, nên luôn khớp với code đang chạy.
"""
import inspect
import re

from PySide6.QtGui import QColor, QFont, QSyntaxHighlighter, QTextCharFormat
from PySide6.QtWidgets import QButtonGroup, QDialog, QHBoxLayout, QLabel, QPlainTextEdit, QVBoxLayout

from luongmang import MucTieu, csa, ga, giai_ma, lech, mann_whitney, moc_ban_dau, moc_tot_hon
from luongmang.giai_ma import luong_nho_nhat
from luongmang.thong_ke import hang

from . import kieu
from .chay_nen import ChayNen
from .manh import khoi, nhom_nut, nut, vach

PHAN = [
    ("GA: thuật toán di truyền", "luongmang/ga.py",
     "Một quần thể dãy khoá tiến hoá qua nhiều thế hệ: giữ cá thể tốt nhất, chọn cha mẹ bằng giải đấu, lai BLX-α, "
     "đột biến Gauss, dừng khi hết ngân sách chấm điểm.", """\
GA(muc_tieu, D, N = 60, p_lai = 0,9, α = 0,5, σ = 0,3, k = 2, p_db = 0,02)
  P ← N dãy khoá ngẫu nhiên trong [0, 1]^D; chấm điểm từng cá thể
  while còn ngân sách:
      P_mới ← [cá thể tốt nhất của P]            # tinh hoa
      while |P_mới| < N và còn ngân sách:
          cha ← giải_đấu(P, k);  mẹ ← giải_đấu(P, k)
          if U(0, 1) < p_lai:                    # lai BLX-α
              với mỗi gen d:
                  lo ← min(cha[d], mẹ[d]);  hi ← max(cha[d], mẹ[d])
                  con[d] ← U(lo − α·(hi − lo), hi + α·(hi − lo))
          else: con ← bản sao của cha
          với mỗi gen d:                         # đột biến Gauss
              if U(0, 1) < p_db: con[d] ← con[d] + N(0, σ)
          con ← kẹp(con, 0, 1); chấm điểm con; thêm vào P_mới
      P ← P_mới

giải_đấu(P, k): bốc ngẫu nhiên k cá thể, trả về con có chi phí thấp nhất""", [ga]),
    ("CSA: Crow Search Algorithm", "luongmang/csa.py",
     "Mỗi con quạ là một dãy khoá và nhớ chỗ giấu tốt nhất của nó. Mỗi lượt, quạ i bám theo một quạ k chọn ngẫu nhiên; "
     "với xác suất AP, quạ k phát hiện và quạ i bị dẫn tới chỗ ngẫu nhiên. Đúng thứ tự Algorithm 7 (Slowik, chương 8).", """\
CSA(muc_tieu, D, N = 60, AP = 0,2, fl = 1)
  C ← N vị trí ngẫu nhiên trong [0, 1]^D
  M ← C                           # mỗi quạ nhớ chỗ đang đậu
  chấm điểm mọi M[i]
  while còn ngân sách:
      for i = 1..N:               # cả bầy bay trước
          k ← chọn ngẫu nhiên đều một quạ trong 1..N
          if U(0, 1) ≥ AP:        # bám theo, công thức (8.3)
              r ← U(0, 1)
              C[i] ← C[i] + r·fl·(M[k] − C[i])
          else:                   # bị lừa, công thức (8.4)
              C[i] ← vị trí ngẫu nhiên trong [0, 1]^D
          C[i] ← kẹp(C[i], 0, 1)
      for i = 1..N:               # rồi mới chấm điểm
          if f(C[i]) < f(M[i]): M[i] ← C[i]   # cập nhật trí nhớ""", [csa]),
    ("Giải mã: dãy khoá → luồng hàng", "luongmang/giai_ma.py",
     "GA và CSA chỉ sinh ra dãy số trong [0, 1]. Bước giải mã đổi dãy đó thành kế hoạch chở hàng hợp lệ: khoá nhỏ làm "
     "tuyến rẻ đi, khoá lớn làm tuyến đắt lên, rồi chở hàng theo giá đã nắn. Bước này không tự tìm kiếm: cùng một dãy "
     "khoá luôn cho cùng một luồng.", """\
giai_ma(mang, khoa):
  với mỗi tuyến e: w_e ← round(1000 · (c_e + f_e/u_e) · (0,25 + 1,5 · khoa_e))
  x ← luong_nho_nhat(cung_cau, các tuyến với chi phí w)
  chi phí thật ← Σ c_e·x_e + Σ f_e·[x_e > 0]
  return chi phí thật, x

luong_nho_nhat(cung_cau, tuyến):          # đường ngắn nhất liên tiếp
  thêm nguồn S → mọi nhà máy, mọi cửa hàng → đích T
  mỗi tuyến u → v có cạnh ngược v → u (sức chứa 0, chi phí −w)
  π ← 0                                   # thế vị
  while còn hàng phải chở:
      Dijkstra từ S với chi phí w(u, v) + π(u) − π(v) ≥ 0
      if không tới được T: báo lỗi "không chở đủ hàng"
      π(v) ← π(v) + min(dist(v), dist(T))
      đẩy lượng hàng lớn nhất mà đường S → T rẻ nhất còn chở được
  return lượng hàng trên từng tuyến""", [giai_ma, luong_nho_nhat]),
    ("Mục tiêu và ngân sách", "luongmang/giai_ma.py",
     "GA và CSA gọi cùng một hàm mục tiêu. Hàm đếm số lần chấm điểm, nên hai thuật toán dừng ở đúng cùng ngân sách, và "
     "ghi lại lịch sử để vẽ đường hội tụ và phát lại luồng hàng.", """\
MucTieu(mang, ngan_sach): so_lan ← 0, tot_nhat ← ∞

muc_tieu(khoa):
  diem ← giai_ma(mang, khoa).chi_phi
  so_lan ← so_lan + 1
  if diem < tot_nhat:
      tot_nhat ← diem; ghi lại (so_lan, diem, khoa)   # để phát lại
  lich_su.append(tot_nhat)                            # để vẽ hội tụ
  return diem

het ⇔ so_lan ≥ ngan_sach          # GA và CSA đều dừng khi het""", [MucTieu]),
    ("Mốc và độ lệch", "luongmang/tot_nhat.py",
     "Không có đáp án tối ưu đã chứng minh, nên kết quả được đo so với mốc: lời giải rẻ nhất mà chính GA và CSA từng tìm "
     "được trên mạng đó. Mốc chỉ là thước đo chung cho cả hai thuật toán, không phải thuật toán thứ ba.", """\
moc_ban_dau(mang):
  ứng viên ← [lời giải của bộ khoá trung tính (mọi khoá 0,5)]
  if mạng có trong bảng tot_nhat_da_biet.json:    # so bằng vân tay nội dung mạng
      thêm lời giải trong bảng (GA, CSA chạy 6 lần × 40.000 lần chấm điểm)
  return ứng viên rẻ nhất

moc_tot_hon(moc, các lần chạy):                   # trong lúc chạy
  tốt ← lần chạy có chi phí nhỏ nhất
  return tốt nếu tốt rẻ hơn moc, không thì moc

lech(chi_phi, moc) = 100 · (chi_phi − moc) / moc   # 0% là trúng mốc""", [moc_ban_dau, moc_tot_hon, lech]),
    ("Kiểm định GA – CSA", "luongmang/thong_ke.py",
     "Mann-Whitney U so chi phí cuối của các lần chạy GA với các lần chạy CSA, không cần giả định phân phối chuẩn. A12 là "
     "xác suất một lần chạy GA cho chi phí thấp hơn một lần chạy CSA.", """\
mann_whitney(a, b):
  h ← hạng chung của a ∪ b (bằng nhau thì lấy hạng trung bình)
  U ← tổng hạng của a − n_a(n_a + 1)/2
  σ² ← n_a·n_b/12 · ((n + 1) − Σ(t³ − t)/(n(n − 1)))   # hiệu chỉnh hạng bằng nhau
  z ← (U − n_a·n_b/2 ∓ 0,5) / σ                        # hiệu chỉnh liên tục
  p ← erfc(|z| / √2)                                   # hai phía
  A12 ← 1 − U/(n_a·n_b)
  return U, z, p, A12""", [mann_whitney, hang]),
    ("Chạy nền trong ứng dụng", "ung_dung/chay_nen.py",
     "Ứng dụng chạy GA và CSA ở một luồng phụ để cửa sổ không bị đứng. Luồng giao diện đọc kết quả mỗi 250 ms, tính mốc, "
     "độ lệch, kiểm định rồi vẽ lại.", """\
ChayNen(danh sách việc, ngân sách):         # luồng phụ
  for mỗi việc (thuật toán, mạng, tham số, hạt giống):
      mt ← MucTieu(mạng, ngân sách)
      chạy GA hoặc CSA(mt, D, Random(hạt giống), tham số)
      ket_qua.append(việc, mt, thời gian)

mỗi 250 ms (luồng giao diện, QTimer):
  mốc ← moc_tot_hon(mốc ban đầu, mọi lần chạy đã có)
  thong_ke(): độ lệch, trúng mốc, trung vị… theo từng nhóm
  kiem_dinh(): Mann-Whitney U cho từng mạng có đủ GA và CSA
  vẽ lại thẻ điểm, đường hội tụ, luồng hàng""", [ChayNen]),
]


class ToMau(QSyntaxHighlighter):
    """Tô màu đơn giản cho mã Python: từ khoá, chuỗi, chú thích."""
    QUY_TAC = [(r"\b(def|class|return|for|while|if|elif|else|in|not|and|or|import|from|lambda|with|as|try|except|raise|"
                r"None|True|False|continue|break|yield)\b", "#2b4bbf", True),
               (r"\"\"\"[^\"]*\"\"\"|\"[^\"\n]*\"|'[^'\n]*'", "#0c7a4f", False),
               (r"#[^\n]*", "#7a8499", False)]

    def highlightBlock(self, chu):
        """Tô một dòng."""
        for mau_dong, ma, dam in self.QUY_TAC:
            dd = QTextCharFormat()
            dd.setForeground(QColor(ma))
            if dam:
                dd.setFontWeight(QFont.Weight.DemiBold)
            for m in re.finditer(mau_dong, chu):
                self.setFormat(m.start(), m.end() - m.start(), dd)


def hop(cha):
    """Dựng hộp thoại Mã nguồn: danh sách phần bên trái; mã giả hoặc mã Python của phần đang chọn bên phải."""
    h = QDialog(cha)
    h.setWindowTitle("Mã nguồn")
    h.resize(int(cha.width() * 0.82), int(cha.height() * 0.86))
    lop = QVBoxLayout(h)
    lop.setContentsMargins(kieu.co(18), kieu.co(18), kieu.co(18), kieu.co(18))
    khung, l, dau = khoi("Mã nguồn")
    khung_che_do, che_do = nhom_nut(["Mã giả", "Mã Python"])
    che_do.button(0).setChecked(True)
    dau.insertWidget(1, khung_che_do)
    dau.insertSpacing(1, kieu.co(16))
    hang_ngang = QHBoxLayout()
    muc = QVBoxLayout()
    muc.setSpacing(kieu.co(2))
    muc.addWidget(QLabel("Phần", objectName="nhan_truong"))
    chon = QButtonGroup(h)
    for i, (ten, *_) in enumerate(PHAN):
        b = nut(ten, "muc_gt")
        b.setCheckable(True)
        chon.addButton(b, i)
        muc.addWidget(b)
    chon.button(0).setChecked(True)
    muc.addStretch()
    hang_ngang.addLayout(muc)
    hang_ngang.addWidget(vach())
    phai = QVBoxLayout()
    phai.setSpacing(kieu.co(8))
    tieu_de = QLabel(objectName="tieu_de_khoi")
    mo_ta = QLabel(objectName="ghi_chu", wordWrap=True)
    ma = QPlainTextEdit(readOnly=True)
    ma.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
    ma.setStyleSheet(f"QPlainTextEdit {{ font-family: Consolas, 'Courier New'; font-size: {10 * kieu.TL:.1f}pt; "
                     f"background: #f7f9fc; border: 1px solid #e3e8f0; border-radius: {kieu.co(8)}px; "
                     f"padding: {kieu.co(8)}px; }}")
    ToMau(ma.document())
    for w in (tieu_de, mo_ta):
        phai.addWidget(w)
    phai.addWidget(ma, 1)
    hang_ngang.addLayout(phai, 1)
    l.addLayout(hang_ngang, 1)
    lop.addWidget(khung)

    def ve():
        """Hiện phần đang chọn theo chế độ đang chọn."""
        ten, tep, giai_thich, ma_gia, doi_tuong = PHAN[chon.checkedId()]
        python = che_do.checkedId() == 1
        tieu_de.setText(f"{ten} · {tep}")
        mo_ta.setText(giai_thich + (" Đây là mã đang chạy, đọc thẳng từ tệp." if python else ""))
        ma.setPlainText("\n\n".join(inspect.getsource(o) for o in doi_tuong) if python else ma_gia)

    chon.idClicked.connect(lambda _: ve())
    che_do.idClicked.connect(lambda _: ve())
    ve()
    return h
