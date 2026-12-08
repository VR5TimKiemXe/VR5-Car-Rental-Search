"""Kiểm thử đơn vị HistoryService (US02) - dùng repository giả, không cần database."""

from datetime import date

import pytest

from app.services.history_service import (
    MAX_HISTORY_PER_USER,
    HistoryNotFoundError,
    HistoryService,
    HistoryValidationError,
)


class FakeRepository:
    """Repository giả lưu trong bộ nhớ, cùng giao diện với LichSuRepository."""

    def __init__(self):
        self.rows = []
        self.next_id = 1
        self.tick = 0
        self.catalog = ["Toyota Vios G", "Toyota", "Toyota Innova", "Da Nang", "SUV"]

    def add(self, ma_nguoi_dung, tu_khoa, dia_diem, ngay_nhan, ngay_tra, tieu_chi_loc):
        self.tick += 1
        row = {
            "ma_lich_su": self.next_id,
            "ma_nguoi_dung": ma_nguoi_dung,
            "tu_khoa": tu_khoa,
            "dia_diem": dia_diem,
            "ngay_nhan": ngay_nhan,
            "ngay_tra": ngay_tra,
            "tieu_chi_loc": tieu_chi_loc,
            "thoi_gian_tim": self.tick,
        }
        self.next_id += 1
        self.rows.append(row)
        return row["ma_lich_su"]

    def touch(self, ma_lich_su):
        self.tick += 1
        for row in self.rows:
            if row["ma_lich_su"] == ma_lich_su:
                row["thoi_gian_tim"] = self.tick

    def delete(self, ma_lich_su, ma_nguoi_dung):
        before = len(self.rows)
        self.rows = [
            r for r in self.rows
            if not (r["ma_lich_su"] == ma_lich_su and r["ma_nguoi_dung"] == ma_nguoi_dung)
        ]
        return len(self.rows) < before

    def delete_all(self, ma_nguoi_dung):
        before = len(self.rows)
        self.rows = [r for r in self.rows if r["ma_nguoi_dung"] != ma_nguoi_dung]
        return before - len(self.rows)

    def prune(self, ma_nguoi_dung, keep):
        mine = sorted(
            (r for r in self.rows if r["ma_nguoi_dung"] == ma_nguoi_dung),
            key=lambda r: (r["thoi_gian_tim"], r["ma_lich_su"]),
            reverse=True,
        )
        drop = {r["ma_lich_su"] for r in mine[keep:]}
        self.rows = [r for r in self.rows if r["ma_lich_su"] not in drop]

    def get_recent(self, ma_nguoi_dung, limit):
        mine = [dict(r) for r in self.rows if r["ma_nguoi_dung"] == ma_nguoi_dung]
        mine.sort(key=lambda r: (r["thoi_gian_tim"], r["ma_lich_su"]), reverse=True)
        return mine[:limit]

    def get_by_id(self, ma_lich_su, ma_nguoi_dung):
        for r in self.rows:
            if r["ma_lich_su"] == ma_lich_su and r["ma_nguoi_dung"] == ma_nguoi_dung:
                return dict(r)
        return None

    def suggest_from_history(self, ma_nguoi_dung, prefix, limit):
        found = []
        for r in self.get_recent(ma_nguoi_dung, 1000):
            kw = r["tu_khoa"]
            if kw and prefix.lower() in kw.lower() and kw not in found:
                found.append(kw)
        return found[:limit]

    def suggest_from_catalog(self, prefix, limit):
        return [c for c in self.catalog if prefix.lower() in c.lower()][:limit]


def make_service():
    return HistoryService(FakeRepository())


# ---------------- Lưu lịch sử ----------------
def test_save_search_thanh_cong():
    service = make_service()
    result = service.save_search(
        4, tu_khoa="  Toyota  ", dia_diem="Da Nang",
        ngay_nhan="2026-12-10", ngay_tra="2026-12-13", tieu_chi_loc="Loai xe SUV",
    )
    assert result["moi"] is True
    items = service.get_history(4)
    assert len(items) == 1
    assert items[0]["tu_khoa"] == "Toyota"            # đã bỏ khoảng trắng thừa
    assert items[0]["ngay_nhan"] == "2026-12-10"
    assert "10/12/2026" in items[0]["tom_tat"]


def test_save_search_thieu_tu_khoa_va_dia_diem():
    service = make_service()
    with pytest.raises(HistoryValidationError):
        service.save_search(4, tu_khoa="   ", dia_diem=None)


def test_save_search_ngay_tra_truoc_ngay_nhan():
    service = make_service()
    with pytest.raises(HistoryValidationError):
        service.save_search(4, tu_khoa="Toyota", ngay_nhan="2026-12-13", ngay_tra="2026-12-10")


def test_save_search_nhan_va_tra_cung_ngay_hop_le():
    service = make_service()
    result = service.save_search(4, tu_khoa="Toyota", ngay_nhan="2026-12-13", ngay_tra="2026-12-13")
    assert result["moi"] is True


def test_save_search_ngay_sai_dinh_dang():
    service = make_service()
    with pytest.raises(HistoryValidationError):
        service.save_search(4, tu_khoa="Toyota", ngay_nhan="13/12/2026")


def test_save_search_ma_nguoi_dung_khong_hop_le():
    service = make_service()
    for bad in (None, "abc", 0, -1):
        with pytest.raises(HistoryValidationError):
            service.save_search(bad, tu_khoa="Toyota")


