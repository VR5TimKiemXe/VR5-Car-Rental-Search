
from app.repositories.xe_repository import XeRepository
from app.services.availability_service import AvailabilityService
from app.services.pricing_service import PricingService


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

        # 2. Kiểm tra ngày thuê thông qua F03
        ngay_nhan_obj, ngay_tra_obj = (
            PricingService.validate_dates(
                ngay_nhan,
                ngay_tra
            )
        )

        # 3. Tính số ngày thuê thông qua F03
        so_ngay_thue = PricingService.calculate_rental_days(
            ngay_nhan,
            ngay_tra
        )

        # 4. Lấy xe đang hoạt động tại địa điểm đã chọn
        all_vehicles = XeRepository.get_all_active_vehicles(
            dia_diem
        )

        # 5. Kiểm tra khả dụng của từng xe
        available_vehicles = []

        for vehicle in all_vehicles:

            is_available = AvailabilityService.is_vehicle_available(
                vehicle["ma_xe"],
                ngay_nhan_obj,
                ngay_tra_obj
            )

            if is_available:
                available_vehicles.append(vehicle)

        # 6. Trả kết quả tìm kiếm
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
