from datetime import date
from typing import Any, Dict, Optional

from flask import Blueprint, jsonify, render_template, request, session

from app.services.recommendation_service import RecommendationService

try:
    from app.common.base_controller import BaseController
except ImportError:
    class BaseController:
        """Fallback nếu BaseController chung chưa được tạo."""
        pass


recommendation_bp = Blueprint("recommendation", __name__)


class RecommendationController(BaseController):
    """
    Controller xử lý điều hướng cho Module F06 – Đề xuất xe.
    """

    def __init__(self, recommendation_service: Optional[RecommendationService] = None) -> None:
        super().__init__()
        self.recommendation_service = recommendation_service or RecommendationService()

    def list_recommendations_api(self):
        """
        GET /api/recommendations
        Query params hỗ trợ:
            - dia_diem: str (VD: Da Nang)
            - ma_loai_xe: int
            - ngay_nhan: YYYY-MM-DD
            - ngay_tra: YYYY-MM-DD
            - exclude_id: int
            - limit: int (mặc định 6)
        """
        try:
            dia_diem = request.args.get("dia_diem", type=str)
            ma_loai_xe = request.args.get("ma_loai_xe", type=int)
            exclude_id = request.args.get("exclude_id", type=int)
            limit = request.args.get("limit", default=6, type=int)
            ma_nguoi_dung = request.args.get("ma_nguoi_dung", type=int) or session.get(
                "ma_nguoi_dung"
            )

            ngay_nhan = self._parse_date_param(request.args.get("ngay_nhan"))
            ngay_tra = self._parse_date_param(request.args.get("ngay_tra"))

            if (ngay_nhan and not ngay_tra) or (ngay_tra and not ngay_nhan):
                return (
                    jsonify(
                        {
                            "status": "error",
                            "message": "Vui lòng cung cấp đầy đủ cả ngày nhận và ngày trả.",
                        }
                    ),
                    400,
                )

            if ngay_nhan and ngay_tra and ngay_tra <= ngay_nhan:
                return (
                    jsonify(
                        {
                            "status": "error",
                            "message": "Ngày trả xe phải sau ngày nhận xe.",
                        }
                    ),
                    400,
                )

            recommendations = self.recommendation_service.get_recommended_vehicles(
                dia_diem=dia_diem,
                ma_loai_xe=ma_loai_xe,
                ma_nguoi_dung=ma_nguoi_dung,
                ngay_nhan=ngay_nhan,
                ngay_tra=ngay_tra,
                exclude_vehicle_id=exclude_id,
                limit=max(1, min(limit, 20)),
            )

            return (
                jsonify(
                    {
                        "status": "success",
                        "total": len(recommendations),
                        "data": recommendations,
                    }
                ),
                200,
            )
        except ValueError as exc:
            return jsonify({"status": "error", "message": str(exc)}), 400
        except Exception as exc:
            return (
                jsonify(
                    {
                        "status": "error",
                        "message": "Không thể tải danh sách xe đề xuất.",
                        "detail": str(exc),
                    }
                ),
                500,
            )

    def render_recommendations_page(self):
        """
        GET /recommendations
        Hiển thị trang danh sách xe đề xuất sử dụng giao diện dùng chung.
        """
        dia_diem = request.args.get("dia_diem", type=str)
        ma_nguoi_dung = session.get("ma_nguoi_dung")
        recommendations = self.recommendation_service.get_recommended_vehicles(
            dia_diem=dia_diem,
            ma_nguoi_dung=ma_nguoi_dung,
            limit=8,
        )
        return render_template(
            "components/recommended_vehicles.html",
            recommended_vehicles=recommendations,
            selected_location=dia_diem or "",
        )

    def get_recommendations_context(
        self,
        dia_diem: Optional[str] = None,
        ma_nguoi_dung: Optional[int] = None,
        limit: int = 6,
    ) -> Dict[str, Any]:
        """
        Hàm tiện ích để SearchController (F01) hoặc DetailController (F04)
        nhúng danh sách xe đề xuất vào template mà không lặp code.
        """
        vehicles = self.recommendation_service.get_recommended_vehicles(
            dia_diem=dia_diem,
            ma_nguoi_dung=ma_nguoi_dung,
            limit=limit,
        )
        return {"recommended_vehicles": vehicles}

    @staticmethod
    def _parse_date_param(raw_value: Optional[str]) -> Optional[date]:
        if not raw_value:
            return None
        try:
            return date.fromisoformat(raw_value.strip())
        except ValueError as exc:
            raise ValueError(
                f"Định dạng ngày không hợp lệ '{raw_value}'. Yêu cầu chuẩn YYYY-MM-DD."
            ) from exc


_controller = RecommendationController()


@recommendation_bp.route("/api/recommendations", methods=["GET"])
def api_get_recommendations():
    return _controller.list_recommendations_api()


@recommendation_bp.route("/recommendations", methods=["GET"])
def view_recommendations():
    return _controller.render_recommendations_page()