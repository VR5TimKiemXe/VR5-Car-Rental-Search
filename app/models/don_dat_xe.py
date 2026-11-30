
from app import db


class DonDatXe(db.Model):
    __tablename__ = "DON_DAT_XE"

    ma_don_dat = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    ma_khach_hang = db.Column(
        db.Integer,
        db.ForeignKey("NGUOI_DUNG.ma_nguoi_dung"),
        nullable=False
    )

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("XE.ma_xe"),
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
        default="CHO_XAC_NHAN"
    )

    ngay_tao = db.Column(
        db.DateTime,
        nullable=False,
        server_default=db.func.current_timestamp()
    )
