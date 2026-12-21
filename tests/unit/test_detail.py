#Xem chi tiết xe có tồn tại/không tồn tại và chọn xe hợp lệ/không hợp lệ.
import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_view_vehicle_detail_success(client):
    """US06: Kiểm thử xem chi tiết xe có mã xe tồn tại (mã xe = 1)"""
    response = client.get("/vehicle/1?ngay_nhan=2026-11-30&ngay_tra=2026-12-06")
    assert response.status_code == 200
    assert "Toyota Vios G".encode("utf-8") in response.data


def test_view_vehicle_detail_not_found(client):
    """US06: Kiểm thử xem chi tiết xe không tồn tại (mã xe = 9999)"""
    response = client.get("/vehicle/9999")
    assert response.status_code == 404


def test_select_vehicle_success(client):
    """US08: Kiểm thử chọn xe hợp lệ"""
    response = client.post(
        "/vehicle/1/select",
        data={"ngay_nhan": "2026-11-30", "ngay_tra": "2026-12-06"},
        follow_redirects=True,
    )
    assert response.status_code == 200


def test_select_vehicle_not_found(client):
    """US08: Kiểm thử chọn xe không tồn tại"""
    response = client.post("/vehicle/9999/select")
    assert response.status_code == 404
