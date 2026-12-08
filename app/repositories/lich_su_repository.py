"""LichSuRepository - truy cập dữ liệu cho F05 (Lịch sử tìm kiếm và gợi ý).

Chỉ chứa truy vấn SQL, không chứa nghiệp vụ (nghiệp vụ nằm ở HistoryService).
Bảng sử dụng (theo database/schema.sql):
    - LICH_SU_TIM_KIEM(ma_lich_su, ma_nguoi_dung, tu_khoa, dia_diem,
                       ngay_nhan, ngay_tra, tieu_chi_loc, thoi_gian_tim)
    - XE, LOAI_XE: chỉ đọc, dùng để gợi ý từ khóa.
"""

from datetime import date, datetime

from sqlalchemy import text


def _get_default_session():
    """Lấy db.session dùng chung của dự án.

    Sửa lại đường import ở đây nếu nhóm đặt `db` ở chỗ khác.
    """
    try:
        from app.models.base import db
    except ImportError:
        try:
            from app import db
        except ImportError as exc:
            raise RuntimeError(
                "Không tìm thấy `db`. Hãy truyền session vào "
                "LichSuRepository(session) hoặc sửa _get_default_session()."
            ) from exc
    return db.session


def _escape_like(value):
    """Escape ký tự đặc biệt của LIKE, dùng '!' làm ký tự escape (chạy được cả MySQL và SQLite)."""
    return value.replace("!", "!!").replace("%", "!%").replace("_", "!_")


def _to_dict(mapping):
    """Chuyển một dòng kết quả thành dict, ngày giờ -> chuỗi để dễ trả JSON."""
    row = dict(mapping)
    for key, value in row.items():
        if isinstance(value, datetime):
            row[key] = value.strftime("%Y-%m-%d %H:%M:%S")
        elif isinstance(value, date):
            row[key] = value.isoformat()
    return row


