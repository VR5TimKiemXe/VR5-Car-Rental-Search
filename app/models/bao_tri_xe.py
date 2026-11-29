
from app import db


class BaoTriXe(db.Model):
    __tablename__ = "BAO_TRI_XE"

    ma_bao_tri = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("XE.ma_xe"),
        nullable=False
    )

    ngay_bat_dau = db.Column(
        db.Date,
        nullable=False
    )

    ngay_ket_thuc = db.Column(
        db.Date,
        nullable=True
    )

    ly_do_bao_tri = db.Column(
        db.String(500),
        nullable=True
    )
