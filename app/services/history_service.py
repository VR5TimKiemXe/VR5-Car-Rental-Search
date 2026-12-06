"""HistoryService - nghiệp vụ F05 (Lịch sử tìm kiếm và gợi ý).

Chức năng:
    - save_search      : lưu điều kiện tìm kiếm (kiểm tra hợp lệ, chống trùng, giới hạn số lượng)
    - get_history      : xem lịch sử gần đây
    - reuse_search     : lấy lại điều kiện tìm kiếm cũ để tìm lại
    - delete_item / clear_history : xóa một mục / xóa toàn bộ
    - suggest_keywords : gợi ý từ khóa (lịch sử cá nhân + dữ liệu xe)
"""

from datetime import date, datetime

from app.repositories.lich_su_repository import LichSuRepository

MAX_HISTORY_PER_USER = 50   # mỗi người chỉ giữ 50 lịch sử mới nhất
DEFAULT_LIMIT = 10          # số mục lịch sử trả về mặc định
DEFAULT_SUGGEST_LIMIT = 8   # số gợi ý trả về mặc định
DUPLICATE_CHECK_SIZE = 20   # so sánh trùng với 20 mục gần nhất


class HistoryError(Exception):
    """Lỗi gốc của module lịch sử."""


class HistoryValidationError(HistoryError, ValueError):
    """Dữ liệu đầu vào không hợp lệ."""


class HistoryNotFoundError(HistoryError):
    """Không tìm thấy bản ghi lịch sử (hoặc không thuộc về người dùng)."""


# ----------------------------------------------------------------------
# Hàm hỗ trợ
# ----------------------------------------------------------------------
def _clean_text(value, max_length):
    """Bỏ khoảng trắng thừa, rỗng -> None, cắt theo độ dài cột."""
    if value is None:
        return None
    value = " ".join(str(value).split())
    if not value:
        return None
    return value[:max_length]


def _format_criteria(value):
    """tieu_chi_loc có thể là chuỗi hoặc dict {ten: gia_tri}."""
    if isinstance(value, dict):
        value = "; ".join(
            f"{k}: {v}" for k, v in value.items() if v not in (None, "")
        )
    return _clean_text(value, 500)