class LichSuRepository:
    """Truy vấn bảng LICH_SU_TIM_KIEM."""

    def __init__(self, session=None):
        self._session = session

    @property
    def session(self):
        if self._session is None:
            self._session = _get_default_session()
        return self._session

    # ------------------------------------------------------------------
    # Ghi dữ liệu
    # ------------------------------------------------------------------
    def add(self, ma_nguoi_dung, tu_khoa, dia_diem, ngay_nhan, ngay_tra, tieu_chi_loc):
        """Thêm một bản ghi lịch sử. Trả về ma_lich_su vừa tạo."""
        sql = text(
            """
            INSERT INTO LICH_SU_TIM_KIEM
                (ma_nguoi_dung, tu_khoa, dia_diem, ngay_nhan, ngay_tra, tieu_chi_loc)
            VALUES
                (:ma_nguoi_dung, :tu_khoa, :dia_diem, :ngay_nhan, :ngay_tra, :tieu_chi_loc)
            """
        )
        params = {
            "ma_nguoi_dung": ma_nguoi_dung,
            "tu_khoa": tu_khoa,
            "dia_diem": dia_diem,
            "ngay_nhan": ngay_nhan,
            "ngay_tra": ngay_tra,
            "tieu_chi_loc": tieu_chi_loc,
        }
        try:
            result = self.session.execute(sql, params)
            self.session.commit()
            return result.lastrowid
        except Exception:
            self.session.rollback()
            raise

    def touch(self, ma_lich_su):
        """Cập nhật thời gian tìm của một bản ghi thành hiện tại (đưa lên đầu danh sách)."""
        sql = text(
            "UPDATE LICH_SU_TIM_KIEM SET thoi_gian_tim = CURRENT_TIMESTAMP "
            "WHERE ma_lich_su = :ma_lich_su"
        )
        try:
            self.session.execute(sql, {"ma_lich_su": ma_lich_su})
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def delete(self, ma_lich_su, ma_nguoi_dung):
        """Xóa một bản ghi của đúng người dùng. Trả về True nếu có xóa."""
        sql = text(
            "DELETE FROM LICH_SU_TIM_KIEM "
            "WHERE ma_lich_su = :ma_lich_su AND ma_nguoi_dung = :ma_nguoi_dung"
        )
        try:
            result = self.session.execute(
                sql, {"ma_lich_su": ma_lich_su, "ma_nguoi_dung": ma_nguoi_dung}
            )
            self.session.commit()
            return result.rowcount > 0
        except Exception:
            self.session.rollback()
            raise

    def delete_all(self, ma_nguoi_dung):
        """Xóa toàn bộ lịch sử của người dùng. Trả về số bản ghi đã xóa."""
        sql = text("DELETE FROM LICH_SU_TIM_KIEM WHERE ma_nguoi_dung = :ma_nguoi_dung")
        try:
            result = self.session.execute(sql, {"ma_nguoi_dung": ma_nguoi_dung})
            self.session.commit()
            return result.rowcount
        except Exception:
            self.session.rollback()
            raise

    def prune(self, ma_nguoi_dung, keep):
        """Chỉ giữ lại `keep` bản ghi mới nhất của người dùng, xóa phần cũ hơn."""
        sql = text(
            """
            DELETE FROM LICH_SU_TIM_KIEM
            WHERE ma_nguoi_dung = :ma_nguoi_dung
              AND ma_lich_su NOT IN (
                  SELECT ma_lich_su FROM (
                      SELECT ma_lich_su
                      FROM LICH_SU_TIM_KIEM
                      WHERE ma_nguoi_dung = :ma_nguoi_dung
                      ORDER BY thoi_gian_tim DESC, ma_lich_su DESC
                      LIMIT :keep
                  ) AS gan_day
              )
            """
        )
        try:
            result = self.session.execute(
                sql, {"ma_nguoi_dung": ma_nguoi_dung, "keep": keep}
            )
            self.session.commit()
            return result.rowcount
        except Exception:
            self.session.rollback()
            raise

    # ------------------------------------------------------------------
    # Đọc dữ liệu
    # ------------------------------------------------------------------
    def get_recent(self, ma_nguoi_dung, limit):
        """Lấy các lịch sử gần nhất của người dùng (mới nhất trước)."""
        sql = text(
            """
            SELECT ma_lich_su, ma_nguoi_dung, tu_khoa, dia_diem,
                   ngay_nhan, ngay_tra, tieu_chi_loc, thoi_gian_tim
            FROM LICH_SU_TIM_KIEM
            WHERE ma_nguoi_dung = :ma_nguoi_dung
            ORDER BY thoi_gian_tim DESC, ma_lich_su DESC
            LIMIT :limit
            """
        )
        rows = self.session.execute(
            sql, {"ma_nguoi_dung": ma_nguoi_dung, "limit": limit}
        ).mappings().all()
        return [_to_dict(r) for r in rows]

    def get_by_id(self, ma_lich_su, ma_nguoi_dung):
        """Lấy một bản ghi của đúng người dùng. Trả về dict hoặc None."""
        sql = text(
            """
            SELECT ma_lich_su, ma_nguoi_dung, tu_khoa, dia_diem,
                   ngay_nhan, ngay_tra, tieu_chi_loc, thoi_gian_tim
            FROM LICH_SU_TIM_KIEM
            WHERE ma_lich_su = :ma_lich_su AND ma_nguoi_dung = :ma_nguoi_dung
            """
        )
        row = self.session.execute(
            sql, {"ma_lich_su": ma_lich_su, "ma_nguoi_dung": ma_nguoi_dung}
        ).mappings().first()
        return _to_dict(row) if row else None

    # ------------------------------------------------------------------
    # Gợi ý từ khóa
    # ------------------------------------------------------------------
    def suggest_from_history(self, ma_nguoi_dung, prefix, limit):
        """Gợi ý từ khóa người dùng đã tìm trước đó (không trùng, mới nhất trước)."""
        sql = text(
            """
            SELECT tu_khoa
            FROM LICH_SU_TIM_KIEM
            WHERE ma_nguoi_dung = :ma_nguoi_dung
              AND tu_khoa IS NOT NULL
              AND tu_khoa <> ''
              AND tu_khoa LIKE :pattern ESCAPE '!'
            GROUP BY tu_khoa
            ORDER BY MAX(thoi_gian_tim) DESC
            LIMIT :limit
            """
        )
        rows = self.session.execute(
            sql,
            {
                "ma_nguoi_dung": ma_nguoi_dung,
                "pattern": "%" + _escape_like(prefix) + "%",
                "limit": limit,
            },
        ).mappings().all()
        return [r["tu_khoa"] for r in rows]

    def suggest_from_catalog(self, prefix, limit):
        """Gợi ý từ dữ liệu xe: tên xe, hãng xe, loại xe và địa điểm."""
        sql = text(
            """
            SELECT ten_xe AS goi_y FROM XE
            WHERE trang_thai = 'DANG_HOAT_DONG' AND ten_xe LIKE :pattern ESCAPE '!'
            UNION
            SELECT hang_xe FROM XE
            WHERE trang_thai = 'DANG_HOAT_DONG' AND hang_xe LIKE :pattern ESCAPE '!'
            UNION
            SELECT dia_diem FROM XE
            WHERE trang_thai = 'DANG_HOAT_DONG' AND dia_diem LIKE :pattern ESCAPE '!'
            UNION
            SELECT ten_loai_xe FROM LOAI_XE
            WHERE ten_loai_xe LIKE :pattern ESCAPE '!'
            ORDER BY goi_y
            LIMIT :limit
            """
        )
        rows = self.session.execute(
            sql, {"pattern": "%" + _escape_like(prefix) + "%", "limit": limit}
        ).mappings().all()
        return [r["goi_y"] for r in rows]
