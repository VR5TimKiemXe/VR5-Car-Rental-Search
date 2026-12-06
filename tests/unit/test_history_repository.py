"""Kiểm thử LichSuRepository với SQLite trong bộ nhớ (bỏ qua nếu chưa cài SQLAlchemy)."""

import pytest

sqlalchemy = pytest.importorskip("sqlalchemy")

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from app.repositories.lich_su_repository import LichSuRepository

DDL = [
    """CREATE TABLE LICH_SU_TIM_KIEM (
        ma_lich_su INTEGER PRIMARY KEY AUTOINCREMENT,
        ma_nguoi_dung INTEGER NOT NULL,
        tu_khoa VARCHAR(255), dia_diem VARCHAR(255),
        ngay_nhan DATE, ngay_tra DATE, tieu_chi_loc VARCHAR(500),
        thoi_gian_tim DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP)""",
    """CREATE TABLE LOAI_XE (ma_loai_xe INTEGER PRIMARY KEY, ten_loai_xe VARCHAR(100))""",
    """CREATE TABLE XE (
        ma_xe INTEGER PRIMARY KEY, ten_xe VARCHAR(150), hang_xe VARCHAR(100),
        dia_diem VARCHAR(255), trang_thai VARCHAR(50))""",
    "INSERT INTO LOAI_XE VALUES (1, 'Sedan'), (2, 'SUV')",
    """INSERT INTO XE VALUES
        (1, 'Toyota Vios G', 'Toyota', 'Da Nang', 'DANG_HOAT_DONG'),
        (2, 'Toyota Innova', 'Toyota', 'Da Nang', 'DANG_HOAT_DONG'),
        (3, 'Mazda 3', 'Mazda', 'Da Nang', 'NGUNG_HOAT_DONG'),
        (4, 'Honda City', 'Honda', 'Hue', 'DANG_HOAT_DONG')""",
]


def make_repo():
    engine = create_engine("sqlite://")
    with engine.begin() as conn:
        for statement in DDL:
            conn.execute(text(statement))
    return LichSuRepository(Session(engine))


def test_add_va_get_recent():
    repo = make_repo()
    id1 = repo.add(4, "Toyota", "Da Nang", "2026-12-10", "2026-12-13", "Gia 500000")
    id2 = repo.add(4, "SUV", None, None, None, None)
    repo.add(5, "Hyundai", "Hue", None, None, None)
    items = repo.get_recent(4, 10)
    assert [i["ma_lich_su"] for i in items] == [id2, id1]       # mới nhất trước
    assert items[1]["ngay_nhan"] == "2026-12-10"
    assert len(repo.get_recent(4, 1)) == 1


def test_get_by_id_dung_chu_so_huu():
    repo = make_repo()
    new_id = repo.add(4, "Toyota", None, None, None, None)
    assert repo.get_by_id(new_id, 4)["tu_khoa"] == "Toyota"
    assert repo.get_by_id(new_id, 5) is None


def test_delete_va_delete_all():
    repo = make_repo()
    a = repo.add(4, "A", None, None, None, None)
    repo.add(4, "B", None, None, None, None)
    repo.add(5, "C", None, None, None, None)
    assert repo.delete(a, 5) is False       # không xóa được của người khác
    assert repo.delete(a, 4) is True
    assert repo.delete_all(4) == 1
    assert len(repo.get_recent(5, 10)) == 1


def test_prune_chi_giu_so_moi_nhat():
    repo = make_repo()
    ids = [repo.add(4, f"xe {i}", None, None, None, None) for i in range(5)]
    repo.add(5, "khac", None, None, None, None)
    repo.prune(4, 2)
    assert [i["ma_lich_su"] for i in repo.get_recent(4, 10)] == [ids[4], ids[3]]
    assert len(repo.get_recent(5, 10)) == 1


def test_suggest_from_history():
    repo = make_repo()
    repo.add(4, "Toyota", None, None, None, None)
    repo.add(4, "Toyota", None, None, None, None)     # trùng -> chỉ trả một lần
    repo.add(4, "Toyota Camry", None, None, None, None)
    repo.add(4, None, "Da Nang", None, None, None)    # không có từ khóa -> bỏ qua
    repo.add(5, "Toyota Corolla", None, None, None, None)
    assert repo.suggest_from_history(4, "toy", 10) == ["Toyota Camry", "Toyota"]
    assert len(repo.suggest_from_history(4, "", 10)) == 2


def test_suggest_from_history_ky_tu_dac_biet():
    repo = make_repo()
    repo.add(4, "100%", None, None, None, None)
    repo.add(4, "Toyota", None, None, None, None)
    assert repo.suggest_from_history(4, "%", 10) == ["100%"]   # '%' không bị hiểu là ký tự đại diện
    assert repo.suggest_from_history(4, "_", 10) == []


def test_suggest_from_catalog():
    repo = make_repo()
    assert repo.suggest_from_catalog("toy", 10) == ["Toyota", "Toyota Innova", "Toyota Vios G"]
    assert repo.suggest_from_catalog("mazda", 10) == []      # xe ngừng hoạt động không được gợi ý
    assert "SUV" in repo.suggest_from_catalog("su", 10)       # loại xe
    assert "Hue" in repo.suggest_from_catalog("hu", 10)       # địa điểm
    assert len(repo.suggest_from_catalog("a", 2)) == 2
