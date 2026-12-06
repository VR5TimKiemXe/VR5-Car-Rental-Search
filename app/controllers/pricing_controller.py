
from flask import Blueprint, jsonify, request, current_app

from app.repositories.xe_repository import XeRepository
from app.services.pricing_service import PricingService


pricing_bp = Blueprint("pricing", __name__)


@pricing_bp.route("/api/pricing/calculate", methods=["GET"])
def calculate_pricing():
    """API tính chi phí thuê xe - F03."""

    try:
        # 1. Tiếp nhận tham số
        ma_xe = request.args.get("ma_xe", type=int)
        ngay_nhan = request.args.get("ngay_nhan", "")
        ngay_tra = request.args.get("ngay_tra", "")

        # 2. Kiểm tra mã xe
        if ma_xe is None or ma_xe <= 0:
            raise ValueError("Mã xe không hợp lệ")

        # 3. Kiểm tra ngày thuê
        PricingService.validate_dates(ngay_nhan, ngay_tra)

        # 4. Lấy đơn giá từ database
        don_gia_ngay = XeRepository.get_daily_price(ma_xe)

        if don_gia_ngay is None:
            return jsonify({
                "success": False,
                "message": "Không tìm thấy xe"
            }), 404

        # 5. Gọi Pricing Service
        result = PricingService.calculate_pricing(
            ngay_nhan,
            ngay_tra,
            don_gia_ngay
        )

        # 6. Trả về kết quả
        return jsonify({
            "success": True,
            "data": {
                "ma_xe": ma_xe,
                "so_ngay_thue": result["so_ngay_thue"],
                "don_gia_ngay": str(result["don_gia_ngay"]),
                "tong_chi_phi": str(result["tong_chi_phi"])
            }
        }), 200

    except ValueError as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 400

    except Exception:
        current_app.logger.exception(
            "Lỗi khi tính chi phí thuê xe"
        )

        return jsonify({
            "success": False,
            "message": "Đã xảy ra lỗi hệ thống"
        }), 500
