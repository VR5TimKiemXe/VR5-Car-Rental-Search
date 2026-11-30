
from app import db


class HinhAnhXe(db.Model):
    __tablename__ = "hinh_anh_xe"

    ma_hinh_anh = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("xe.ma_xe"),
        nullable=False
    )

    duong_dan_anh = db.Column(
        db.String(500),
        nullable=False
    )

    la_anh_chinh = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        server_default="0"
    )

    __table_args__ = (
        db.Index(
            "idx_hinh_anh_xe",
            "ma_xe"
        ),
    )
