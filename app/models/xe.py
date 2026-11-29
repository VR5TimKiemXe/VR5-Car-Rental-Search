
from app import db


class Xe(db.Model):
    __tablename__ = "XE"

    ma_xe = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_chu_xe = db.Column(
        db.Integer,
        db.ForeignKey("NGUOI_DUNG.ma_nguoi_dung"),
        nullable=False
    )

    ma_loai_xe = db.Column(
        db.Integer,
        db.ForeignKey("LOAI_XE.ma_loai_xe"),
        nullable=False
    )

    ten_xe = db.Column(db.String(150), nullable=False)
    hang_xe = db.Column(db.String(100))
    so_cho = db.Column(db.Integer)
    nhien_lieu = db.Column(db.String(50))

    gia_thue_ngay = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    dia_diem = db.Column(db.String(255))

    trang_thai = db.Column(
        db.String(50),
        nullable=False,
        default="DANG_HOAT_DONG"
    )

    diem_danh_gia = db.Column(
        db.Numeric(3, 2),
        nullable=False,
        default=0
    )

    so_luot_thue = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )
