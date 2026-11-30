
from datetime import datetime
from app.repositories.xe_repository import XeRepository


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
            raise ValueError(
                "Ngay phai co dinh dang YYYY-MM-DD"
            )

        # 2. Cho phép nhận và trả xe cùng ngày
        if ngay_tra < ngay_nhan:
            raise ValueError(
                "Ngay tra phai lon hon hoac bang ngay nhan"
            )

        # 3. Kiểm tra đơn đặt xe trùng lịch
        if XeRepository.has_overlapping_booking(
            ma_xe, ngay_nhan, ngay_tra
        ):
            return False

        # 4. Kiểm tra lịch bảo trì trùng lịch
        if XeRepository.has_overlapping_maintenance(
            ma_xe, ngay_nhan, ngay_tra
        ):
            return False

        # 5. Không trùng lịch thuê và bảo trì
        return True
