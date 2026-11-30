
import pytest
from datetime import date, timedelta
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


# Địa điểm kiểm thử
DIA_DIEM = "Đà Nẵng"


# Test 1: Tìm kiếm với thông tin hợp lệ
def test_search_vehicles_success(client):
    ngay_nhan = date.today() + timedelta(days=10)
    ngay_tra = ngay_nhan + timedelta(days=2)

    response = client.get(
        "/api/vehicles/search"
        f"?ngay_nhan={ngay_nhan}"
        f"&ngay_tra={ngay_tra}"
        f"&dia_diem={DIA_DIEM}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert "total" in data
    assert "data" in data
    assert data["criteria"]["so_ngay_thue"] == 2
    assert data["criteria"]["dia_diem"] == DIA_DIEM


# Test 2: Bỏ trống thông tin tìm kiếm
def test_search_missing_parameters(client):
    response = client.get("/api/vehicles/search")

    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False


# Test 3: Ngày trả trước ngày nhận
def test_search_invalid_date_range(client):
    ngay_nhan = date.today() + timedelta(days=10)
    ngay_tra = ngay_nhan - timedelta(days=2)

    response = client.get(
        "/api/vehicles/search"
        f"?ngay_nhan={ngay_nhan}"
        f"&ngay_tra={ngay_tra}"
        f"&dia_diem={DIA_DIEM}"
    )

    assert response.status_code == 400


# Test 4: Sai định dạng ngày
def test_search_invalid_date_format(client):
    response = client.get(
        "/api/vehicles/search"
        "?ngay_nhan=10-12-2026"
        "&ngay_tra=12-12-2026"
        f"&dia_diem={DIA_DIEM}"
    )

    assert response.status_code == 400


# Test 5: Không cho phép ngày nhận trong quá khứ
def test_search_past_pickup_date(client):
    ngay_nhan = date.today() - timedelta(days=1)
    ngay_tra = date.today() + timedelta(days=1)

    response = client.get(
        "/api/vehicles/search"
        f"?ngay_nhan={ngay_nhan}"
        f"&ngay_tra={ngay_tra}"
        f"&dia_diem={DIA_DIEM}"
    )

    assert response.status_code == 400


# Test 6: Cho phép nhận và trả cùng ngày
def test_search_same_day(client):
    ngay = date.today() + timedelta(days=10)

    response = client.get(
        "/api/vehicles/search"
        f"?ngay_nhan={ngay}"
        f"&ngay_tra={ngay}"
        f"&dia_diem={DIA_DIEM}"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["criteria"]["so_ngay_thue"] == 1


# Test 7: Không cho phép bỏ trống địa điểm
def test_search_missing_location(client):
    ngay_nhan = date.today() + timedelta(days=10)
    ngay_tra = ngay_nhan + timedelta(days=2)

    response = client.get(
        "/api/vehicles/search"
        f"?ngay_nhan={ngay_nhan}"
        f"&ngay_tra={ngay_tra}"
    )

    assert response.status_code == 400


# Test 8: Không cho phép địa điểm không hợp lệ
def test_search_invalid_location(client):
    ngay_nhan = date.today() + timedelta(days=10)
    ngay_tra = ngay_nhan + timedelta(days=2)

    response = client.get(
        "/api/vehicles/search"
        f"?ngay_nhan={ngay_nhan}"
        f"&ngay_tra={ngay_tra}"
        "&dia_diem=Ha Noi"
    )

    assert response.status_code == 400


# Test 9: Tìm kiếm theo địa điểm Huế
def test_search_by_hue(client):
    ngay_nhan = date.today() + timedelta(days=10)
    ngay_tra = ngay_nhan + timedelta(days=2)

    response = client.get(
        "/api/vehicles/search"
        f"?ngay_nhan={ngay_nhan}"
        f"&ngay_tra={ngay_tra}"
        "&dia_diem=Huế"
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["criteria"]["dia_diem"] == "Huế"

    for vehicle in data["data"]:
        assert vehicle["dia_diem"].strip().lower() == "hue"
