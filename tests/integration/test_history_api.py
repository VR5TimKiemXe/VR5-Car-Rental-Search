"""Kiểm thử API lịch sử (US02) bằng Flask test client, dùng service với repository giả."""

import pytest

pytest.importorskip("flask")

from flask import Flask

from app.controllers import history_controller
from app.controllers.history_controller import HistoryController, history_bp
from app.services.history_service import HistoryService
from tests.unit.test_history_service import FakeRepository


def make_client():
    history_controller._controller = HistoryController(HistoryService(FakeRepository()))
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.secret_key = "test"
    app.register_blueprint(history_bp)
    return app.test_client()


def test_luu_xem_dung_lai_xoa():
    client = make_client()

    r = client.post("/api/history", json={
        "ma_nguoi_dung": 4, "tu_khoa": "Toyota", "dia_diem": "Da Nang",
        "ngay_nhan": "2099-12-10", "ngay_tra": "2099-12-13",
    })
    assert r.status_code == 201
    ma = r.get_json()["data"]["ma_lich_su"]

    r = client.get("/api/history?ma_nguoi_dung=4")
    assert r.status_code == 200
    assert r.get_json()["data"][0]["tu_khoa"] == "Toyota"

    r = client.get(f"/api/history/{ma}/reuse?ma_nguoi_dung=4")
    data = r.get_json()["data"]
    assert r.status_code == 200
    assert data["url"].startswith("/search?")
    assert "tu_khoa=Toyota" in data["url"]

    assert client.delete(f"/api/history/{ma}?ma_nguoi_dung=4").status_code == 200
    assert client.delete(f"/api/history/{ma}?ma_nguoi_dung=4").status_code == 404


def test_loi_du_lieu_tra_400():
    client = make_client()
    r = client.post("/api/history", json={"ma_nguoi_dung": 4})            # thiếu từ khóa và địa điểm
    assert r.status_code == 400 and r.get_json()["success"] is False
    assert client.get("/api/history").status_code == 400                    # thiếu mã người dùng


def test_luu_trung_tra_200():
    client = make_client()
    body = {"ma_nguoi_dung": 4, "tu_khoa": "Toyota"}
    assert client.post("/api/history", json=body).status_code == 201
    assert client.post("/api/history", json=body).status_code == 200


def test_xoa_toan_bo_va_goi_y():
    client = make_client()
    client.post("/api/history", json={"ma_nguoi_dung": 4, "tu_khoa": "Toyota"})
    r = client.get("/api/history/suggestions?q=toy&ma_nguoi_dung=4")
    assert r.get_json()["data"][0] == "Toyota"
    r = client.get("/api/history/suggestions?q=suv")                         # không cần đăng nhập
    assert r.get_json()["data"] == ["SUV"]
    r = client.delete("/api/history?ma_nguoi_dung=4")
    assert r.get_json()["data"]["da_xoa"] == 1
