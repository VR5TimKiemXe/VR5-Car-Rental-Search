#Kiểm tra logic tính số ngày và tổng tiền, cùng các trường hợp ngày/đơn giá không hợp lệ.
import pytest
from datetime import date, timedelta
from decimal import Decimal

from app.services.pricing_service import PricingService


# ==================================================
# F03 - UNIT TEST PRICING SERVICE
# Test Case chính: TC19, TC20, TC21
# ==================================================


@pytest.fixture
def ngay_thue_chuan():
    """Chuẩn bị khoảng thời gian thuê xe hợp lệ."""
    ngay_nhan = date.today() + timedelta(days=3)
    ngay_tra = ngay_nhan + timedelta(days=3)

    return ngay_nhan.isoformat(), ngay_tra.isoformat()


# TC19: Kiểm tra tính số ngày thuê
def test_tc19_calculate_rental_days(ngay_thue_chuan):

    # Arrange
    ngay_nhan, ngay_tra = ngay_thue_chuan
    expected = 3

    # Act
    actual = PricingService.calculate_rental_days(
        ngay_nhan,
        ngay_tra
    )

    # Assert
    assert actual == expected


# TC20: Kiểm tra tính tổng chi phí thuê xe
def test_tc20_calculate_total_cost():

    # Arrange
    so_ngay_thue = 3
    don_gia_ngay = Decimal("500000.00")
    expected = Decimal("1500000.00")

    # Act
    actual = PricingService.calculate_total_cost(
        so_ngay_thue,
        don_gia_ngay
    )

    # Assert
    assert actual == expected


# TC21: Kiểm tra cập nhật chi phí khi thay đổi ngày thuê
def test_tc21_recalculate_cost_when_dates_change(
    ngay_thue_chuan
):

    # Arrange
    ngay_nhan_cu, ngay_tra_cu = ngay_thue_chuan

    ngay_nhan_moi = (
        date.fromisoformat(ngay_nhan_cu)
        + timedelta(days=1)
    ).isoformat()

    ngay_tra_moi = (
        date.fromisoformat(ngay_nhan_moi)
        + timedelta(days=4)
    ).isoformat()

    don_gia_ngay = Decimal("500000.00")

    # Act
    ket_qua_cu = PricingService.calculate_pricing(
        ngay_nhan_cu,
        ngay_tra_cu,
        don_gia_ngay
    )

    ket_qua_moi = PricingService.calculate_pricing(
        ngay_nhan_moi,
        ngay_tra_moi,
        don_gia_ngay
    )

    # Assert
    assert ket_qua_cu["so_ngay_thue"] == 3
    assert ket_qua_cu["don_gia_ngay"] == don_gia_ngay
    assert ket_qua_cu["tong_chi_phi"] == Decimal("1500000.00")

    assert ket_qua_moi["so_ngay_thue"] == 4
    assert ket_qua_moi["don_gia_ngay"] == don_gia_ngay
    assert ket_qua_moi["tong_chi_phi"] == Decimal("2000000.00")

# ==================================================
# F03 - UNIT TEST LUỒNG LỖI VÀ GIÁ TRỊ BIÊN
# ==================================================


# UT-F03-04: Nhận và trả xe cùng ngày
def test_same_day_rental():

    # Arrange
    ngay = (date.today() + timedelta(days=3)).isoformat()

    # Act
    actual = PricingService.calculate_rental_days(ngay, ngay)

    # Assert
    assert actual == 1


# UT-F03-05: Thiếu ngày nhận
def test_missing_pickup_date(ngay_thue_chuan):

    # Arrange
    _, ngay_tra = ngay_thue_chuan

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Vui lòng chọn ngày nhận và ngày trả xe"
    ):
        PricingService.calculate_rental_days("", ngay_tra)


# UT-F03-06: Thiếu ngày trả
def test_missing_return_date(ngay_thue_chuan):

    # Arrange
    ngay_nhan, _ = ngay_thue_chuan

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Vui lòng chọn ngày nhận và ngày trả xe"
    ):
        PricingService.calculate_rental_days(ngay_nhan, "")


# UT-F03-07: Ngày sai định dạng
def test_invalid_date_format(ngay_thue_chuan):

    # Arrange
    _, ngay_tra = ngay_thue_chuan
    ngay_nhan = "10-12-2026"

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Ngày phải có định dạng YYYY-MM-DD"
    ):
        PricingService.calculate_rental_days(
            ngay_nhan,
            ngay_tra
        )


