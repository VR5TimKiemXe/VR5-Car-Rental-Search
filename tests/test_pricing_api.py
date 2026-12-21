#iểm thử API tính giá thuê, gồm dữ liệu hợp lệ, ngày sai/thiếu, mã xe không hợp lệ và lỗi hệ thống.
import os
import pytest
from datetime import date, timedelta
from decimal import Decimal

from app import create_app, db
from app.repositories.xe_repository import XeRepository

# ==================================================
# F03 - INTEGRATION TEST PRICING API
# ==================================================

API_URL = "/api/pricing/calculate"
MA_XE_TEST = 1
DON_GIA_TEST = Decimal("500000.00")

@pytest.fixture
def client():
    """Khởi tạo Flask Test Client và kiểm tra database."""
    app = create_app()
    app.config["TESTING"] = True

    test_db_name = os.getenv("TEST_DB_NAME")

    assert test_db_name, (
        "Vui lòng cấu hình TEST_DB_NAME trong file .env"
    )

    with app.app_context():
        database = db.session.execute(
            db.text("SELECT DATABASE()")
        ).scalar()

        assert database == test_db_name, (
            f"Database hiện tại: {database}. "
            f"Database kiểm thử yêu cầu: {test_db_name}"
        )

    with app.test_client() as client:
        yield client


@pytest.fixture
def du_lieu_thue_chuan():
    """Chuẩn bị dữ liệu thuê xe hợp lệ."""
    ngay_nhan = date.today() + timedelta(days=3)
    ngay_tra = ngay_nhan + timedelta(days=3)

    return {
        "ma_xe": MA_XE_TEST,
        "ngay_nhan": ngay_nhan.isoformat(),
        "ngay_tra": ngay_tra.isoformat()
    }


# IT-F03-01: Tính chi phí thuê 3 ngày
def test_api_calculate_pricing_success(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["data"]["ma_xe"] == MA_XE_TEST
    assert data["data"]["so_ngay_thue"] == 3

    assert Decimal(
        data["data"]["don_gia_ngay"]
    ) == DON_GIA_TEST

    assert Decimal(
        data["data"]["tong_chi_phi"]
    ) == Decimal("1500000.00")


# IT-F03-02: Tính lại chi phí khi thay đổi ngày
def test_api_recalculate_pricing(
    client, du_lieu_thue_chuan
):

    # Arrange
    params_cu = du_lieu_thue_chuan.copy()
    params_moi = params_cu.copy()

    ngay_nhan_moi = (
        date.fromisoformat(params_cu["ngay_nhan"])
        + timedelta(days=1)
    )

    ngay_tra_moi = ngay_nhan_moi + timedelta(days=4)

    params_moi["ngay_nhan"] = ngay_nhan_moi.isoformat()
    params_moi["ngay_tra"] = ngay_tra_moi.isoformat()

    # Act
    response_cu = client.get(
        API_URL, query_string=params_cu
    )

    response_moi = client.get(
        API_URL, query_string=params_moi
    )

    # Assert
    assert response_cu.status_code == 200
    assert response_moi.status_code == 200

    data_cu = response_cu.get_json()
    data_moi = response_moi.get_json()

    assert data_cu["success"] is True
    assert data_moi["success"] is True

    assert data_cu["data"]["so_ngay_thue"] == 3
    assert data_moi["data"]["so_ngay_thue"] == 4

    assert Decimal(
        data_cu["data"]["tong_chi_phi"]
    ) == Decimal("1500000.00")

    assert Decimal(
        data_moi["data"]["tong_chi_phi"]
    ) == Decimal("2000000.00")


# IT-F03-03: Nhận và trả xe cùng ngày
def test_api_same_day_rental(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params["ngay_tra"] = params["ngay_nhan"]

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 200

    data = response.get_json()

    assert data["success"] is True
    assert data["data"]["so_ngay_thue"] == 1

    assert Decimal(
        data["data"]["tong_chi_phi"]
    ) == DON_GIA_TEST


# IT-F03-04: Thiếu ngày nhận
def test_api_missing_pickup_date(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params.pop("ngay_nhan")

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == (
        "Vui lòng chọn ngày nhận và ngày trả xe"
    )


# IT-F03-05: Thiếu ngày trả
def test_api_missing_return_date(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params.pop("ngay_tra")

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == (
        "Vui lòng chọn ngày nhận và ngày trả xe"
    )


# IT-F03-06: Sai định dạng ngày
def test_api_invalid_date_format(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params["ngay_nhan"] = "10-12-2026"

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == (
        "Ngày phải có định dạng YYYY-MM-DD"
    )


# IT-F03-07: Ngày trả trước ngày nhận
def test_api_invalid_date_range(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()

    params["ngay_nhan"], params["ngay_tra"] = (
        params["ngay_tra"],
        params["ngay_nhan"]
    )

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == (
        "Ngày trả phải lớn hơn hoặc bằng ngày nhận"
    )


# IT-F03-08: Ngày nhận trong quá khứ
def test_api_past_pickup_date(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()

    params["ngay_nhan"] = (
        date.today() - timedelta(days=1)
    ).isoformat()

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == (
        "Ngày nhận xe không được nhỏ hơn ngày hiện tại"
    )


# IT-F03-09: Thiếu mã xe
def test_api_missing_vehicle_id(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params.pop("ma_xe")

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == "Mã xe không hợp lệ"


# IT-F03-10: Mã xe không phải số
def test_api_invalid_vehicle_id(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params["ma_xe"] = "abc"

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == "Mã xe không hợp lệ"


# IT-F03-11: Mã xe bằng 0
def test_api_zero_vehicle_id(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params["ma_xe"] = 0

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 400

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == "Mã xe không hợp lệ"


# IT-F03-12: Xe không tồn tại
def test_api_vehicle_not_found(
    client, du_lieu_thue_chuan
):

    # Arrange
    params = du_lieu_thue_chuan.copy()
    params["ma_xe"] = 999999

    # Act
    response = client.get(API_URL, query_string=params)

    # Assert
    assert response.status_code == 404

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == "Không tìm thấy xe"

# IT-F03-13: Kiểm tra xử lý lỗi hệ thống
def test_api_internal_server_error(
    client, du_lieu_thue_chuan, monkeypatch
):

    # Arrange
    params = du_lieu_thue_chuan.copy()

    def mock_database_error(ma_xe):
        raise RuntimeError("Simulated database error")

    monkeypatch.setattr(
        XeRepository,
        "get_daily_price",
        staticmethod(mock_database_error)
    )

    # Act
    response = client.get(
        API_URL, query_string=params
    )

    # Assert
    assert response.status_code == 500

    data = response.get_json()

    assert data["success"] is False
    assert data["message"] == "Đã xảy ra lỗi hệ thống"
