"""
filter_repository.py - F02 (Linh): truy vấn dữ liệu tiện ích cho bộ lọc.
File mới, không chỉnh sửa xe_repository.py của F01.
"""
from app import db


class FilterRepository:

    @staticmethod
    def get_all_amenities():
        """Danh sách tất cả tiện ích: [{ma_tien_ich, ten_tien_ich}, ...]"""
        result = db.session.execute(
            db.text(
                "SELECT ma_tien_ich, ten_tien_ich "
                "FROM TIEN_ICH ORDER BY ten_tien_ich"
            )
        )
        return [dict(row) for row in result.mappings().all()]

    @staticmethod
    def get_amenities_by_vehicle_ids(ma_xe_list):
        """Trả về {ma_xe: set(ma_tien_ich)} cho các xe được truyền vào."""
        ma_xe_list = list(ma_xe_list or [])
        if not ma_xe_list:
            return {}

        stmt = db.text(
            "SELECT ma_xe, ma_tien_ich FROM XE_TIEN_ICH WHERE ma_xe IN :ids"
        ).bindparams(db.bindparam("ids", expanding=True))

        amenity_map = {}
        for row in db.session.execute(stmt, {"ids": ma_xe_list}).mappings().all():
            amenity_map.setdefault(row["ma_xe"], set()).add(row["ma_tien_ich"])
        return amenity_map
