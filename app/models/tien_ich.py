
from app import db


class TienIch(db.Model):
    __tablename__ = "TIEN_ICH"

    ma_tien_ich = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ten_tien_ich = db.Column(
        db.String(100),
        nullable=False,
        unique=True
    )
