# Kiểm thử tìm xe theo ngày và địa điểm, dữ liệu thiếu/sai, và xe trùng lịch đặt hoặc bảo trì.
import pytest
from datetime import date, timedelta
from app import create_app, db
from app.models.don_dat_xe import DonDatXe
from app.services.availability_service import AvailabilityService
from app.repositories.xe_repository import XeRepository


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

# Test 10: Xe có đơn đặt trùng lịch
def test_vehicle_unavailable_when_booking_overlaps(monkeypatch):

    monkeypatch.setattr(
        XeRepository,
        "has_overlapping_booking",
        lambda *args: True
    )

    monkeypatch.setattr(
        XeRepository,
        "has_overlapping_maintenance",
        lambda *args: False
    )

    result = AvailabilityService.is_vehicle_available(
        1, "2026-12-10", "2026-12-12"
    )

    assert result is False


# Test 11: Xe có lịch bảo trì trùng
def test_vehicle_unavailable_when_maintenance_overlaps(monkeypatch):

    monkeypatch.setattr(
        XeRepository,
        "has_overlapping_booking",
        lambda *args: False
    )

    monkeypatch.setattr(
        XeRepository,
        "has_overlapping_maintenance",
        lambda *args: True
    )

    result = AvailabilityService.is_vehicle_available(
        1, "2026-12-10", "2026-12-12"
    )

    assert result is False


# Test 12: Xe không trùng lịch thuê và bảo trì
def test_vehicle_available_when_no_overlap(monkeypatch):

    monkeypatch.setattr(
        XeRepository,
        "has_overlapping_booking",
        lambda *args: False
    )

    monkeypatch.setattr(
        XeRepository,
        "has_overlapping_maintenance",
        lambda *args: False
    )

    result = AvailabilityService.is_vehicle_available(
        1, "2026-12-10", "2026-12-12"
    )

    assert result is True
# Test 13: Kiểm tra thực tế xe bị loại khi có đơn đặt trùng lịch
def test_search_excludes_vehicle_with_real_overlapping_booking():

    app = create_app()
    app.config["TESTING"] = True

    with app.app_context():

        # Tạo transaction để có thể hoàn tác dữ liệu thử
        transaction = db.session.begin_nested()

        try:
            # Lấy một xe đang hoạt động tại Đà Nẵng
            ma_xe = db.session.execute(db.text("""
                SELECT ma_xe
                FROM xe
                WHERE trang_thai = 'DANG_HOAT_DONG'
                  AND LOWER(TRIM(dia_diem)) = 'da nang'
                LIMIT 1
            """)).scalar()

            # Lấy một khách hàng có sẵn
            ma_khach_hang = db.session.execute(db.text("""
                SELECT ma_nguoi_dung
                FROM nguoi_dung
                LIMIT 1
            """)).scalar()

            assert ma_xe is not None
            assert ma_khach_hang is not None

            # Tạo khoảng thời gian thử trong tương lai
            ngay_nhan = date.today() + timedelta(days=30)
            ngay_tra = ngay_nhan + timedelta(days=2)

            # Tạo đơn đặt xe thử
            don_dat = DonDatXe(
                ma_khach_hang=ma_khach_hang,
                ma_xe=ma_xe,
                ngay_nhan=ngay_nhan,
                ngay_tra=ngay_tra,
                so_ngay_thue=2,
                don_gia_ngay=500000,
                tong_chi_phi=1000000,
                trang_thai_don="DA_XAC_NHAN"
            )

            db.session.add(don_dat)
            db.session.flush()

            # Gọi API tìm kiếm đúng khoảng thời gian vừa đặt
            with app.test_client() as client:
                response = client.get(
                    "/api/vehicles/search"
                    f"?ngay_nhan={ngay_nhan}"
                    f"&ngay_tra={ngay_tra}"
                    "&dia_diem=Đà Nẵng"
                )

            assert response.status_code == 200

            data = response.get_json()

            assert data["success"] is True

            # Xe vừa có đơn đặt không được xuất hiện
            danh_sach_ma_xe = [
                xe["ma_xe"] for xe in data["data"]
            ]

            assert ma_xe not in danh_sach_ma_xe

        finally:
            # Hoàn tác đơn đặt xe thử
            transaction.rollback()