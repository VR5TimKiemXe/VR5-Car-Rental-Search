
from app import db


class NguoiDung(db.Model):
    __tablename__ = "nguoi_dung"

    ma_nguoi_dung = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ho_ten = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        nullable=False,
        unique=True
    )

    so_dien_thoai = db.Column(
        db.String(20),
        nullable=True
    )

    vai_tro = db.Column(
        db.String(30),
        nullable=False,
        default="KHACH_HANG",
        server_default="KHACH_HANG"
    )

    ngay_tao = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    __table_args__ = (
        db.CheckConstraint(
            "vai_tro IN ('KHACH_HANG', 'CHU_XE', 'QUAN_TRI')",
            name="chk_nguoi_dung_vai_tro"
        ),
    )
