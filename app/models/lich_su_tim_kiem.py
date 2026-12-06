
from app import db


class LichSuTimKiem(db.Model):
    __tablename__ = "lich_su_tim_kiem"

    ma_lich_su = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_nguoi_dung = db.Column(
        db.Integer,
        db.ForeignKey("nguoi_dung.ma_nguoi_dung"),
        nullable=False
    )

    tu_khoa = db.Column(db.String(255), nullable=True)
    dia_diem = db.Column(db.String(255), nullable=True)
    ngay_nhan = db.Column(db.Date, nullable=True)
    ngay_tra = db.Column(db.Date, nullable=True)
    tieu_chi_loc = db.Column(db.String(500), nullable=True)

    thoi_gian_tim = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    __table_args__ = (
        db.CheckConstraint(
            "ngay_nhan IS NULL OR ngay_tra IS NULL OR ngay_tra >= ngay_nhan",
            name="chk_lich_su_ngay"
        ),

        db.Index(
            "idx_lich_su_nguoi_dung",
            "ma_nguoi_dung",
            "thoi_gian_tim"
        ),
    )