def test_save_search_trung_thi_khong_them_moi():
    service = make_service()
    first = service.save_search(4, tu_khoa="Toyota", dia_diem="Da Nang")
    service.save_search(4, tu_khoa="Honda")
    again = service.save_search(4, tu_khoa="toyota ", dia_diem="Da Nang")  # khác hoa/thường -> khác
    assert first["moi"] is True and again["moi"] is True

    same = service.save_search(4, tu_khoa="Toyota", dia_diem="Da Nang")
    assert same["moi"] is False
    assert same["ma_lich_su"] == first["ma_lich_su"]
    # mục trùng được đưa lên đầu danh sách
    assert service.get_history(4)[0]["ma_lich_su"] == first["ma_lich_su"]


def test_save_search_chi_giu_toi_da_so_luong():
    service = make_service()
    for i in range(MAX_HISTORY_PER_USER + 5):
        service.save_search(4, tu_khoa=f"xe {i}")
    items = service.get_history(4, limit=1000)
    assert len(items) == MAX_HISTORY_PER_USER
    assert items[0]["tu_khoa"] == f"xe {MAX_HISTORY_PER_USER + 4}"  # mới nhất còn lại


def test_tieu_chi_loc_dang_dict():
    service = make_service()
    service.save_search(4, tu_khoa="SUV", tieu_chi_loc={"loai_xe": "SUV", "so_cho": 7, "rong": ""})
    assert service.get_history(4)[0]["tieu_chi_loc"] == "loai_xe: SUV; so_cho: 7"


# ---------------- Xem lịch sử ----------------
def test_get_history_moi_nhat_truoc_va_chi_cua_minh():
    service = make_service()
    service.save_search(4, tu_khoa="A")
    service.save_search(5, tu_khoa="B")
    service.save_search(4, tu_khoa="C")
    items = service.get_history(4)
    assert [i["tu_khoa"] for i in items] == ["C", "A"]


def test_get_history_gioi_han_limit():
    service = make_service()
    for i in range(5):
        service.save_search(4, tu_khoa=f"xe {i}")
    assert len(service.get_history(4, limit=2)) == 2
    assert len(service.get_history(4, limit="abc")) == 5   # limit sai -> dùng mặc định
    assert len(service.get_history(4, limit=0)) == 1       # tối thiểu 1


# ---------------- Dùng lại điều kiện cũ ----------------
def test_reuse_search_giu_nguyen_ngay_con_han():
    service = make_service()
    saved = service.save_search(
        4, tu_khoa="Toyota", dia_diem="Da Nang", ngay_nhan="2026-12-10", ngay_tra="2026-12-13"
    )
    result = service.reuse_search(saved["ma_lich_su"], 4, today=date(2026, 12, 6))
    assert result["ngay_het_han"] is False
    assert result["dieu_kien"]["ngay_nhan"] == "2026-12-10"
    assert result["dieu_kien"]["tu_khoa"] == "Toyota"


def test_reuse_search_bo_ngay_da_qua():
    service = make_service()
    saved = service.save_search(
        4, tu_khoa="Toyota", ngay_nhan="2026-12-10", ngay_tra="2026-12-13"
    )
    result = service.reuse_search(saved["ma_lich_su"], 4, today=date(2026, 12, 20))
    assert result["ngay_het_han"] is True
    assert result["dieu_kien"]["ngay_nhan"] is None
    assert result["dieu_kien"]["ngay_tra"] is None
    assert result["dieu_kien"]["tu_khoa"] == "Toyota"
    assert result["thong_bao"]


def test_reuse_search_khong_dung_cua_nguoi_khac():
    service = make_service()
    saved = service.save_search(4, tu_khoa="Toyota")
    with pytest.raises(HistoryNotFoundError):
        service.reuse_search(saved["ma_lich_su"], 5)
    with pytest.raises(HistoryNotFoundError):
        service.reuse_search(9999, 4)


# ---------------- Xóa lịch sử ----------------
def test_delete_item():
    service = make_service()
    saved = service.save_search(4, tu_khoa="Toyota")
    with pytest.raises(HistoryNotFoundError):
        service.delete_item(saved["ma_lich_su"], 5)          # không xóa được của người khác
    service.delete_item(saved["ma_lich_su"], 4)
    assert service.get_history(4) == []
    with pytest.raises(HistoryNotFoundError):
        service.delete_item(saved["ma_lich_su"], 4)          # đã xóa rồi


def test_clear_history_chi_xoa_cua_minh():
    service = make_service()
    service.save_search(4, tu_khoa="A")
    service.save_search(4, tu_khoa="B")
    service.save_search(5, tu_khoa="C")
    assert service.clear_history(4) == 2
    assert service.get_history(4) == []
    assert len(service.get_history(5)) == 1


# ---------------- Gợi ý từ khóa ----------------
def test_suggest_uu_tien_lich_su_va_khong_trung():
    service = make_service()
    service.save_search(4, tu_khoa="Toyota")
    service.save_search(4, tu_khoa="Toyota Camry")
    result = service.suggest_keywords("toy", ma_nguoi_dung=4)
    assert result[:2] == ["Toyota Camry", "Toyota"]       # lịch sử cá nhân, mới nhất trước
    assert result.count("Toyota") == 1                    # "Toyota" từ danh mục không bị lặp
    assert "Toyota Vios G" in result and "Toyota Innova" in result


def test_suggest_khong_co_nguoi_dung_chi_goi_y_danh_muc():
    service = make_service()
    assert service.suggest_keywords("suv") == ["SUV"]


def test_suggest_chuoi_rong():
    service = make_service()
    assert service.suggest_keywords("") == []                       # chưa đăng nhập, chưa gõ gì
    service.save_search(4, tu_khoa="Toyota")
    assert service.suggest_keywords("", ma_nguoi_dung=4) == ["Toyota"]   # chỉ từ khóa gần đây


def test_suggest_gioi_han_so_luong():
    service = make_service()
    assert len(service.suggest_keywords("a", limit=1)) <= 1
