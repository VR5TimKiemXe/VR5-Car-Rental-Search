
"""
filter_service.py - F02: Lọc và sắp xếp kết quả tìm kiếm (US03)
Phụ trách: Nguyễn Võ Khánh Linh

Service thuần nghiệp vụ, không phụ thuộc HTML/Flask:
    - Đọc và kiểm tra tiêu chí lọc từ request (parse_filters)
    - Lọc theo loại xe, hãng, số chỗ, nhiên liệu, tiện ích
    - Lọc theo điểm đánh giá tối thiểu (F03)
    - Sắp xếp theo đánh giá cho API
    - Tạo danh sách lựa chọn cho giao diện bộ lọc

Đầu vào là danh sách xe (list[dict]) đã được F01 kiểm tra khả dụng,
nên xe đã đặt hoặc đang bảo trì không xuất hiện lại sau khi lọc.
"""

import re
import unicodedata
from decimal import Decimal, InvalidOperation


# Các kiểu sắp xếp hợp lệ: mã -> nhãn hiển thị
SORT_OPTIONS = {
    "danh_gia_desc": "Đánh giá: cao đến thấp",
}

# Dữ liệu nhiên liệu trong seed không dấu -> nhãn hiển thị có dấu
FUEL_LABELS = {
    "xang": "Xăng",
    "dau": "Dầu",
    "dien": "Điện",
}


