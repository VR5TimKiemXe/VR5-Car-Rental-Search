from flask import Blueprint, jsonify
from app import db

search_bp = Blueprint("search", __name__)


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