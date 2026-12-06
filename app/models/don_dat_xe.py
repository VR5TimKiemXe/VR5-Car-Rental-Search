
from app import db


class DonDatXe(db.Model):
    __tablename__ = "don_dat_xe"

    ma_don_dat = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_khach_hang = db.Column(
        db.Integer,
        db.ForeignKey("nguoi_dung.ma_nguoi_dung"),
        nullable=False
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("xe.ma_xe"),
        nullable=False
    )

    ngay_nhan = db.Column(db.Date, nullable=False)
    ngay_tra = db.Column(db.Date, nullable=False)
    so_ngay_thue = db.Column(db.Integer, nullable=False)

    don_gia_ngay = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    tong_chi_phi = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    trang_thai_don = db.Column(
        db.String(50),
        nullable=False,
        default="CHO_XAC_NHAN",
        server_default="CHO_XAC_NHAN"
    )

    ngay_tao = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )

    
    __table_args__ = (
        db.CheckConstraint(
            "ngay_tra >= ngay_nhan",
            name="chk_don_dat_ngay"
        ),
        db.CheckConstraint(
            "so_ngay_thue > 0",
            name="chk_don_dat_so_ngay"
        ),
        db.CheckConstraint(
            "don_gia_ngay >= 0 AND tong_chi_phi >= 0",
            name="chk_don_dat_gia"
        ),
        db.CheckConstraint(
            "trang_thai_don IN ('CHO_XAC_NHAN', 'DA_XAC_NHAN', "
            "'DANG_THUE', 'HOAN_THANH', 'DA_HUY', 'TU_CHOI')",
            name="chk_don_dat_trang_thai"
        ),

        db.Index(
            "idx_don_dat_xe_kiem_tra",
            "ma_xe",
            "trang_thai_don",
            "ngay_nhan",
            "ngay_tra"
        ),
        db.Index(
            "idx_don_dat_khach_hang",
            "ma_khach_hang"
        ),
    )
