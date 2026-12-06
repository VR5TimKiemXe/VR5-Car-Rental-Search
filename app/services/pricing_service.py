from datetime import datetime, date
from decimal import Decimal, InvalidOperation


class PricingService:
    """Xử lý nghiệp vụ tính chi phí thuê xe - F03."""

    @staticmethod
    def validate_dates(ngay_nhan, ngay_tra):
        """Kiểm tra tính hợp lệ của ngày thuê xe."""

        if not ngay_nhan or not ngay_tra:
            raise ValueError(
                "Vui lòng chọn ngày nhận và ngày trả xe"
            )

        try:
            ngay_nhan_obj = datetime.strptime(
                ngay_nhan, "%Y-%m-%d"
            ).date()

            ngay_tra_obj = datetime.strptime(
                ngay_tra, "%Y-%m-%d"
            ).date()

        except (ValueError, TypeError):
            raise ValueError(
                "Ngày phải có định dạng YYYY-MM-DD"
            )

        if ngay_nhan_obj < date.today():
            raise ValueError(
                "Ngày nhận xe không được nhỏ hơn ngày hiện tại"
            )

        if ngay_tra_obj < ngay_nhan_obj:
            raise ValueError(
                "Ngày trả phải lớn hơn hoặc bằng ngày nhận"
            )

        return ngay_nhan_obj, ngay_tra_obj

    @staticmethod
    def calculate_rental_days(ngay_nhan, ngay_tra):
        """Tính số ngày thuê, tối thiểu là 1 ngày."""

        ngay_nhan_obj, ngay_tra_obj = (
            PricingService.validate_dates(
                ngay_nhan, ngay_tra
            )
        )

        so_ngay_thue = max(
            1, (ngay_tra_obj - ngay_nhan_obj).days
        )

        return so_ngay_thue

    @staticmethod
    def calculate_total_cost(so_ngay_thue, don_gia_ngay):
        """Tính tổng chi phí thuê xe."""

        if (
            type(so_ngay_thue) is not int
            or so_ngay_thue <= 0
        ):
            raise ValueError(
                "Số ngày thuê phải là số nguyên dương"
            )

        try:
            don_gia_ngay = Decimal(str(don_gia_ngay))

        except (InvalidOperation, ValueError, TypeError):
            raise ValueError(
                "Đơn giá thuê không hợp lệ"
            )

        if not don_gia_ngay.is_finite():
            raise ValueError(
                "Đơn giá thuê không hợp lệ"
            )

        if don_gia_ngay < 0:
            raise ValueError(
                "Đơn giá thuê không được nhỏ hơn 0"
            )

        tong_chi_phi = so_ngay_thue * don_gia_ngay

        return tong_chi_phi

    @staticmethod
    def calculate_pricing(ngay_nhan, ngay_tra, don_gia_ngay):
        """Trả về đầy đủ thông tin chi phí thuê xe."""

        so_ngay_thue = PricingService.calculate_rental_days(
            ngay_nhan, ngay_tra
        )

        tong_chi_phi = PricingService.calculate_total_cost(
            so_ngay_thue, don_gia_ngay
        )

        return {
            "so_ngay_thue": so_ngay_thue,
            "don_gia_ngay": Decimal(str(don_gia_ngay)),
            "tong_chi_phi": tong_chi_phi
        }
