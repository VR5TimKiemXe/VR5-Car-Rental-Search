from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models.xe import Xe
from app.models.danh_gia import DanhGia

detail_bp = Blueprint("detail", __name__, url_prefix="/vehicle")


class DetailController:
    @staticmethod
    @detail_bp.route("/<int:xe_id>", methods=["GET"])
    def view_detail(xe_id):
        # Lấy thông tin chi tiết xe từ Model dùng chung
        xe = Xe.query.get_or_404(xe_id)
        
        # Lấy danh sách đánh giá của xe (nếu có)
        danh_gia_list = DanhGia.query.filter_by(xe_id=xe_id).all()
        
        # Giữ lại ngày nhận/trả từ trang tìm kiếm truyền sang
        ngay_nhan = request.args.get("ngay_nhan", "")
        ngay_tra = request.args.get("ngay_tra", "")
        
        return render_template(
            "vehicle/detail.html",
            xe=xe,
            danh_gia_list=danh_gia_list,
            ngay_nhan=ngay_nhan,
            ngay_tra=ngay_tra,
        )

    @staticmethod
    @detail_bp.route("/<int:xe_id>/select", methods=["POST"])
    def select_vehicle(xe_id):
        xe = Xe.query.get_or_404(xe_id)
        ngay_nhan = request.form.get("ngay_nhan")
        ngay_tra = request.form.get("ngay_tra")

        # Kiểm tra tình trạng xe trước khi cho phép chọn
        if getattr(xe, "trang_thai", "") != "san_sang":
            flash("Xe hiện không khả dụng để thuê.", "danger")
            return redirect(url_for("detail.view_detail", xe_id=xe_id))

        flash(f"Bạn đã chọn xe {xe.ten_xe} thành công!", "success")
        return redirect(
            url_for(
                "detail.view_detail",
                xe_id=xe_id,
                ngay_nhan=ngay_nhan,
                ngay_tra=ngay_tra,
            )
        )