class FilterService:

    # =================================================================
    # TIỆN ÍCH CHUẨN HÓA
    # =================================================================

    @staticmethod
    def normalize_text(value):
        """Bỏ dấu, hạ chữ thường và gọn khoảng trắng."""
        if value is None:
            return ""

        text = unicodedata.normalize("NFD", str(value))
        text = "".join(
            c for c in text
            if unicodedata.category(c) != "Mn"
        )
        text = text.replace("đ", "d").replace("Đ", "D")

        return re.sub(r"\s+", " ", text).strip().lower()

    @staticmethod
    def _to_decimal(value, ten_truong):
        """Chuyển giá trị thành Decimal và kiểm tra tính hợp lệ."""
        try:
            number = Decimal(str(value).strip())
        except (InvalidOperation, ValueError, TypeError):
            raise ValueError(f"{ten_truong} phải là một số hợp lệ")

        if not number.is_finite():
            raise ValueError(f"{ten_truong} phải là một số hợp lệ")

        if number < 0:
            raise ValueError(f"{ten_truong} không được âm")

        return number

    # =================================================================
    # 1. ĐỌC VÀ KIỂM TRA TIÊU CHÍ LỌC TỪ REQUEST
    # =================================================================

    @staticmethod
    def parse_filters(args):
        """
        Chuyển query string (request.args hoặc dict)
        thành (filters, sort).

        Tiêu chí bỏ trống -> None.
        Raise ValueError nếu dữ liệu không hợp lệ.
        """

        def get(key):
            value = args.get(key)
            value = value.strip() if isinstance(value, str) else value
            return value if value not in ("", None) else None

        filters = {
            "loai_xe": get("loai_xe"),
            "hang_xe": get("hang_xe"),
            "so_cho": None,
            "nhien_lieu": get("nhien_lieu"),
            "diem_danh_gia_min": None,
            "tien_ich": [],
        }

        # Lọc theo số chỗ
        so_cho = get("so_cho")

        if so_cho is not None:
            try:
                filters["so_cho"] = int(so_cho)
            except (TypeError, ValueError):
                raise ValueError("Số chỗ phải là số nguyên")

            if filters["so_cho"] <= 0:
                raise ValueError("Số chỗ phải lớn hơn 0")

        # F03 - Lọc theo điểm đánh giá tối thiểu
        diem_danh_gia = get("diem_danh_gia_min")

        if diem_danh_gia is not None:
            filters["diem_danh_gia_min"] = FilterService._to_decimal(
                diem_danh_gia,
                "Điểm đánh giá"
            )

            if filters["diem_danh_gia_min"] > 5:
                raise ValueError("Điểm đánh giá không được lớn hơn 5")

        # Tiện ích: nhiều checkbox cùng tên "tien_ich"
        if hasattr(args, "getlist"):
            raw_amenities = args.getlist("tien_ich")
        else:
            raw_amenities = args.get("tien_ich") or []
            if isinstance(raw_amenities, (str, int)):
                raw_amenities = [raw_amenities]

        ids = []

        for raw in raw_amenities:
            if raw in ("", None):
                continue

            try:
                ids.append(int(raw))
            except (TypeError, ValueError):
                raise ValueError("Mã tiện ích không hợp lệ")

        filters["tien_ich"] = sorted(set(ids))

        # Kiểu sắp xếp
        sort = get("sort")

        if sort is not None and sort not in SORT_OPTIONS:
            raise ValueError("Kiểu sắp xếp không hợp lệ")

        FilterService.validate_filters(filters)

        return filters, sort or ""

    @staticmethod
    def validate_filters(filters):
        """Kiểm tra tính hợp lệ của các tiêu chí lọc."""

        # F03 - Kiểm tra điểm đánh giá từ 0 đến 5
        diem_min = filters.get("diem_danh_gia_min")

        if diem_min is not None:
            diem_min = FilterService._to_decimal(
                diem_min,
                "Điểm đánh giá"
            )

            if diem_min > 5:
                raise ValueError(
                    "Điểm đánh giá không được lớn hơn 5"
                )

    # =================================================================
    # 2. LỌC XE (KẾT HỢP AND)
    # =================================================================

    @staticmethod
    def apply_filters(vehicles, filters, amenity_map=None):
        """
        Giữ lại các xe thỏa mãn TẤT CẢ tiêu chí đã chọn.

        filters gồm:
            loai_xe
            hang_xe
            so_cho
            nhien_lieu
            diem_danh_gia_min
            tien_ich

        Khóa thiếu hoặc None nghĩa là bỏ qua tiêu chí đó.

        amenity_map:
            {ma_xe: set(ma_tien_ich)}

        Nếu không truyền amenity_map, service tự lấy từ Repository
        khi người dùng có chọn tiện ích.
        """

        filters = filters or {}

        FilterService.validate_filters(filters)

        norm = FilterService.normalize_text

        loai_xe = norm(filters.get("loai_xe")) or None
        hang_xe = norm(filters.get("hang_xe")) or None
        nhien_lieu = norm(filters.get("nhien_lieu")) or None

        so_cho = filters.get("so_cho")

        # F03 - Điểm đánh giá tối thiểu
        diem_danh_gia_min = filters.get("diem_danh_gia_min")

        diem_danh_gia_min = (
            None if diem_danh_gia_min is None
            else Decimal(str(diem_danh_gia_min))
        )

        tien_ich = set(filters.get("tien_ich") or [])

        # Chỉ truy vấn tiện ích khi người dùng có chọn tiện ích
        if tien_ich and amenity_map is None:
            amenity_map = FilterService.load_amenity_map(vehicles)

        result = []

        for xe in vehicles:

            # Lọc theo loại xe
            if loai_xe and norm(xe.get("ten_loai_xe")) != loai_xe:
                continue

            # Lọc theo hãng xe
            if hang_xe and norm(xe.get("hang_xe")) != hang_xe:
                continue

            # Lọc theo số chỗ
            if so_cho is not None and xe.get("so_cho") != int(so_cho):
                continue

            # Lọc theo nhiên liệu
            if nhien_lieu and norm(xe.get("nhien_lieu")) != nhien_lieu:
                continue

            # F03 - Lọc theo điểm đánh giá tối thiểu
            if diem_danh_gia_min is not None:
                diem = xe.get("diem_danh_gia")

                if diem is None:
                    continue

                try:
                    diem = Decimal(str(diem))
                except (InvalidOperation, ValueError, TypeError):
                    continue

                if not diem.is_finite() or diem < diem_danh_gia_min:
                    continue

            # OR: xe chỉ cần có ít nhất một tiện ích được chọn.
            if tien_ich and not tien_ich.intersection(
                amenity_map.get(xe.get("ma_xe"), set())
            ):
                continue

            result.append(xe)

        return result

    # =================================================================
    # 3. SẮP XẾP
    # =================================================================

    @staticmethod
    def sort_vehicles(vehicles, sort):
        """Trả về danh sách mới đã sắp xếp."""

        if not sort:
            return list(vehicles)

        if sort not in SORT_OPTIONS:
            raise ValueError("Kiểu sắp xếp không hợp lệ")

        def diem(xe):
            value = xe.get("diem_danh_gia")

            return (
                Decimal(str(value))
                if value is not None
                else Decimal(0)
            )

        def luot(xe):
            return xe.get("so_luot_thue") or 0

        # Đánh giá cao trước
        # Nếu bằng điểm: ưu tiên xe có nhiều lượt thuê hơn
        return sorted(
            vehicles,
            key=lambda x: (-diem(x), -luot(x))
        )

    # =================================================================
    # 4. LỌC + SẮP XẾP
    # =================================================================

    @staticmethod
    def filter_and_sort(
        vehicles,
        filters=None,
        sort="",
        amenity_map=None
    ):
        filtered = FilterService.apply_filters(
            vehicles,
            filters,
            amenity_map
        )

        return FilterService.sort_vehicles(filtered, sort)

    # =================================================================
    # 5. DỮ LIỆU CHO GIAO DIỆN BỘ LỌC
    # =================================================================

    @staticmethod
    def get_filter_options(vehicles, all_amenities=None):
        """Tạo các lựa chọn hiển thị trong filter_sidebar."""

        def uniq(key):
            return sorted({
                xe[key]
                for xe in vehicles
                if xe.get(key) not in (None, "")
            })

        # Luôn hiển thị các loại nhiên liệu được hỗ trợ, kể cả khi xe loại đó
        # không khả dụng trong kết quả tìm kiếm hiện tại.
        fuel_values = {
            FilterService.normalize_text(value): value
            for value in uniq("nhien_lieu")
        }
        for fuel_code in FUEL_LABELS:
            fuel_values.setdefault(fuel_code, fuel_code.capitalize())

        nhien_lieu = [
            {
                "value": value,
                "label": FUEL_LABELS.get(normalized, value),
            }
            for normalized, value in sorted(fuel_values.items())
        ]

        # Danh sách tiện ích
        if all_amenities is None:
            all_amenities = FilterService.load_all_amenities()

        return {
            "loai_xe": uniq("ten_loai_xe"),
            "hang_xe": uniq("hang_xe"),
            "so_cho": uniq("so_cho"),
            "nhien_lieu": nhien_lieu,
            "tien_ich": all_amenities,
        }

    # =================================================================
    # 6. TRUY CẬP DỮ LIỆU TIỆN ÍCH QUA REPOSITORY
    # =================================================================

    @staticmethod
    def load_amenity_map(vehicles):
        from app.repositories.filter_repository import FilterRepository

        return FilterRepository.get_amenities_by_vehicle_ids(
            [xe["ma_xe"] for xe in vehicles]
        )

    @staticmethod
    def load_all_amenities():
        from app.repositories.filter_repository import FilterRepository

        return FilterRepository.get_all_amenities()
