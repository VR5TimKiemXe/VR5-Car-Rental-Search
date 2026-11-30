
from app import db
from datetime import datetime


class AvailabilityService:

    @staticmethod
    def is_vehicle_available(ma_xe, ngay_nhan, ngay_tra):

        # 1. Chuyển chuỗi ngày thành datetime.date
        try:
            if isinstance(ngay_nhan, str):
                ngay_nhan = datetime.strptime(
                    ngay_nhan, "%Y-%m-%d"
                ).date()

            if isinstance(ngay_tra, str):
                ngay_tra = datetime.strptime(
                    ngay_tra, "%Y-%m-%d"
                ).date()

        except ValueError:
            raise ValueError("Ngay phai co dinh dang YYYY-MM-DD")

        # 2. Kiểm tra ngày nhận và ngày trả
        # Cho phép nhận và trả xe cùng ngày
        if ngay_tra < ngay_nhan:
            raise ValueError(
                "Ngay tra phai lon hon hoac bang ngay nhan"
            )

        # 3. Kiểm tra đơn đặt xe bị trùng lịch
        sql_don_dat = """
            SELECT COUNT(*)
            FROM DON_DAT_XE
            WHERE
                ma_xe = :ma_xe

                AND trang_thai_don IN (
                    'CHO_XAC_NHAN',
                    'DA_XAC_NHAN',
                    'DANG_THUE'
                )

                AND ngay_nhan <= :ngay_tra
                AND ngay_tra >= :ngay_nhan
        """

        so_don_trung = db.session.execute(
            db.text(sql_don_dat),
            {
                "ma_xe": ma_xe,
                "ngay_nhan": ngay_nhan,
                "ngay_tra": ngay_tra
            }
        ).scalar()

        if so_don_trung > 0:
            return False

        # 4. Kiểm tra lịch bảo trì xe
        sql_bao_tri = """
            SELECT COUNT(*)
            FROM BAO_TRI_XE
            WHERE
                ma_xe = :ma_xe

                AND ngay_bat_dau <= :ngay_tra

                AND (
                    ngay_ket_thuc IS NULL
                    OR ngay_ket_thuc >= :ngay_nhan
                )
        """

        so_lich_bao_tri = db.session.execute(
            db.text(sql_bao_tri),
            {
                "ma_xe": ma_xe,
                "ngay_nhan": ngay_nhan,
                "ngay_tra": ngay_tra
            }
        ).scalar()

        if so_lich_bao_tri > 0:
            return False

        # 5. Xe không có đơn đặt trùng và không bảo trì
        return True
