
from datetime import datetime, date

from app.repositories.xe_repository import XeRepository
from app.services.availability_service import AvailabilityService


class SearchService:

    @staticmethod
    def search_vehicles(ngay_nhan, ngay_tra, dia_diem):

        # 1. Kiểm tra địa điểm
        if not dia_diem:
            raise ValueError(
                "Vui lòng chọn địa điểm nhận xe"
            )

        dia_diem_hop_le = [
            "Đà Nẵng",
            "Huế",
            "Hội An",
            "Quảng Nam"
        ]

        if dia_diem not in dia_diem_hop_le:
            raise ValueError(
                "Địa điểm nhận xe không hợp lệ"
            )

        # 2. Kiểm tra dữ liệu ngày
        if not ngay_nhan or not ngay_tra:
            raise ValueError(
                "Vui lòng chọn ngày nhận và ngày trả xe"
            )

        # 3. Kiểm tra định dạng ngày
        try:
            ngay_nhan_obj = datetime.strptime(
                ngay_nhan, "%Y-%m-%d"
            ).date()

            ngay_tra_obj = datetime.strptime(
                ngay_tra, "%Y-%m-%d"
            ).date()

        except ValueError:
            raise ValueError(
                "Ngày phải có định dạng YYYY-MM-DD"
            )

        # 4. Không cho phép chọn ngày nhận trong quá khứ
        hom_nay = date.today()

        if ngay_nhan_obj < hom_nay:
            raise ValueError(
                "Ngày nhận xe không được nhỏ hơn ngày hiện tại"
            )

        # 5. Ngày trả phải lớn hơn hoặc bằng ngày nhận
        if ngay_tra_obj < ngay_nhan_obj:
            raise ValueError(
                "Ngày trả phải lớn hơn hoặc bằng ngày nhận"
            )

        # 6. Tính số ngày thuê
        so_ngay_thue = max(
            1,
            (ngay_tra_obj - ngay_nhan_obj).days
        )

        # 7. Lấy xe đang hoạt động tại địa điểm đã chọn
        all_vehicles = XeRepository.get_all_active_vehicles(
            dia_diem
        )

        # 8. Kiểm tra khả dụng của từng xe
        available_vehicles = []

        for vehicle in all_vehicles:

            is_available = AvailabilityService.is_vehicle_available(
                vehicle["ma_xe"],
                ngay_nhan_obj,
                ngay_tra_obj
            )

            if is_available:
                available_vehicles.append(vehicle)

        # 9. Trả kết quả tìm kiếm
        return {
            "total": len(available_vehicles),

            "criteria": {
                "dia_diem": dia_diem,
                "ngay_nhan": ngay_nhan,
                "ngay_tra": ngay_tra,
                "so_ngay_thue": so_ngay_thue
            },

            "data": available_vehicles
        }
