
from app import db


class XeRepository:

    # 1. Lấy danh sách xe đang hoạt động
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
                l.ten_loai_xe,
                (
                    SELECT ha.duong_dan_anh
                    FROM hinh_anh_xe ha
                    WHERE ha.ma_xe = x.ma_xe
                    ORDER BY ha.la_anh_chinh DESC, ha.ma_hinh_anh ASC
                    LIMIT 1
                ) AS anh_chinh
            FROM xe x
            JOIN loai_xe l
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
                dia_diem, dia_diem
            )

            sql += """
                AND LOWER(TRIM(x.dia_diem))
                    = LOWER(TRIM(:dia_diem))
            """

            params["dia_diem"] = dia_diem_db

        result = db.session.execute(
            db.text(sql), params
        )

        return [
            dict(row)
            for row in result.mappings().all()
        ]

    # 2. Kiểm tra xe có đơn đặt trùng lịch không
    @staticmethod
    def has_overlapping_booking(
        ma_xe, ngay_nhan, ngay_tra
    ):

        sql = """
            SELECT COUNT(*)
            FROM don_dat_xe
            WHERE ma_xe = :ma_xe
              AND trang_thai_don IN (
                  'CHO_XAC_NHAN',
                  'DA_XAC_NHAN',
                  'DANG_THUE'
              )
              AND ngay_nhan <= :ngay_tra
              AND ngay_tra >= :ngay_nhan
        """

        count = db.session.execute(
            db.text(sql),
            {
                "ma_xe": ma_xe,
                "ngay_nhan": ngay_nhan,
                "ngay_tra": ngay_tra
            }
        ).scalar()

        return count > 0

    # 3. Kiểm tra xe có lịch bảo trì trùng không
    @staticmethod
    def has_overlapping_maintenance(
        ma_xe, ngay_nhan, ngay_tra
    ):

        sql = """
            SELECT COUNT(*)
            FROM bao_tri_xe
            WHERE ma_xe = :ma_xe
              AND ngay_bat_dau <= :ngay_tra
              AND (
                  ngay_ket_thuc IS NULL
                  OR ngay_ket_thuc >= :ngay_nhan
              )
        """

        count = db.session.execute(
            db.text(sql),
            {
                "ma_xe": ma_xe,
                "ngay_nhan": ngay_nhan,
                "ngay_tra": ngay_tra
            }
        ).scalar()

        return count > 0

    # 4. Lấy đơn giá thuê theo mã xe - F03
    @staticmethod
    def get_daily_price(ma_xe):
        """Lấy đơn giá thuê theo mã xe."""

        sql = """
            SELECT gia_thue_ngay
            FROM xe
            WHERE ma_xe = :ma_xe
        """

        result = db.session.execute(
            db.text(sql),
            {"ma_xe": ma_xe}
        )

        return result.scalar()
