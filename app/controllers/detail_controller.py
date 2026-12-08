from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models.xe import Xe
from app.models.danh_gia import DanhGia
from app.models.hinh_anh_xe import HinhAnhXe

detail_bp = Blueprint("detail", __name__, url_prefix="/vehicle")


class DetailController:
    @staticmethod
    @detail_bp.route("/<int:ma_xe>", methods=["GET"])
    def view_detail(ma_xe):
        # Lấy thông tin chi tiết xe theo ma_xe trong database của nhóm
        xe = Xe.query.filter_by(ma_xe=ma_xe).first_or_404()
        
        # Lấy danh sách đánh giá của xe (nếu có)
        danh_gia_list = DanhGia.query.filter_by(ma_xe=ma_xe).all()
        anh_chinh = (
            HinhAnhXe.query
            .filter_by(ma_xe=ma_xe)
            .order_by(HinhAnhXe.la_anh_chinh.desc(), HinhAnhXe.ma_hinh_anh.asc())
            .first()
        )
        
        # Giữ lại ngày nhận/trả từ trang tìm kiếm truyền sang
        ngay_nhan = request.args.get("ngay_nhan", "")
        ngay_tra = request.args.get("ngay_tra", "")
        
        return render_template(
            "vehicle/detail.html",
            xe=xe,
            danh_gia_list=danh_gia_list,
            anh_chinh=anh_chinh.duong_dan_anh if anh_chinh else None,
            ngay_nhan=ngay_nhan,
            ngay_tra=ngay_tra,
        )

    @staticmethod
    @detail_bp.route("/<int:ma_xe>/select", methods=["POST"])
    def select_vehicle(ma_xe):
        xe = Xe.query.filter_by(ma_xe=ma_xe).first_or_404()
        ngay_nhan = request.form.get("ngay_nhan", "")
        ngay_tra = request.form.get("ngay_tra", "")

        # Kiểm tra tình trạng xe linh hoạt theo dữ liệu database của nhóm
        trang_thai = str(getattr(xe, "trang_thai", "san_sang") or "san_sang").lower()
        if trang_thai in ["bao_tri", "dang_thue", "ngung_hoat_dong", "0", "false"]:
            flash("Xe hiện không khả dụng để thuê.", "danger")
            return redirect(url_for("detail.view_detail", ma_xe=ma_xe))


        if ngay_nhan and ngay_tra:
            flash(f"Bạn đã chọn xe {xe.ten_xe} (từ {ngay_nhan} đến {ngay_tra}) thành công!", "success")
        else:
            flash(f"Bạn đã chọn xe {xe.ten_xe} thành công!", "success")

        return redirect(
            url_for(
                "detail.view_detail",
                ma_xe=ma_xe,
                ngay_nhan=ngay_nhan,
                ngay_tra=ngay_tra,
            )
        )
