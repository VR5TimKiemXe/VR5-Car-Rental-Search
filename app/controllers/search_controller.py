
from flask import Blueprint, jsonify, request, render_template
from datetime import date

from app.repositories.xe_repository import XeRepository
from app.services.search_service import SearchService
from app.services.pricing_service import PricingService
from app.services.filter_service import FilterService

search_bp = Blueprint("search", __name__)


# =====================================================
# TRANG CHỦ: HIỂN THỊ FORM TÌM KIẾM
# =====================================================

@search_bp.route("/", methods=["GET"])
def index():
    return render_template(
        "search/index.html",
        today=date.today().isoformat(),
        dia_diem="",
        ngay_nhan="",
        ngay_tra=""
    )


@search_bp.route("/vehicles", methods=["GET"])
def vehicles_page():
    """Render the active vehicle list as an HTML page."""
    try:
        vehicles = XeRepository.get_all_active_vehicles()
        return render_template(
            "search/vehicles.html",
            vehicles=vehicles,
            today=date.today().isoformat(),
            dia_diem="",
            ngay_nhan="",
            ngay_tra=""
        )
    except Exception:
        return render_template(
            "search/vehicles.html",
            vehicles=[],
            today=date.today().isoformat(),
            dia_diem="",
            ngay_nhan="",
            ngay_tra="",
            load_error="Không tải được danh sách xe. Vui lòng thử lại sau."
        ), 500


# =====================================================
# TRANG KẾT QUẢ: TÌM KIẾM XE
# =====================================================

@search_bp.route("/search", methods=["GET"])
def search_page():

    dia_diem = request.args.get("dia_diem", "")
    ngay_nhan = request.args.get("ngay_nhan", "")
    ngay_tra = request.args.get("ngay_tra", "")

    try:

        result = SearchService.search_vehicles(
            ngay_nhan,
            ngay_tra,
            dia_diem
        )

        # F03 - Tính chi phí thuê cho từng xe
        for xe in result["data"]:

            pricing = PricingService.calculate_pricing(
                ngay_nhan,
                ngay_tra,
                xe["gia_thue_ngay"]
            )

            xe["so_ngay_thue"] = pricing["so_ngay_thue"]
            xe["don_gia_ngay"] = pricing["don_gia_ngay"]
            xe["tong_chi_phi"] = pricing["tong_chi_phi"]

        # F02 - Lấy dữ liệu hiển thị trên sidebar bộ lọc
        filter_options = FilterService.get_filter_options(result["data"])

        return render_template(
            "search/results.html",
            criteria=result["criteria"],
            total=result["total"],
            vehicles=result["data"],
            filters={},
            sort="",
            filter_options=filter_options,
            filter_error=None
        )

    except ValueError as e:

        return render_template(
            "search/index.html",
            error=str(e),
            dia_diem=dia_diem,
            ngay_nhan=ngay_nhan,
            ngay_tra=ngay_tra,
            today=date.today().isoformat()
        ), 400

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# =====================================================
# API 1: LẤY DANH SÁCH XE ĐANG HOẠT ĐỘNG
# =====================================================

@search_bp.route("/api/vehicles", methods=["GET"])
def get_vehicles():

    try:
        vehicles = XeRepository.get_all_active_vehicles()

        return jsonify({
            "success": True,
            "total": len(vehicles),
            "data": vehicles
        }), 200

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500


# =====================================================
# API 2: API TÌM KIẾM XE
# =====================================================

@search_bp.route("/api/vehicles/search", methods=["GET"])
def search_vehicles():

    try:
        dia_diem = request.args.get("dia_diem", "")
        ngay_nhan = request.args.get("ngay_nhan", "")
        ngay_tra = request.args.get("ngay_tra", "")

        result = SearchService.search_vehicles(
            ngay_nhan,
            ngay_tra,
            dia_diem
        )

        return jsonify({
            "success": True,
            **result
        }), 200

    except ValueError as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 400

    except Exception as e:

        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
