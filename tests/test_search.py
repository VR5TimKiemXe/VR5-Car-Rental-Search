
import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


# Test 1: Tìm kiếm với thông tin hợp lệ
def test_search_vehicles_success(client):
    response = client.get(
        "/api/vehicles/search"
        "?dia_diem=Da%20Nang"
        "&ngay_nhan=2026-12-10"
        "&ngay_tra=2026-12-12"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert "total" in data
    assert "data" in data


# Test 2: Bỏ trống thông tin
def test_search_missing_parameters(client):
    response = client.get("/api/vehicles/search")

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False


# Test 3: Ngày trả trước ngày nhận
def test_search_invalid_date_range(client):
    response = client.get(
        "/api/vehicles/search"
        "?dia_diem=Da%20Nang"
        "&ngay_nhan=2026-12-12"
        "&ngay_tra=2026-12-10"
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False


# Test 4: Sai định dạng ngày
def test_search_invalid_date_format(client):
    response = client.get(
        "/api/vehicles/search"
        "?dia_diem=Da%20Nang"
        "&ngay_nhan=10-12-2026"
        "&ngay_tra=12-12-2026"
    )

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
