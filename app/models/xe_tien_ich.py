
from app import db


class XeTienIch(db.Model):
    __tablename__ = "xe_tien_ich"

    ma_xe = db.Column(
        db.Integer,
        db.ForeignKey("xe.ma_xe"),
        primary_key=True,
        nullable=False
    )

    ma_tien_ich = db.Column(
        db.Integer,
        db.ForeignKey("tien_ich.ma_tien_ich"),
        primary_key=True,
        nullable=False
    )

    __table_args__ = (
        db.Index(
            "fk_xe_tien_ich_tien_ich",
            "ma_tien_ich"
        ),
    )
