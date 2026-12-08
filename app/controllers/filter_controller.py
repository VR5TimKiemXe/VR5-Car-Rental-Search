
"""
filter_controller.py - F02: Lọc và sắp xếp (US03)

Routes:
    GET /filter               -> trang kết quả đã lọc/sắp xếp (HTML)
    GET /api/vehicles/filter  -> kết quả đã lọc/sắp xếp (JSON)

Quy trình:
    SearchService (F01) tìm xe khả dụng
    -> FilterService (F02) lọc và sắp xếp
    -> PricingService (F03) tính giá thuê.

Controller không viết SQL, không chứa nghiệp vụ lọc.
"""

from datetime import date

from flask import Blueprint, jsonify, render_template, request

from app.services.filter_service import FilterService
from app.services.pricing_service import PricingService
from app.services.search_service import SearchService


filter_bp = Blueprint("filter", __name__)


def _search_criteria():
    return (
        request.args.get("dia_diem", ""),
        request.args.get("ngay_nhan", ""),
        request.args.get("ngay_tra", ""),
    )


def _run(dia_diem, ngay_nhan, ngay_tra):
    """
    Tìm xe khả dụng rồi lọc/sắp xếp.
    Trả về dict kết quả.

    Raise ValueError nếu điều kiện tìm kiếm không hợp lệ.
    Lỗi bộ lọc được lưu trong key 'filter_error'
    để vẫn hiển thị danh sách xe chưa lọc.
    """

    search = SearchService.search_vehicles(
        ngay_nhan,
        ngay_tra,
        dia_diem
    )

    available = search["data"]
    options = FilterService.get_filter_options(available)

    filter_error = None

    try:
        filters, sort = FilterService.parse_filters(request.args)

        vehicles = FilterService.filter_and_sort(
            available,
            filters,
            sort
        )

    except ValueError as e:
        filter_error = str(e)
        filters, sort, vehicles = {}, "", list(available)

    return {
        "criteria": search["criteria"],
        "total": len(vehicles),
        "total_available": len(available),
        "vehicles": vehicles,
        "filters": filters,
        "sort": sort,
        "filter_options": options,
        "filter_error": filter_error,
    }


# =====================================================
# TRANG KẾT QUẢ ĐÃ LỌC
# =====================================================

@filter_bp.route("/filter", methods=["GET"])
def filter_page():

    dia_diem, ngay_nhan, ngay_tra = _search_criteria()

    try:
        data = _run(
            dia_diem,
            ngay_nhan,
            ngay_tra
        )

    except ValueError as e:
        # Điều kiện tìm kiếm sai -> quay về form tìm kiếm
        return render_template(
            "search/index.html",
            error=str(e),
            dia_diem=dia_diem,
            ngay_nhan=ngay_nhan,
            ngay_tra=ngay_tra,
            today=date.today().isoformat(),
        ), 400

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

    # =================================================
    # F03: TÍNH GIÁ THUÊ CHO CÁC XE SAU KHI LỌC
    # =================================================

    for xe in data["vehicles"]:

        pricing = PricingService.calculate_pricing(
            ngay_nhan,
            ngay_tra,
            xe["gia_thue_ngay"]
        )

        xe["so_ngay_thue"] = pricing["so_ngay_thue"]
        xe["don_gia_ngay"] = pricing["don_gia_ngay"]
        xe["tong_chi_phi"] = pricing["tong_chi_phi"]

    status = 400 if data["filter_error"] else 200

    return render_template(
        "search/results.html",
        criteria=data["criteria"],
        total=data["total"],
        vehicles=data["vehicles"],
        filters=data["filters"],
        sort=data["sort"],
        filter_options=data["filter_options"],
        filter_error=data["filter_error"],
    ), status


# =====================================================
# API LỌC VÀ SẮP XẾP
# =====================================================

@filter_bp.route("/api/vehicles/filter", methods=["GET"])
def filter_vehicles_api():

    dia_diem, ngay_nhan, ngay_tra = _search_criteria()

    try:
        search = SearchService.search_vehicles(
            ngay_nhan,
            ngay_tra,
            dia_diem
        )

        filters, sort = FilterService.parse_filters(
            request.args
        )

        vehicles = FilterService.filter_and_sort(
            search["data"],
            filters,
            sort
        )

        return jsonify({
            "success": True,
            "total": len(vehicles),
            "criteria": search["criteria"],
            "filters": filters,
            "sort": sort,
            "data": vehicles,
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
