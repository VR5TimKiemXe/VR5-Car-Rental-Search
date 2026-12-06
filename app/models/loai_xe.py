
from app import db


class LoaiXe(db.Model):
    __tablename__ = "loai_xe"

    ma_loai_xe = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ten_loai_xe = db.Column(
        db.String(100),
        nullable=False,
        unique=True
    )

    mo_ta = db.Column(
        db.String(500),
        nullable=True
    )
