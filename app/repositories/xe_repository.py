
from app import db


class XeRepository:

    @staticmethod
    def get_all_active_vehicles(dia_diem=None):

        sql = """
            SELECT
                x.ma_xe,
                x.ten_xe,
                x.hang_xe,
                x.so_cho,
                x.nhien_lieu,
                x.gia_thue_ngay,
                x.dia_diem,
                x.diem_danh_gia,
                x.so_luot_thue,
                l.ten_loai_xe
            FROM XE x
            JOIN LOAI_XE l
                ON x.ma_loai_xe = l.ma_loai_xe
            WHERE x.trang_thai = 'DANG_HOAT_DONG'
        """

        params = {}

        if dia_diem:

            dia_diem_map = {
                "Đà Nẵng": "Da Nang",
                "Huế": "Hue",
                "Hội An": "Hoi An",
                "Quảng Nam": "Quang Nam"
            }

            dia_diem_db = dia_diem_map.get(
                dia_diem,
                dia_diem
            )

            sql += """
                AND LOWER(TRIM(x.dia_diem)) = LOWER(TRIM(:dia_diem))
            """

            params["dia_diem"] = dia_diem_db

        result = db.session.execute(
            db.text(sql),
            params
        )

        return [
            dict(row)
            for row in result.mappings().all()
        ]
