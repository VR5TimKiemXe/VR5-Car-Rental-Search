
from app import db


class HinhAnhXe(db.Model):
    __tablename__ = "HINH_ANH_XE"

    ma_hinh_anh = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("XE.ma_xe"),
        nullable=False
    )

    duong_dan_anh = db.Column(
        db.String(500),
        nullable=False
    )

    la_anh_chinh = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )
