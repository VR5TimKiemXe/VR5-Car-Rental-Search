
from flask import Blueprint, jsonify, request
from app import db
from datetime import datetime

search_bp = Blueprint("search", __name__)


# =====================================================
# API 1: LẤY DANH SÁCH TẤT CẢ XE ĐANG HOẠT ĐỘNG
# =====================================================

@search_bp.route("/api/vehicles", methods=["GET"])
def get_vehicles():
    try:
        sql = """
            SELECT
                x.ma_xe,
                x.ten_xe,
                x.hang_xe,
                x.so_cho,
                x.nhien_lieu,
                x.gia_thue_ngay,
                x.dia_diem,
                x.diem_danh_gia,
                x.so_luot_thue,
                l.ten_loai_xe
            FROM XE x
            JOIN LOAI_XE l
                ON x.ma_loai_xe = l.ma_loai_xe
            WHERE x.trang_thai = 'DANG_HOAT_DONG'
        """

        result = db.session.execute(db.text(sql))

        vehicles = [
            dict(row)
            for row in result.mappings().all()
        ]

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
# API 2: TÌM KIẾM XE VÀ KIỂM TRA KHẢ DỤNG
# =====================================================

@search_bp.route("/api/vehicles/search", methods=["GET"])
def search_vehicles():
    try:
        # 1. Lấy dữ liệu từ request
        dia_diem = request.args.get("dia_diem", "").strip()
        ngay_nhan = request.args.get("ngay_nhan", "").strip()
        ngay_tra = request.args.get("ngay_tra", "").strip()

        # 2. Kiểm tra dữ liệu đầu vào
        if not dia_diem or not ngay_nhan or not ngay_tra:
            return jsonify({
                "success": False,
                "message": "Vui long nhap dia diem, ngay nhan va ngay tra xe"
            }), 400

        # 3. Kiểm tra định dạng ngày
        try:
            ngay_nhan_obj = datetime.strptime(
                ngay_nhan, "%Y-%m-%d"
            ).date()

            ngay_tra_obj = datetime.strptime(
                ngay_tra, "%Y-%m-%d"
            ).date()

        except ValueError:
            return jsonify({
                "success": False,
                "message": "Ngay phai co dinh dang YYYY-MM-DD"
            }), 400

        # 4. Kiểm tra ngày nhận và ngày trả
        # Cho phép nhận và trả xe trong cùng một ngày
        if ngay_tra_obj < ngay_nhan_obj:
            return jsonify({
                "success": False,
                "message": "Ngay tra phai lon hon hoac bang ngay nhan"
            }), 400

        # 5. Tính số ngày thuê
        # Cùng ngày vẫn tính là 1 ngày
        so_ngay_thue = max(
            1,
            (ngay_tra_obj - ngay_nhan_obj).days
        )

        # 6. SQL tìm xe còn khả dụng
        sql = """
            SELECT
                x.ma_xe,
                x.ten_xe,
                x.hang_xe,
                x.so_cho,
                x.nhien_lieu,
                x.gia_thue_ngay,
                x.dia_diem,
                x.diem_danh_gia,
                x.so_luot_thue,
                l.ten_loai_xe

            FROM XE x

            JOIN LOAI_XE l
                ON x.ma_loai_xe = l.ma_loai_xe

            WHERE
                x.trang_thai = 'DANG_HOAT_DONG'

                AND x.dia_diem LIKE :dia_diem

                -- Loại xe đã có đơn đặt trùng khoảng ngày
                AND NOT EXISTS (
                    SELECT 1
                    FROM DON_DAT_XE d
                    WHERE
                        d.ma_xe = x.ma_xe

                        AND d.trang_thai_don IN (
                            'CHO_XAC_NHAN',
                            'DA_XAC_NHAN',
                            'DANG_THUE'
                        )

                        AND d.ngay_nhan <= :ngay_tra
                        AND d.ngay_tra >= :ngay_nhan
                )

                -- Loại xe đang có lịch bảo trì trùng khoảng ngày
                AND NOT EXISTS (
                    SELECT 1
                    FROM BAO_TRI_XE b
                    WHERE
                        b.ma_xe = x.ma_xe

                        AND b.ngay_bat_dau <= :ngay_tra

                        AND (
                            b.ngay_ket_thuc IS NULL
                            OR b.ngay_ket_thuc >= :ngay_nhan
                        )
                )
        """

        # 7. Truyền tham số vào SQL
        params = {
            "dia_diem": f"%{dia_diem}%",
            "ngay_nhan": ngay_nhan_obj,
            "ngay_tra": ngay_tra_obj
        }

        result = db.session.execute(
            db.text(sql),
            params
        )

        vehicles = [
            dict(row)
            for row in result.mappings().all()
        ]

        # 8. Trả kết quả tìm kiếm
        return jsonify({
            "success": True,
            "total": len(vehicles),
            "criteria": {
                "dia_diem": dia_diem,
                "ngay_nhan": ngay_nhan,
                "ngay_tra": ngay_tra,
                "so_ngay_thue": so_ngay_thue
            },
            "data": vehicles
        }), 200

    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500
