"""Mở ứng dụng:  python -m ung_dung   (chạy từ thư mục DoAn_NetworkFlow)"""
import sys

from PySide6.QtCore import QLocale
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QApplication

from . import kieu
from .cua_so import CuaSo


def main():
    """Đặt ngôn ngữ, tỉ lệ chữ theo màn hình đang có chuột, bảng kiểu, rồi mở cửa sổ chính."""
    QLocale.setDefault(QLocale(QLocale.Language.Vietnamese, QLocale.Country.Vietnam))   # ô số dùng dấu phẩy thập phân
    app = QApplication(sys.argv)
    man_hinh = app.screenAt(QCursor.pos()) or app.primaryScreen()       # mở trên màn hình đang có chuột
    kieu.dat_ti_le(man_hinh.availableGeometry().height())
    app.setFont(kieu.phong(10))
    app.setStyleSheet(kieu.qss())
    cua_so = CuaSo()
    cua_so.setGeometry(man_hinh.availableGeometry())
    cua_so.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
