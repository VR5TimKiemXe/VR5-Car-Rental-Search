
from app import db


class XeTienIch(db.Model):
    __tablename__ = "XE_TIEN_ICH"

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("XE.ma_xe"),
        primary_key=True,
        nullable=False
    )

    ma_tien_ich = db.Column(
        db.Integer,
        db.ForeignKey("TIEN_ICH.ma_tien_ich"),
        primary_key=True,
        nullable=False
    )
