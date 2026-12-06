
from app import db


class Xe(db.Model):
    __tablename__ = "xe"

    ma_xe = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_chu_xe = db.Column(
        db.Integer,
        db.ForeignKey("nguoi_dung.ma_nguoi_dung"),
        nullable=False
    )

    ma_loai_xe = db.Column(
        db.Integer,
        db.ForeignKey("loai_xe.ma_loai_xe"),
        nullable=False
    )

    ten_xe = db.Column(
        db.String(150),
        nullable=False
    )

    hang_xe = db.Column(db.String(100))
    so_cho = db.Column(db.Integer)
    nhien_lieu = db.Column(db.String(50))

    gia_thue_ngay = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    dia_diem = db.Column(db.String(255))

    trang_thai = db.Column(
        db.String(50),
        nullable=False,
        default="DANG_HOAT_DONG",
        server_default="DANG_HOAT_DONG"
    )

    diem_danh_gia = db.Column(
        db.Numeric(3, 2),
        nullable=False,
        default=0,
        server_default="0"
    )

    so_luot_thue = db.Column(
        db.Integer,
        nullable=False,
        default=0,
        server_default="0"
    )

    __table_args__ = (
        db.CheckConstraint(
            "gia_thue_ngay >= 0",
            name="chk_xe_gia"
        ),
        db.CheckConstraint(
            "so_cho IS NULL OR so_cho > 0",
            name="chk_xe_so_cho"
        ),
        db.CheckConstraint(
            "diem_danh_gia BETWEEN 0 AND 5",
            name="chk_xe_danh_gia"
        ),
        db.CheckConstraint(
            "so_luot_thue >= 0",
            name="chk_xe_luot_thue"
        ),
        db.CheckConstraint(
            "trang_thai IN ('DANG_HOAT_DONG', 'NGUNG_HOAT_DONG')",
            name="chk_xe_trang_thai"
        ),
        db.Index("idx_xe_dia_diem", "dia_diem"),
        db.Index("idx_xe_trang_thai", "trang_thai"),
        db.Index("idx_xe_gia_thue", "gia_thue_ngay"),
        db.Index("idx_xe_loai", "ma_loai_xe"),
        db.Index("idx_xe_chu_xe", "ma_chu_xe"),
    )