def _parse_date(value, label):
    """Nhận date / datetime / chuỗi 'YYYY-MM-DD'. Rỗng -> None."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise HistoryValidationError(
            f"{label} không hợp lệ, cần định dạng YYYY-MM-DD."
        )


def _validate_user_id(ma_nguoi_dung):
    try:
        ma_nguoi_dung = int(ma_nguoi_dung)
    except (TypeError, ValueError):
        raise HistoryValidationError("Mã người dùng không hợp lệ.")
    if ma_nguoi_dung <= 0:
        raise HistoryValidationError("Mã người dùng không hợp lệ.")
    return ma_nguoi_dung


def _clamp_limit(limit, default, maximum):
    try:
        limit = int(limit)
    except (TypeError, ValueError):
        return default
    return max(1, min(limit, maximum))


def _short_date(iso_text):
    """'2026-12-10' -> '10/12/2026'."""
    try:
        return datetime.strptime(str(iso_text)[:10], "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        return str(iso_text)


def _build_summary(item):
    """Mô tả ngắn một mục lịch sử để hiển thị, ví dụ 'Toyota · Da Nang · 10/12/2026 → 13/12/2026'."""
    parts = []
    if item.get("tu_khoa"):
        parts.append(item["tu_khoa"])
    if item.get("dia_diem"):
        parts.append(item["dia_diem"])
    if item.get("ngay_nhan") and item.get("ngay_tra"):
        parts.append(f"{_short_date(item['ngay_nhan'])} → {_short_date(item['ngay_tra'])}")
    elif item.get("ngay_nhan"):
        parts.append(f"từ {_short_date(item['ngay_nhan'])}")
    if item.get("tieu_chi_loc"):
        parts.append(item["tieu_chi_loc"])
    return " · ".join(parts)


# ----------------------------------------------------------------------
# Service
# ----------------------------------------------------------------------
class HistoryService:
    def __init__(self, repository=None):
        self.repository = repository or LichSuRepository()

    # ---------------- Lưu lịch sử ----------------
    def save_search(
        self,
        ma_nguoi_dung,
        tu_khoa=None,
        dia_diem=None,
        ngay_nhan=None,
        ngay_tra=None,
        tieu_chi_loc=None,
    ):
        """Lưu điều kiện tìm kiếm.

        Trả về {"ma_lich_su": int, "moi": bool}. `moi=False` nghĩa là điều kiện
        này đã có trong lịch sử gần đây nên chỉ cập nhật lại thời gian.
        """
        ma_nguoi_dung = _validate_user_id(ma_nguoi_dung)
        tu_khoa = _clean_text(tu_khoa, 255)
        dia_diem = _clean_text(dia_diem, 255)
        tieu_chi_loc = _format_criteria(tieu_chi_loc)
        ngay_nhan = _parse_date(ngay_nhan, "Ngày nhận")
        ngay_tra = _parse_date(ngay_tra, "Ngày trả")

        if not tu_khoa and not dia_diem:
            raise HistoryValidationError(
                "Cần có từ khóa hoặc địa điểm thì mới lưu lịch sử tìm kiếm."
            )
        if ngay_nhan and ngay_tra and ngay_tra < ngay_nhan:
            raise HistoryValidationError("Ngày trả không được trước ngày nhận.")

        key = (tu_khoa, dia_diem, ngay_nhan, ngay_tra, tieu_chi_loc)
        for item in self.repository.get_recent(ma_nguoi_dung, DUPLICATE_CHECK_SIZE):
            item_key = (
                item.get("tu_khoa"),
                item.get("dia_diem"),
                _parse_date(item.get("ngay_nhan"), "Ngày nhận"),
                _parse_date(item.get("ngay_tra"), "Ngày trả"),
                item.get("tieu_chi_loc"),
            )
            if item_key == key:
                self.repository.touch(item["ma_lich_su"])
                return {"ma_lich_su": item["ma_lich_su"], "moi": False}

        ma_lich_su = self.repository.add(
            ma_nguoi_dung,
            tu_khoa,
            dia_diem,
            ngay_nhan.isoformat() if ngay_nhan else None,
            ngay_tra.isoformat() if ngay_tra else None,
            tieu_chi_loc,
        )
        self.repository.prune(ma_nguoi_dung, MAX_HISTORY_PER_USER)
        return {"ma_lich_su": ma_lich_su, "moi": True}

    # ---------------- Xem lịch sử ----------------
    def get_history(self, ma_nguoi_dung, limit=DEFAULT_LIMIT):
        """Danh sách lịch sử gần đây, mỗi mục có thêm trường `tom_tat` để hiển thị."""
        ma_nguoi_dung = _validate_user_id(ma_nguoi_dung)
        limit = _clamp_limit(limit, DEFAULT_LIMIT, MAX_HISTORY_PER_USER)
        items = self.repository.get_recent(ma_nguoi_dung, limit)
        for item in items:
            item["tom_tat"] = _build_summary(item)
        return items

    # ---------------- Dùng lại điều kiện cũ ----------------
    def reuse_search(self, ma_lich_su, ma_nguoi_dung, today=None):
        """Lấy lại điều kiện tìm kiếm cũ.

        Nếu ngày nhận đã ở quá khứ thì bỏ cả hai ngày (người dùng chọn lại)
        và đặt `ngay_het_han=True`.
        """
        ma_nguoi_dung = _validate_user_id(ma_nguoi_dung)
        item = self.repository.get_by_id(ma_lich_su, ma_nguoi_dung)
        if item is None:
            raise HistoryNotFoundError("Không tìm thấy lịch sử tìm kiếm này.")

        today = today or date.today()
        ngay_nhan = _parse_date(item.get("ngay_nhan"), "Ngày nhận")
        ngay_tra = _parse_date(item.get("ngay_tra"), "Ngày trả")

        ngay_het_han = bool(ngay_nhan and ngay_nhan < today)
        if ngay_het_han:
            ngay_nhan = ngay_tra = None

        dieu_kien = {
            "tu_khoa": item.get("tu_khoa"),
            "dia_diem": item.get("dia_diem"),
            "ngay_nhan": ngay_nhan.isoformat() if ngay_nhan else None,
            "ngay_tra": ngay_tra.isoformat() if ngay_tra else None,
            "tieu_chi_loc": item.get("tieu_chi_loc"),
        }
        thong_bao = (
            "Ngày thuê trong lịch sử đã qua, vui lòng chọn lại ngày nhận và ngày trả."
            if ngay_het_han
            else ""
        )
        return {"dieu_kien": dieu_kien, "ngay_het_han": ngay_het_han, "thong_bao": thong_bao}

    # ---------------- Xóa lịch sử ----------------
    def delete_item(self, ma_lich_su, ma_nguoi_dung):
        ma_nguoi_dung = _validate_user_id(ma_nguoi_dung)
        if not self.repository.delete(ma_lich_su, ma_nguoi_dung):
            raise HistoryNotFoundError("Không tìm thấy lịch sử tìm kiếm này.")

    def clear_history(self, ma_nguoi_dung):
        """Xóa toàn bộ lịch sử, trả về số mục đã xóa."""
        ma_nguoi_dung = _validate_user_id(ma_nguoi_dung)
        return self.repository.delete_all(ma_nguoi_dung)

    # ---------------- Gợi ý từ khóa ----------------
    def suggest_keywords(self, prefix, ma_nguoi_dung=None, limit=DEFAULT_SUGGEST_LIMIT):
        """Gợi ý từ khóa theo chuỗi người dùng đang gõ.

        Thứ tự: từ khóa đã tìm của chính người dùng, rồi đến tên xe / hãng /
        loại xe / địa điểm trong hệ thống. Chuỗi rỗng chỉ trả về từ khóa gần
        đây của người dùng (không gợi ý từ danh mục).
        """
        prefix = _clean_text(prefix, 100) or ""
        limit = _clamp_limit(limit, DEFAULT_SUGGEST_LIMIT, 20)

        results, seen = [], set()

        def add_all(values):
            for value in values:
                key = value.casefold()
                if key not in seen and len(results) < limit:
                    seen.add(key)
                    results.append(value)

        if ma_nguoi_dung is not None:
            ma_nguoi_dung = _validate_user_id(ma_nguoi_dung)
            add_all(self.repository.suggest_from_history(ma_nguoi_dung, prefix, limit))
        if prefix and len(results) < limit:
            add_all(self.repository.suggest_from_catalog(prefix, limit))
        return results
