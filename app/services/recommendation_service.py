from datetime import date, datetime
from typing import Any, Dict, List, Optional

try:
    from app.common.base_service import BaseService
except ImportError:
    class BaseService:
        """Fallback nếu BaseService chung chưa được tạo."""
        pass


class RecommendationService(BaseService):
    """
    Service xử lý nghiệp vụ F06: Xếp hạng và đề xuất xe cho thuê.
    """

    # Trọng số xếp hạng (tổng = 1.0)
    WEIGHT_RATING = 0.45        # Điểm đánh giá trung bình (0 - 5)
    WEIGHT_RENTAL_COUNT = 0.35  # Số lượt thuê
    WEIGHT_POPULARITY = 0.20    # Mức độ yêu thích (đánh giá cao + hợp sở thích)

    ACTIVE_STATUS = "DANG_HOAT_DONG"
    MAX_RATING = 5.0
    DEFAULT_LIMIT = 6

    BOOKED_STATUSES = {"CHO_XAC_NHAN", "DA_XAC_NHAN", "DANG_THUE"}

    def __init__(
        self,
        xe_repository: Any = None,
        danh_gia_repository: Any = None,
        lich_su_repository: Any = None,
    ) -> None:
        super().__init__()
        self.xe_repository = xe_repository
        self.danh_gia_repository = danh_gia_repository
        self.lich_su_repository = lich_su_repository

    def get_recommended_vehicles(
        self,
        vehicles: Optional[List[Any]] = None,
        dia_diem: Optional[str] = None,
        ma_loai_xe: Optional[int] = None,
        ma_nguoi_dung: Optional[int] = None,
        ngay_nhan: Optional[date] = None,
        ngay_tra: Optional[date] = None,
        exclude_vehicle_id: Optional[int] = None,
        limit: int = DEFAULT_LIMIT,
    ) -> List[Dict[str, Any]]:
        """
        Lấy danh sách xe đề xuất đã xếp hạng giảm dần theo điểm phù hợp.

        Args:
            vehicles: Danh sách đối tượng/dict xe (truyền trực tiếp khi test hoặc lọc từ F01/F02).
            dia_diem: Lọc ưu tiên/giới hạn theo địa điểm (VD: 'Da Nang', 'Hue').
            ma_loai_xe: Lọc theo loại xe (VD: Sedan, SUV).
            ma_nguoi_dung: ID khách hàng để cá nhân hóa theo lịch sử tìm kiếm & đánh giá.
            ngay_nhan: Ngày nhận xe dự kiến (để kiểm tra khả dụng nếu có).
            ngay_tra: Ngày trả xe dự kiến (để kiểm tra khả dụng nếu có).
            exclude_vehicle_id: Loại trừ 1 xe (dùng khi gợi ý "Xe tương tự" ở trang chi tiết F04).
            limit: Số lượng xe đề xuất tối đa trả về.

        Returns:
            Danh sách dict chứa thông tin xe kèm `recommendation_score` và `recommendation_reason`.
        """
        if limit <= 0:
            return []

        raw_vehicles = vehicles if vehicles is not None else self._fetch_all_vehicles()
        if not raw_vehicles:
            return []

        user_preferences = self._get_user_preferences(ma_nguoi_dung)

        # 1. Lọc các xe hợp lệ và khả dụng
        eligible_vehicles = []
        for item in raw_vehicles:
            v = self._normalize_vehicle(item)

            if v["trang_thai"] != self.ACTIVE_STATUS:
                continue

            if exclude_vehicle_id is not None and v["ma_xe"] == exclude_vehicle_id:
                continue

            if dia_diem and v["dia_diem"].strip().lower() != dia_diem.strip().lower():
                continue

            if ma_loai_xe is not None and v["ma_loai_xe"] != ma_loai_xe:
                continue

            if ngay_nhan and ngay_tra and not self._is_vehicle_available(v, ngay_nhan, ngay_tra):
                continue

            eligible_vehicles.append(v)

        if not eligible_vehicles:
            return []

        # 2. Tìm giá trị max lượt thuê và max lượt đánh giá tích cực để chuẩn hóa [0, 1]
        max_rentals = max((v["so_luot_thue"] for v in eligible_vehicles), default=0)
        positive_review_counts = {
            v["ma_xe"]: self._count_positive_reviews(v) for v in eligible_vehicles
        }
        max_positive_reviews = max(positive_review_counts.values(), default=0)

        # 3. Tính điểm xếp hạng cho từng xe
        ranked_list: List[Dict[str, Any]] = []
        for v in eligible_vehicles:
            score, reason = self._calculate_vehicle_score(
                vehicle=v,
                max_rentals=max_rentals,
                positive_reviews=positive_review_counts.get(v["ma_xe"], 0),
                max_positive_reviews=max_positive_reviews,
                user_preferences=user_preferences,
            )
            vehicle_result = dict(v)
            vehicle_result["recommendation_score"] = round(score, 2)
            vehicle_result["recommendation_reason"] = reason
            ranked_list.append(vehicle_result)

        # 4. Sắp xếp giảm dần theo điểm đề xuất -> điểm đánh giá -> số lượt thuê
        ranked_list.sort(
            key=lambda x: (
                x["recommendation_score"],
                x["diem_danh_gia"],
                x["so_luot_thue"],
            ),
            reverse=True,
        )

        return ranked_list[:limit]

    def get_similar_vehicles(
        self,
        target_vehicle: Any,
        vehicles: Optional[List[Any]] = None,
        limit: int = 4,
    ) -> List[Dict[str, Any]]:
        """
        Đề xuất các xe tương tự (cùng địa điểm hoặc cùng loại xe) cho trang chi tiết F04.
        """
        target = self._normalize_vehicle(target_vehicle)
        similar = self.get_recommended_vehicles(
            vehicles=vehicles,
            dia_diem=target.get("dia_diem"),
            ma_loai_xe=target.get("ma_loai_xe"),
            exclude_vehicle_id=target.get("ma_xe"),
            limit=limit,
        )

        # Nếu cùng loại xe tại địa điểm đó chưa đủ số lượng, mở rộng cùng địa điểm
        if len(similar) < limit:
            existing_ids = {item["ma_xe"] for item in similar}
            existing_ids.add(target.get("ma_xe"))

            more = self.get_recommended_vehicles(
                vehicles=vehicles,
                dia_diem=target.get("dia_diem"),
                exclude_vehicle_id=target.get("ma_xe"),
                limit=limit + len(existing_ids),
            )
            for item in more:
                if item["ma_xe"] not in existing_ids:
                    similar.append(item)
                    existing_ids.add(item["ma_xe"])
                if len(similar) >= limit:
                    break

        return similar[:limit]

    def _calculate_vehicle_score(
        self,
        vehicle: Dict[str, Any],
        max_rentals: int,
        positive_reviews: int,
        max_positive_reviews: int,
        user_preferences: Dict[str, Any],
    ) -> tuple[float, str]:
        """
        Tính điểm đề xuất trên thang 100 và nhãn lý do đề xuất nổi bật.
        """
        rating = float(vehicle.get("diem_danh_gia") or 0.0)
        rentals = int(vehicle.get("so_luot_thue") or 0)

        # Chuẩn hóa điểm đánh giá [0, 1]
        rating_norm = min(max(rating / self.MAX_RATING, 0.0), 1.0)

        # Chuẩn hóa lượt thuê [0, 1]
        rental_norm = (rentals / max_rentals) if max_rentals > 0 else 0.0

        # Tính mức độ yêu thích [0, 1] từ đánh giá tích cực + mức độ khớp sở thích người dùng
        review_popularity_norm = (
            (positive_reviews / max_positive_reviews) if max_positive_reviews > 0 else 0.0
        )
        preference_bonus = self._calculate_preference_match(vehicle, user_preferences)

        if user_preferences.get("has_history"):
            popularity_norm = 0.5 * review_popularity_norm + 0.5 * preference_bonus
        else:
            popularity_norm = review_popularity_norm

        total_score = (
            self.WEIGHT_RATING * rating_norm
            + self.WEIGHT_RENTAL_COUNT * rental_norm
            + self.WEIGHT_POPULARITY * popularity_norm
        ) * 100.0

        reason = self._build_recommendation_reason(
            rating=rating,
            rentals=rentals,
            positive_reviews=positive_reviews,
            preference_bonus=preference_bonus,
        )
        return total_score, reason

    def _calculate_preference_match(
        self, vehicle: Dict[str, Any], user_preferences: Dict[str, Any]
    ) -> float:
        """
        Đo mức độ khớp giữa xe và lịch sử tìm kiếm gần đây của người dùng [0, 1].
        """
        if not user_preferences.get("has_history"):
            return 0.0

        match_score = 0.0
        preferred_locations = user_preferences.get("locations", set())
        preferred_keywords = user_preferences.get("keywords", set())

        vehicle_location = (vehicle.get("dia_diem") or "").strip().lower()
        if vehicle_location and vehicle_location in preferred_locations:
            match_score += 0.5

        searchable_text = " ".join(
            [
                str(vehicle.get("ten_xe") or ""),
                str(vehicle.get("hang_xe") or ""),
                str(vehicle.get("ten_loai_xe") or ""),
            ]
        ).lower()

        if any(kw in searchable_text for kw in preferred_keywords if kw):
            match_score += 0.5

        return min(match_score, 1.0)

    @staticmethod
    def _build_recommendation_reason(
        rating: float,
        rentals: int,
        positive_reviews: int,
        preference_bonus: float,
    ) -> str:
        """Sinh nhãn hiển thị ngắn gọn trên thẻ xe đề xuất."""
        if preference_bonus >= 0.5:
            return "Phù hợp tìm kiếm của bạn"
        if rating >= 4.8 and rentals >= 20:
            return "Được thuê nhiều & đánh giá cao"
        if rating >= 4.8:
            return "Đánh giá xuất sắc"
        if rentals >= 20:
            return "Xe phổ biến nhất"
        if positive_reviews > 0:
            return "Khách hàng yêu thích"
        return "Đề xuất cho bạn"

    def _fetch_all_vehicles(self) -> List[Any]:
        """Lấy danh sách xe thông qua XeRepository hoặc SQLAlchemy Model."""
        if self.xe_repository is not None:
            for method_name in ("get_all_active", "get_all", "find_all"):
                if hasattr(self.xe_repository, method_name):
                    return getattr(self.xe_repository, method_name)()

        try:
            from app.models.xe import Xe
            return Xe.query.filter_by(trang_thai=self.ACTIVE_STATUS).all()
        except Exception:
            return []

    def _count_positive_reviews(self, vehicle: Dict[str, Any]) -> int:
        """Đếm số lượt đánh giá >= 4 sao của xe."""
        if "so_danh_gia_tich_cuc" in vehicle and vehicle["so_danh_gia_tich_cuc"] is not None:
            return int(vehicle["so_danh_gia_tich_cuc"])

        reviews = vehicle.get("danh_gia") or []
        if reviews:
            count = 0
            for r in reviews:
                stars = r.get("so_sao") if isinstance(r, dict) else getattr(r, "so_sao", 0)
                if (stars or 0) >= 4:
                    count += 1
            return count

        if self.danh_gia_repository is not None:
            for method_name in ("get_by_xe", "find_by_vehicle_id"):
                if hasattr(self.danh_gia_repository, method_name):
                    repo_reviews = getattr(self.danh_gia_repository, method_name)(vehicle["ma_xe"])
                    return sum(
                        1
                        for r in (repo_reviews or [])
                        if (r.get("so_sao") if isinstance(r, dict) else getattr(r, "so_sao", 0)) >= 4
                    )

        return 0

    def _get_user_preferences(self, ma_nguoi_dung: Optional[int]) -> Dict[str, Any]:
        """Trích xuất địa điểm và từ khóa yêu thích từ LICH_SU_TIM_KIEM của người dùng."""
        if not ma_nguoi_dung:
            return {"has_history": False, "locations": set(), "keywords": set()}

        histories = []
        if self.lich_su_repository is not None:
            for method_name in ("get_by_user", "find_by_user_id", "get_recent_by_user"):
                if hasattr(self.lich_su_repository, method_name):
                    histories = getattr(self.lich_su_repository, method_name)(ma_nguoi_dung) or []
                    break
        else:
            try:
                from app.models.lich_su_tim_kiem import LichSuTimKiem
                histories = (
                    LichSuTimKiem.query.filter_by(ma_nguoi_dung=ma_nguoi_dung)
                    .order_by(LichSuTimKiem.thoi_gian_tim.desc())
                    .limit(10)
                    .all()
                )
            except Exception:
                histories = []

        locations = set()
        keywords = set()
        for h in histories:
            loc = h.get("dia_diem") if isinstance(h, dict) else getattr(h, "dia_diem", None)
            kw = h.get("tu_khoa") if isinstance(h, dict) else getattr(h, "tu_khoa", None)
            if loc:
                locations.add(str(loc).strip().lower())
            if kw:
                keywords.add(str(kw).strip().lower())

        return {
            "has_history": bool(locations or keywords),
            "locations": locations,
            "keywords": keywords,
        }

    def _is_vehicle_available(
        self, vehicle: Dict[str, Any], ngay_nhan: date, ngay_tra: date
    ) -> bool:
        """
        Kiểm tra xe có bị trùng đơn đặt (DON_DAT_XE) hoặc lịch bảo trì (BAO_TRI_XE) không.
        """
        if ngay_tra <= ngay_nhan:
            return False

        # Kiểm tra đơn đặt xe trùng lịch
        bookings = vehicle.get("don_dat_xe") or []
        for b in bookings:
            status = (
                b.get("trang_thai_don")
                if isinstance(b, dict)
                else getattr(b, "trang_thai_don", "")
            )
            if status not in self.BOOKED_STATUSES:
                continue
            b_start = self._to_date(
                b.get("ngay_nhan") if isinstance(b, dict) else getattr(b, "ngay_nhan", None)
            )
            b_end = self._to_date(
                b.get("ngay_tra") if isinstance(b, dict) else getattr(b, "ngay_tra", None)
            )
            if b_start and b_end and (ngay_nhan < b_end and ngay_tra > b_start):
                return False

        # Kiểm tra lịch bảo trì trùng lịch
        maintenances = vehicle.get("bao_tri_xe") or []
        for m in maintenances:
            m_start = self._to_date(
                m.get("ngay_bat_dau") if isinstance(m, dict) else getattr(m, "ngay_bat_dau", None)
            )
            m_end = self._to_date(
                m.get("ngay_ket_thuc") if isinstance(m, dict) else getattr(m, "ngay_ket_thuc", None)
            )
            if m_start:
                if m_end is None and ngay_tra >= m_start:
                    return False
                if m_end is not None and (ngay_nhan <= m_end and ngay_tra >= m_start):
                    return False

        return True

    @staticmethod
    def _to_date(value: Any) -> Optional[date]:
        if value is None:
            return None
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            return date.fromisoformat(value[:10])
        return None

    @staticmethod
    def _normalize_vehicle(item: Any) -> Dict[str, Any]:
        """Chuyển đổi SQLAlchemy Model hoặc dict thành dict thống nhất theo schema XE."""
        if isinstance(item, dict):
            return {
                "ma_xe": item.get("ma_xe"),
                "ma_chu_xe": item.get("ma_chu_xe"),
                "ma_loai_xe": item.get("ma_loai_xe"),
                "ten_xe": item.get("ten_xe", ""),
                "hang_xe": item.get("hang_xe", ""),
                "so_cho": item.get("so_cho"),
                "nhien_lieu": item.get("nhien_lieu", ""),
                "gia_thue_ngay": float(item.get("gia_thue_ngay") or 0),
                "dia_diem": item.get("dia_diem") or "",
                "trang_thai": item.get("trang_thai") or "DANG_HOAT_DONG",
                "diem_danh_gia": float(item.get("diem_danh_gia") or 0),
                "so_luot_thue": int(item.get("so_luot_thue") or 0),
                "ten_loai_xe": item.get("ten_loai_xe", ""),
                "anh_chinh": item.get("anh_chinh") or "images/default_car.jpg",
                "danh_gia": item.get("danh_gia", []),
                "don_dat_xe": item.get("don_dat_xe", []),
                "bao_tri_xe": item.get("bao_tri_xe", []),
                "so_danh_gia_tich_cuc": item.get("so_danh_gia_tich_cuc"),
            }

        # Trường hợp là SQLAlchemy Model `Xe`
        anh_chinh = "images/default_car.jpg"
        hinh_anh_list = getattr(item, "hinh_anh", None) or getattr(item, "hinh_anh_xe", None) or []
        for img in hinh_anh_list:
            if getattr(img, "la_anh_chinh", False):
                anh_chinh = getattr(img, "duong_dan_anh", anh_chinh)
                break
        if anh_chinh == "images/default_car.jpg" and hinh_anh_list:
            anh_chinh = getattr(hinh_anh_list[0], "duong_dan_anh", anh_chinh)

        loai_xe_obj = getattr(item, "loai_xe", None)
        ten_loai_xe = getattr(loai_xe_obj, "ten_loai_xe", "") if loai_xe_obj else ""

        return {
            "ma_xe": getattr(item, "ma_xe", None),
            "ma_chu_xe": getattr(item, "ma_chu_xe", None),
            "ma_loai_xe": getattr(item, "ma_loai_xe", None),
            "ten_xe": getattr(item, "ten_xe", ""),
            "hang_xe": getattr(item, "hang_xe", ""),
            "so_cho": getattr(item, "so_cho", None),
            "nhien_lieu": getattr(item, "nhien_lieu", ""),
            "gia_thue_ngay": float(getattr(item, "gia_thue_ngay", 0) or 0),
            "dia_diem": getattr(item, "dia_diem", "") or "",
            "trang_thai": getattr(item, "trang_thai", "DANG_HOAT_DONG"),
            "diem_danh_gia": float(getattr(item, "diem_danh_gia", 0) or 0),
            "so_luot_thue": int(getattr(item, "so_luot_thue", 0) or 0),
            "ten_loai_xe": ten_loai_xe,
            "anh_chinh": anh_chinh,
            "danh_gia": getattr(item, "danh_gia", []) or [],
            "don_dat_xe": getattr(item, "don_dat_xe", []) or [],
            "bao_tri_xe": getattr(item, "bao_tri_xe", []) or [],
            "so_danh_gia_tich_cuc": None,
        }