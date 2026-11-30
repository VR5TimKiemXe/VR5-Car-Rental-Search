
from app import db


class BaoTriXe(db.Model):
    __tablename__ = "bao_tri_xe"

    ma_bao_tri = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("xe.ma_xe"),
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

    
    __table_args__ = (
        db.CheckConstraint(
            "ngay_ket_thuc IS NULL OR ngay_ket_thuc >= ngay_bat_dau",
            name="chk_bao_tri_ngay"
        ),

        db.Index(
            "idx_bao_tri_xe_kiem_tra",
            "ma_xe",
            "ngay_bat_dau",
            "ngay_ket_thuc"
        ),
    )


