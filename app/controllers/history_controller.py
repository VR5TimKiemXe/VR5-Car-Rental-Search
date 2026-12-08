"""HistoryController - API cho F05 (Lịch sử tìm kiếm và gợi ý).

Các endpoint (đều trả JSON):
    GET    /api/history                  danh sách lịch sử gần đây   (?limit=10)
    POST   /api/history                  lưu một điều kiện tìm kiếm
    GET    /api/history/<id>/reuse       lấy lại điều kiện cũ + đường dẫn tìm lại
    DELETE /api/history/<id>             xóa một mục
    DELETE /api/history                  xóa toàn bộ lịch sử
    GET    /api/history/suggestions      gợi ý từ khóa               (?q=toy&limit=8)

Controller chỉ nhận request và trả response, nghiệp vụ nằm ở HistoryService.

Đăng ký blueprint trong app/__init__.py (file dùng chung, nhờ người phụ trách thêm):
    from app.controllers.history_controller import history_bp
    app.register_blueprint(history_bp)
"""

from urllib.parse import urlencode

from flask import Blueprint, jsonify, request, session

from app.services.history_service import (
    HistoryNotFoundError,
    HistoryService,
    HistoryValidationError,
)

# Trang tìm kiếm của F01. Sửa lại cho khớp route và tên tham số thực tế của nhóm.
SEARCH_URL = "/search"

history_bp = Blueprint("history", __name__, url_prefix="/api/history")


class HistoryController:
    def __init__(self, service=None):
        self.service = service or HistoryService()

    # ---------------- Hàm hỗ trợ ----------------
    @staticmethod
    def _current_user_id():
        """Lấy mã người dùng đang đăng nhập.

        Dự án chưa có đăng nhập nên tạm lấy từ session, nếu không có thì lấy từ
        query/body (`ma_nguoi_dung`) để test bằng dữ liệu seed (người dùng 4, 5).
        Khi nhóm có xác thực thật, chỉ cần sửa hàm này.
        """
        user_id = session.get("ma_nguoi_dung")
        if user_id is None:
            user_id = request.args.get("ma_nguoi_dung")
        if user_id is None:
            body = request.get_json(silent=True) or {}
            user_id = body.get("ma_nguoi_dung")
        if user_id is None:
            raise HistoryValidationError("Thiếu mã người dùng.")
        return user_id

    @staticmethod
    def _ok(data=None, status=200, **extra):
        payload = {"success": True, "data": data}
        payload.update(extra)
        return jsonify(payload), status

    @staticmethod
    def _error(message, status):
        return jsonify({"success": False, "message": message}), status

    # ---------------- Các hành động ----------------
    def list_history(self):
        user_id = self._current_user_id()
        items = self.service.get_history(user_id, request.args.get("limit"))
        return self._ok(items)

    def save(self):
        user_id = self._current_user_id()
        body = request.get_json(silent=True) or {}
        result = self.service.save_search(
            user_id,
            tu_khoa=body.get("tu_khoa"),
            dia_diem=body.get("dia_diem"),
            ngay_nhan=body.get("ngay_nhan"),
            ngay_tra=body.get("ngay_tra"),
            tieu_chi_loc=body.get("tieu_chi_loc"),
        )
        return self._ok(result, status=201 if result["moi"] else 200)

    def reuse(self, ma_lich_su):
        user_id = self._current_user_id()
        result = self.service.reuse_search(ma_lich_su, user_id)
        query = {k: v for k, v in result["dieu_kien"].items() if v}
        result["url"] = f"{SEARCH_URL}?{urlencode(query)}" if query else SEARCH_URL
        return self._ok(result)

    def delete(self, ma_lich_su):
        user_id = self._current_user_id()
        self.service.delete_item(ma_lich_su, user_id)
        return self._ok(None)

    def clear(self):
        user_id = self._current_user_id()
        deleted = self.service.clear_history(user_id)
        return self._ok({"da_xoa": deleted})

    def suggestions(self):
        # Gợi ý có thể dùng cả khi chưa xác định người dùng: khi đó chỉ gợi ý từ danh mục xe.
        try:
            user_id = self._current_user_id()
        except HistoryValidationError:
            user_id = None
        items = self.service.suggest_keywords(
            request.args.get("q", ""), user_id, request.args.get("limit")
        )
        return self._ok(items)


# ----------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------
_controller = None


def _get_controller():
    """Tạo controller khi cần dùng lần đầu (tránh truy cập db lúc import)."""
    global _controller
    if _controller is None:
        _controller = HistoryController()
    return _controller


@history_bp.errorhandler(HistoryValidationError)
def _handle_validation(error):
    return HistoryController._error(str(error), 400)


@history_bp.errorhandler(HistoryNotFoundError)
def _handle_not_found(error):
    return HistoryController._error(str(error), 404)


@history_bp.get("")
def list_history():
    return _get_controller().list_history()


@history_bp.post("")
def save_history():
    return _get_controller().save()


@history_bp.get("/<int:ma_lich_su>/reuse")
def reuse_history(ma_lich_su):
    return _get_controller().reuse(ma_lich_su)


@history_bp.delete("/<int:ma_lich_su>")
def delete_history(ma_lich_su):
    return _get_controller().delete(ma_lich_su)


@history_bp.delete("")
def clear_history():
    return _get_controller().clear()


@history_bp.get("/suggestions")
def suggest_keywords():
    return _get_controller().suggestions()
