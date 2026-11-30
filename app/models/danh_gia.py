
from app import db


class DanhGia(db.Model):
    __tablename__ = "DANH_GIA"

    ma_danh_gia = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("XE.ma_xe"),
        nullable=False
    )

    ma_khach_hang = db.Column(
        db.Integer,
        db.ForeignKey("NGUOI_DUNG.ma_nguoi_dung"),
        nullable=False
    )

    so_sao = db.Column(
        db.Integer,
        nullable=False
    )

    noi_dung = db.Column(
        db.Text,
        nullable=True
    )

    ngay_danh_gia = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )
