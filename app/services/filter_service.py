"""
filter_service.py - F02: Lọc và sắp xếp kết quả tìm kiếm (US03)
Phụ trách: Nguyễn Võ Khánh Linh

Service thuần nghiệp vụ, không phụ thuộc HTML/Flask:
    - Đọc và kiểm tra tiêu chí lọc từ request (parse_filters)
    - Lọc theo loại xe, hãng, số chỗ, khoảng giá, nhiên liệu, tiện ích (AND)
    - Sắp xếp theo giá tăng/giảm, đánh giá
    - Tạo danh sách lựa chọn cho giao diện bộ lọc (get_filter_options)

Đầu vào là danh sách xe (list[dict]) đã được F01 kiểm tra khả dụng, nên xe đã đặt /
đang bảo trì không bao giờ xuất hiện lại sau khi lọc.
"""
import re
import unicodedata
from decimal import Decimal, InvalidOperation

# Các kiểu sắp xếp hợp lệ: mã -> nhãn hiển thị
SORT_OPTIONS = {
    "gia_asc": "Giá thuê: thấp đến cao",
    "gia_desc": "Giá thuê: cao đến thấp",
    "danh_gia_desc": "Đánh giá: cao đến thấp",
}

# Dữ liệu nhiên liệu trong seed không dấu (Xang, Dau, Dien) -> nhãn hiển thị có dấu
FUEL_LABELS = {"xang": "Xăng", "dau": "Dầu", "dien": "Điện"}


class FilterService:

    # =================================================================
    # TIỆN ÍCH CHUẨN HÓA
    # =================================================================
    @staticmethod
    def normalize_text(value):
        """Bỏ dấu, hạ chữ thường, gọn khoảng trắng: 'Điện ' -> 'dien'.
        Giúp so khớp được cả dữ liệu có dấu lẫn không dấu."""
        if value is None:
            return ""
        text = unicodedata.normalize("NFD", str(value))
        text = "".join(c for c in text if unicodedata.category(c) != "Mn")
        text = text.replace("đ", "d").replace("Đ", "D")
        return re.sub(r"\s+", " ", text).strip().lower()

    @staticmethod
    def _to_decimal(value, ten_truong):
        try:
            number = Decimal(str(value).strip())
        except (InvalidOperation, ValueError):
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
        Chuyển query string (request.args hoặc dict) thành (filters, sort).
        Tiêu chí bỏ trống -> None (nghĩa là không lọc theo tiêu chí đó).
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
            "gia_min": None,
            "gia_max": None,
            "nhien_lieu": get("nhien_lieu"),
            "tien_ich": [],
        }

        so_cho = get("so_cho")
        if so_cho is not None:
            try:
                filters["so_cho"] = int(so_cho)
            except (TypeError, ValueError):
                raise ValueError("Số chỗ phải là số nguyên")
            if filters["so_cho"] <= 0:
                raise ValueError("Số chỗ phải lớn hơn 0")

        for key, ten in (("gia_min", "Giá tối thiểu"), ("gia_max", "Giá tối đa")):
            raw = get(key)
            if raw is not None:
                filters[key] = FilterService._to_decimal(raw, ten)

        # Tiện ích: nhiều checkbox cùng tên "tien_ich"
        if hasattr(args, "getlist"):
            raw_amenities = args.getlist("tien_ich")
        else:
            raw_amenities = args.get("tien_ich") or []
        ids = []
        for raw in raw_amenities:
            if raw in ("", None):
                continue
            try:
                ids.append(int(raw))
            except (TypeError, ValueError):
                raise ValueError("Mã tiện ích không hợp lệ")
        filters["tien_ich"] = sorted(set(ids))

        sort = get("sort")
        if sort is not None and sort not in SORT_OPTIONS:
            raise ValueError("Kiểu sắp xếp không hợp lệ")

        FilterService.validate_filters(filters)
        return filters, sort or ""

    @staticmethod
    def validate_filters(filters):
        gia_min, gia_max = filters.get("gia_min"), filters.get("gia_max")
        if gia_min is not None and gia_max is not None and gia_min > gia_max:
            raise ValueError("Giá tối thiểu không được lớn hơn giá tối đa")

    # =================================================================
    # 2. LỌC (kết hợp AND)
    # =================================================================
    @staticmethod
    def apply_filters(vehicles, filters, amenity_map=None):
        """
        Giữ lại các xe thỏa MỌI tiêu chí đã chọn.

        filters: dict gồm loai_xe, hang_xe, so_cho, gia_min, gia_max,
                 nhien_lieu, tien_ich (list mã tiện ích). Khóa thiếu/None = bỏ qua.
        amenity_map: {ma_xe: set(ma_tien_ich)}; chỉ cần khi lọc theo tiện ích.
                     Nếu không truyền, tự lấy từ Repository.
        """
        filters = filters or {}
        FilterService.validate_filters(filters)
        norm = FilterService.normalize_text

        loai_xe = norm(filters.get("loai_xe")) or None
        hang_xe = norm(filters.get("hang_xe")) or None
        nhien_lieu = norm(filters.get("nhien_lieu")) or None
        so_cho = filters.get("so_cho")
        gia_min = filters.get("gia_min")
        gia_max = filters.get("gia_max")
        gia_min = None if gia_min is None else Decimal(str(gia_min))
        gia_max = None if gia_max is None else Decimal(str(gia_max))
        tien_ich = set(filters.get("tien_ich") or [])

        if tien_ich and amenity_map is None:
            amenity_map = FilterService.load_amenity_map(vehicles)

        result = []
        for xe in vehicles:
            if loai_xe and norm(xe.get("ten_loai_xe")) != loai_xe:
                continue
            if hang_xe and norm(xe.get("hang_xe")) != hang_xe:
                continue
            if so_cho is not None and xe.get("so_cho") != int(so_cho):
                continue
            if nhien_lieu and norm(xe.get("nhien_lieu")) != nhien_lieu:
                continue

            gia = xe.get("gia_thue_ngay")
            if gia_min is not None or gia_max is not None:
                if gia is None:
                    continue
                gia = Decimal(str(gia))
                if gia_min is not None and gia < gia_min:   # biên dưới được giữ lại
                    continue
                if gia_max is not None and gia > gia_max:   # biên trên được giữ lại
                    continue

            if tien_ich and not tien_ich.issubset(amenity_map.get(xe.get("ma_xe"), set())):
                continue

            result.append(xe)
        return result

    # =================================================================
    # 3. SẮP XẾP
    # =================================================================
    @staticmethod
    def sort_vehicles(vehicles, sort):
        """Trả về danh sách mới đã sắp xếp. sort rỗng -> giữ nguyên thứ tự."""
        if not sort:
            return list(vehicles)
        if sort not in SORT_OPTIONS:
            raise ValueError("Kiểu sắp xếp không hợp lệ")

        def gia(xe):
            value = xe.get("gia_thue_ngay")
            return Decimal(str(value)) if value is not None else Decimal("Infinity")

        def diem(xe):
            value = xe.get("diem_danh_gia")
            return Decimal(str(value)) if value is not None else Decimal(0)

        def luot(xe):
            return xe.get("so_luot_thue") or 0

        if sort == "gia_asc":
            return sorted(vehicles, key=lambda x: (gia(x), -diem(x)))
        if sort == "gia_desc":
            return sorted(vehicles, key=lambda x: (-gia(x) if gia(x).is_finite() else Decimal(0), -diem(x)))
        # danh_gia_desc: điểm cao trước; bằng điểm thì nhiều lượt thuê hơn, rồi giá thấp hơn
        return sorted(vehicles, key=lambda x: (-diem(x), -luot(x), gia(x)))

    # =================================================================
    # 4. LỌC + SẮP XẾP
    # =================================================================
    @staticmethod
    def filter_and_sort(vehicles, filters=None, sort="", amenity_map=None):
        filtered = FilterService.apply_filters(vehicles, filters, amenity_map)
        return FilterService.sort_vehicles(filtered, sort)

    # =================================================================
    # 5. DỮ LIỆU CHO GIAO DIỆN BỘ LỌC
    # =================================================================
    @staticmethod
    def get_filter_options(vehicles, all_amenities=None):
        """Các lựa chọn hiển thị trong filter_sidebar, lấy từ danh sách xe khả dụng."""
        def uniq(key):
            return sorted({xe[key] for xe in vehicles if xe.get(key) not in (None, "")})

        nhien_lieu = [
            {"value": f, "label": FUEL_LABELS.get(FilterService.normalize_text(f), f)}
            for f in uniq("nhien_lieu")
        ]
        gia = [Decimal(str(xe["gia_thue_ngay"])) for xe in vehicles if xe.get("gia_thue_ngay") is not None]

        if all_amenities is None:
            all_amenities = FilterService.load_all_amenities()

        return {
            "loai_xe": uniq("ten_loai_xe"),
            "hang_xe": uniq("hang_xe"),
            "so_cho": uniq("so_cho"),
            "nhien_lieu": nhien_lieu,
            "tien_ich": all_amenities,
            "gia_min": min(gia) if gia else None,
            "gia_max": max(gia) if gia else None,
            "sort": [{"value": k, "label": v} for k, v in SORT_OPTIONS.items()],
        }

    # =================================================================
    # 6. TRUY CẬP DỮ LIỆU TIỆN ÍCH (qua Repository, import muộn để Service
    #    vẫn kiểm thử được khi không có database)
    # =================================================================
    @staticmethod
    def load_amenity_map(vehicles):
        from app.repositories.filter_repository import FilterRepository
        return FilterRepository.get_amenities_by_vehicle_ids([xe["ma_xe"] for xe in vehicles])

    @staticmethod
    def load_all_amenities():
        from app.repositories.filter_repository import FilterRepository
        return FilterRepository.get_all_amenities()
