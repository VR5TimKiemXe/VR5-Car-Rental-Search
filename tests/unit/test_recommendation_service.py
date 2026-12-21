#Gợi ý và xếp hạng xe, loại xe ngừng hoạt động/đang bận, cá nhân hóa gợi ý và tìm xe tương tự.
from datetime import date
import pytest
from app.services.recommendation_service import RecommendationService


@pytest.fixture
def sample_vehicles():
    """Dữ liệu mẫu bám sát database/seed.sql."""
    return [
        {
            "ma_xe": 1,
            "ma_loai_xe": 1,
            "ten_xe": "Toyota Vios G",
            "hang_xe": "Toyota",
            "so_cho": 5,
            "nhien_lieu": "Xang",
            "gia_thue_ngay": 500000,
            "dia_diem": "Da Nang",
            "trang_thai": "DANG_HOAT_DONG",
            "diem_danh_gia": 4.8,
            "so_luot_thue": 25,
            "danh_gia": [{"so_sao": 5}],
            "don_dat_xe": [
                {
                    "ngay_nhan": "2026-12-05",
                    "ngay_tra": "2026-12-08",
                    "trang_thai_don": "DA_XAC_NHAN",
                }
            ],
            "bao_tri_xe": [],
        },
        {
            "ma_xe": 2,
            "ma_loai_xe": 3,
            "ten_xe": "Mitsubishi Xpander",
            "hang_xe": "Mitsubishi",
            "so_cho": 7,
            "nhien_lieu": "Xang",
            "gia_thue_ngay": 500000,
            "dia_diem": "Da Nang",
            "trang_thai": "DANG_HOAT_DONG",
            "diem_danh_gia": 4.7,
            "so_luot_thue": 18,
            "danh_gia": [{"so_sao": 5}],
            "don_dat_xe": [],
            "bao_tri_xe": [],
        },
        {
            "ma_xe": 3,
            "ma_loai_xe": 2,
            "ten_xe": "Hyundai Tucson",
            "hang_xe": "Hyundai",
            "so_cho": 5,
            "nhien_lieu": "Xang",
            "gia_thue_ngay": 500000,
            "dia_diem": "Da Nang",
            "trang_thai": "DANG_HOAT_DONG",
            "diem_danh_gia": 4.9,
            "so_luot_thue": 32,
            "danh_gia": [{"so_sao": 4}],
            "don_dat_xe": [],
            "bao_tri_xe": [
                {
                    "ngay_bat_dau": "2026-12-10",
                    "ngay_ket_thuc": "2026-12-12",
                }
            ],
        },
        {
            "ma_xe": 7,
            "ma_loai_xe": 2,
            "ten_xe": "Ford Everest",
            "hang_xe": "Ford",
            "so_cho": 7,
            "nhien_lieu": "Dau",
            "gia_thue_ngay": 500000,
            "dia_diem": "Quang Nam",
            "trang_thai": "DANG_HOAT_DONG",
            "diem_danh_gia": 4.9,
            "so_luot_thue": 40,
            "danh_gia": [],
            "don_dat_xe": [],
            "bao_tri_xe": [],
        },
        {
            "ma_xe": 8,
            "ma_loai_xe": 1,
            "ten_xe": "Mazda 3",
            "hang_xe": "Mazda",
            "so_cho": 5,
            "nhien_lieu": "Xang",
            "gia_thue_ngay": 500000,
            "dia_diem": "Da Nang",
            "trang_thai": "NGUNG_HOAT_DONG",
            "diem_danh_gia": 4.4,
            "so_luot_thue": 15,
            "danh_gia": [],
            "don_dat_xe": [],
            "bao_tri_xe": [],
        },
    ]


def test_exclude_inactive_vehicles(sample_vehicles):
    """Xe có trạng thái NGUNG_HOAT_DONG (Mazda 3) không được xuất hiện trong đề xuất."""
    service = RecommendationService()
    results = service.get_recommended_vehicles(vehicles=sample_vehicles, limit=10)

    ids = [v["ma_xe"] for v in results]
    assert 8 not in ids
    assert len(results) == 4


def test_ranking_order_by_score(sample_vehicles):
    """Xe có đánh giá cao, lượt thuê nhiều và đánh giá tích cực phải xếp đầu."""
    service = RecommendationService()
    results = service.get_recommended_vehicles(
        vehicles=sample_vehicles, dia_diem="Da Nang", limit=3
    )

    assert len(results) == 3
    # Hyundai Tucson (4.9 sao, 32 lượt, 1 review 4*) đứng top 1 tại Đà Nẵng
    assert results[0]["ten_xe"] == "Hyundai Tucson"
    assert results[1]["ten_xe"] == "Toyota Vios G"
    assert results[2]["ten_xe"] == "Mitsubishi Xpander"
    assert results[0]["recommendation_score"] >= results[1]["recommendation_score"]


def test_filter_unavailable_vehicles_by_date(sample_vehicles):
    """Loại bỏ xe trùng đơn đặt hoặc trùng lịch bảo trì trong khoảng ngày chọn."""
    service = RecommendationService()

    # Ngày 2026-12-10 -> 2026-12-12: Hyundai Tucson đang bảo trì -> phải bị loại
    results = service.get_recommended_vehicles(
        vehicles=sample_vehicles,
        dia_diem="Da Nang",
        ngay_nhan=date(2026, 12, 10),
        ngay_tra=date(2026, 12, 12),
    )
    ids = [v["ma_xe"] for v in results]
    assert 3 not in ids
    assert 1 in ids


def test_personalization_with_search_history(sample_vehicles):
    """Ưu tiên cộng điểm yêu thích khi xe khớp lịch sử tìm kiếm của người dùng."""
    class MockHistoryRepo:
        def get_by_user(self, user_id):
            return [{"dia_diem": "Da Nang", "tu_khoa": "Xpander"}]

    service = RecommendationService(lich_su_repository=MockHistoryRepo())
    results = service.get_recommended_vehicles(
        vehicles=sample_vehicles,
        dia_diem="Da Nang",
        ma_nguoi_dung=4,
    )

    xpander = next(v for v in results if v["ma_xe"] == 2)
    assert xpander["recommendation_reason"] == "Phù hợp tìm kiếm của bạn"


def test_similar_vehicles_excludes_current(sample_vehicles):
    """Gợi ý xe tương tự không chứa chính xe đang xem."""
    service = RecommendationService()
    target = sample_vehicles[0]  # Toyota Vios G (Da Nang)
    similar = service.get_similar_vehicles(target_vehicle=target, vehicles=sample_vehicles, limit=2)

    assert len(similar) == 2
    assert all(v["ma_xe"] != 1 for v in similar)
    assert all(v["dia_diem"] == "Da Nang" for v in similar)


def test_empty_vehicle_list():
    """Trả về danh sách rỗng an toàn khi không có dữ liệu xe."""
    service = RecommendationService()
    assert service.get_recommended_vehicles(vehicles=[]) == []