# UT-F03-08: Ngày trả trước ngày nhận
def test_return_date_before_pickup(ngay_thue_chuan):

    # Arrange
    ngay_nhan, ngay_tra = ngay_thue_chuan

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Ngày trả phải lớn hơn hoặc bằng ngày nhận"
    ):
        PricingService.calculate_rental_days(
            ngay_tra,
            ngay_nhan
        )


# UT-F03-09: Ngày nhận trong quá khứ
def test_pickup_date_in_past():

    # Arrange
    ngay_nhan = (
        date.today() - timedelta(days=1)
    ).isoformat()

    ngay_tra = (
        date.today() + timedelta(days=3)
    ).isoformat()

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Ngày nhận xe không được nhỏ hơn ngày hiện tại"
    ):
        PricingService.calculate_rental_days(
            ngay_nhan,
            ngay_tra
        )


# UT-F03-10: Số ngày thuê bằng 0
def test_zero_rental_days():

    # Arrange
    so_ngay_thue = 0
    don_gia_ngay = Decimal("500000.00")

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Số ngày thuê phải là số nguyên dương"
    ):
        PricingService.calculate_total_cost(
            so_ngay_thue,
            don_gia_ngay
        )


# UT-F03-11: Số ngày thuê âm
def test_negative_rental_days():

    # Arrange
    so_ngay_thue = -3
    don_gia_ngay = Decimal("500000.00")

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Số ngày thuê phải là số nguyên dương"
    ):
        PricingService.calculate_total_cost(
            so_ngay_thue,
            don_gia_ngay
        )


# UT-F03-12: Số ngày thuê không nguyên
def test_non_integer_rental_days():

    # Arrange
    so_ngay_thue = 2.5
    don_gia_ngay = Decimal("500000.00")

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Số ngày thuê phải là số nguyên dương"
    ):
        PricingService.calculate_total_cost(
            so_ngay_thue,
            don_gia_ngay
        )


# UT-F03-13: Đơn giá âm
def test_negative_daily_price():

    # Arrange
    so_ngay_thue = 3
    don_gia_ngay = Decimal("-500000.00")

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Đơn giá thuê không được nhỏ hơn 0"
    ):
        PricingService.calculate_total_cost(
            so_ngay_thue,
            don_gia_ngay
        )


# UT-F03-14: Đơn giá bằng 0
def test_zero_daily_price():

    # Arrange
    so_ngay_thue = 3
    don_gia_ngay = Decimal("0.00")
    expected = Decimal("0.00")

    # Act
    actual = PricingService.calculate_total_cost(
        so_ngay_thue,
        don_gia_ngay
    )

    # Assert
    assert actual == expected


# UT-F03-15: Đơn giá không hợp lệ
def test_invalid_daily_price():

    # Arrange
    so_ngay_thue = 3
    don_gia_ngay = "abc"

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Đơn giá thuê không hợp lệ"
    ):
        PricingService.calculate_total_cost(
            so_ngay_thue,
            don_gia_ngay
        )


# UT-F03-16: Đơn giá NaN
def test_nan_daily_price():

    # Arrange
    so_ngay_thue = 3
    don_gia_ngay = Decimal("NaN")

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Đơn giá thuê không hợp lệ"
    ):
        PricingService.calculate_total_cost(
            so_ngay_thue,
            don_gia_ngay
        )


# UT-F03-17: Đơn giá vô cực
def test_infinite_daily_price():

    # Arrange
    so_ngay_thue = 3
    don_gia_ngay = Decimal("Infinity")

    # Act & Assert
    with pytest.raises(
        ValueError,
        match="Đơn giá thuê không hợp lệ"
    ):
        PricingService.calculate_total_cost(
            so_ngay_thue,
            don_gia_ngay
        )


# UT-F03-18: Đơn giá có phần thập phân
def test_decimal_daily_price():

    # Arrange
    so_ngay_thue = 3
    don_gia_ngay = Decimal("500000.25")
    expected = Decimal("1500000.75")

    # Act
    actual = PricingService.calculate_total_cost(
        so_ngay_thue,
        don_gia_ngay
    )

    # Assert
    assert isinstance(actual, Decimal)
    assert actual == expected
