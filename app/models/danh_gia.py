
from app import db


class DanhGia(db.Model):
    __tablename__ = "danh_gia"

    ma_danh_gia = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("xe.ma_xe"),
        nullable=False
    )

    ma_khach_hang = db.Column(
        db.Integer,
        db.ForeignKey("nguoi_dung.ma_nguoi_dung"),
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

   
    __table_args__ = (
        db.CheckConstraint(
            "so_sao BETWEEN 1 AND 5",
            name="chk_danh_gia_so_sao"
        ),

        db.Index(
            "fk_danh_gia_khach_hang",
            "ma_khach_hang"
        ),

        db.Index(
            "idx_danh_gia_xe",
            "ma_xe"
        ),
    )
