"""
test_filter.py - US03: Lọc và sắp xếp (F02 - Linh)

Chạy:  pytest tests/unit/test_filter.py -v
Không cần database: FilterService nhận danh sách xe đã có sẵn, còn controller
được kiểm thử bằng cách thay SearchService bằng dữ liệu giả.

Đối chiếu Test Case trong tài liệu: TC09-TC14, BS01-BS03.
(Các test SQL của stored procedure sp_loc_xe vẫn nằm ở nhóm JUnit/TC9-TC14.)
"""
from decimal import Decimal

import pytest

from app.services.filter_service import FilterService


# ----------------------------- Dữ liệu giả -----------------------------
def xe(ma_xe, ten="Xe test", loai="Loại A", hang="TestHangA", so_cho=4,
       nhien_lieu="Xăng", gia=500000, diem=4.5, luot=0):
    return {
        "ma_xe": ma_xe, "ten_xe": ten, "ten_loai_xe": loai, "hang_xe": hang,
        "so_cho": so_cho, "nhien_lieu": nhien_lieu,
        "gia_thue_ngay": Decimal(gia), "diem_danh_gia": Decimal(str(diem)),
        "so_luot_thue": luot,
    }


def ids(vehicles):
    return [v["ma_xe"] for v in vehicles]


def hien_thi(xe_test, filters, amenity_map=None):
    """Số lần xe_test xuất hiện sau khi lọc (1 = hiển thị, 0 = ẩn) - giống COUNT(*) của TC."""
    return len(FilterService.apply_filters([xe_test], filters, amenity_map))


# ----------------------------- TC09: loại xe -----------------------------
@pytest.mark.parametrize("ma_test, xe_test, mong_doi", [
    ("TC09.1", xe(1, loai="Loại A"), 1),
    ("TC09.2", xe(1, loai="Loại B"), 0),
])
def test_tc09_loc_theo_loai_xe(ma_test, xe_test, mong_doi):
    assert hien_thi(xe_test, {"loai_xe": "Loại A"}) == mong_doi, ma_test


# ----------------------------- TC10: hãng xe -----------------------------
@pytest.mark.parametrize("ma_test, xe_test, mong_doi", [
    ("TC10.1", xe(1, hang="TestHangA"), 1),
    ("TC10.2", xe(1, hang="TestHangB"), 0),
])
def test_tc10_loc_theo_hang_xe(ma_test, xe_test, mong_doi):
    assert hien_thi(xe_test, {"hang_xe": "TestHangA"}) == mong_doi, ma_test


# ----------------------------- TC11: số chỗ -----------------------------
@pytest.mark.parametrize("ma_test, xe_test, mong_doi", [
    ("TC11.1", xe(1, so_cho=7), 1),
    ("TC11.2", xe(1, so_cho=4), 0),
])
def test_tc11_loc_theo_so_cho(ma_test, xe_test, mong_doi):
    assert hien_thi(xe_test, {"so_cho": 7}) == mong_doi, ma_test


# ----------------------------- TC12: khoảng giá -----------------------------
GIA = {"gia_min": 400000, "gia_max": 600000}


@pytest.mark.parametrize("ma_test, gia, mong_doi", [
    ("TC12.1", 500000, 1),   # nằm trong khoảng
    ("TC12.2", 400000, 1),   # bằng biên dưới
    ("TC12.3", 600000, 1),   # bằng biên trên
    ("TC12.4", 399000, 0),   # thấp hơn khoảng
    ("TC12.5", 650000, 0),   # cao hơn khoảng
])
def test_tc12_loc_theo_khoang_gia(ma_test, gia, mong_doi):
    assert hien_thi(xe(1, gia=gia), GIA) == mong_doi, ma_test


# ----------------------------- TC13: nhiên liệu -----------------------------
@pytest.mark.parametrize("ma_test, nhien_lieu, mong_doi", [
    ("TC13.1", "Điện", 1),
    ("TC13.2", "Xăng", 0),
])
def test_tc13_loc_theo_nhien_lieu(ma_test, nhien_lieu, mong_doi):
    assert hien_thi(xe(1, nhien_lieu=nhien_lieu), {"nhien_lieu": "Điện"}) == mong_doi, ma_test


def test_loc_nhien_lieu_khop_du_lieu_khong_dau():
    """Seed lưu 'Dien' không dấu, bộ lọc 'Điện' vẫn phải khớp."""
    assert hien_thi(xe(1, nhien_lieu="Dien"), {"nhien_lieu": "Điện"}) == 1
    assert hien_thi(xe(1, nhien_lieu="Xang"), {"nhien_lieu": "Điện"}) == 0


# ----------------------------- TC14: kết hợp AND -----------------------------
TAT_CA = {"loai_xe": "Loại A", "hang_xe": "TestHangA", "so_cho": 7,
          "gia_min": 400000, "gia_max": 600000, "nhien_lieu": "Điện"}
XE_DUNG = dict(loai="Loại A", hang="TestHangA", so_cho=7, gia=500000, nhien_lieu="Điện")


@pytest.mark.parametrize("ma_test, thay_doi, mong_doi", [
    ("TC14.1", {}, 1),                       # thỏa cả 5 tiêu chí
    ("TC14.2", {"loai": "Loại B"}, 0),       # sai loại xe
    ("TC14.3", {"hang": "TestHangB"}, 0),    # sai hãng
    ("TC14.4", {"so_cho": 4}, 0),            # sai số chỗ
    ("TC14.5", {"gia": 700000}, 0),          # sai khoảng giá
    ("TC14.6", {"nhien_lieu": "Xăng"}, 0),   # sai nhiên liệu
])
def test_tc14_ket_hop_nhieu_tieu_chi(ma_test, thay_doi, mong_doi):
    assert hien_thi(xe(1, **{**XE_DUNG, **thay_doi}), TAT_CA) == mong_doi, ma_test


# ----------------------------- BS01-BS03 -----------------------------
def test_bs01_khong_chon_bo_loc_giu_nguyen_xe():
    ds = [xe(1), xe(2, hang="TestHangB")]
    assert ids(FilterService.apply_filters(ds, {})) == [1, 2]
    assert ids(FilterService.apply_filters(ds, None)) == [1, 2]


def test_bs02_xe_khong_kha_dung_khong_xuat_hien_lai():
    """F01 đã loại xe đã đặt/bảo trì khỏi danh sách; lọc không được thêm xe nào mới."""
    kha_dung = [xe(1)]
    assert ids(FilterService.apply_filters(kha_dung, {})) == [1]   # xe đã đặt (ma_xe=2) không có trong đầu vào


def test_bs03_chi_loc_gia_toi_thieu_bang_muc_toi_thieu():
    assert hien_thi(xe(1, gia=500000), {"gia_min": 500000}) == 1


# ----------------------------- Bổ sung: logic AND, tiện ích -----------------------------
def test_ket_hop_nhieu_xe_chi_giu_xe_thoa_tat_ca():
    ds = [
        xe(1, hang="Toyota", so_cho=7),
        xe(2, hang="Toyota", so_cho=5),
        xe(3, hang="Ford", so_cho=7),
    ]
    assert ids(FilterService.apply_filters(ds, {"hang_xe": "toyota", "so_cho": 7})) == [1]


def test_loc_tien_ich_chi_can_co_mot_tien_ich_da_chon():
    ds = [xe(1), xe(2), xe(3)]
    amenity_map = {1: {1, 2, 3}, 2: {1, 2}, 3: {3}}
    assert ids(FilterService.apply_filters(ds, {"tien_ich": [1, 2]}, amenity_map)) == [1, 2]
    assert ids(FilterService.apply_filters(ds, {"tien_ich": [1, 2, 3]}, amenity_map)) == [1, 2, 3]
    assert ids(FilterService.apply_filters(ds, {"tien_ich": [9]}, amenity_map)) == []


def test_xe_khong_co_tien_ich_bi_loai_khi_loc_tien_ich():
    assert ids(FilterService.apply_filters([xe(1)], {"tien_ich": [1]}, {})) == []


def test_khong_co_xe_phu_hop_tra_ve_danh_sach_rong():
    assert FilterService.apply_filters([xe(1, gia=500000)], {"gia_max": 100000}) == []


def test_gia_min_lon_hon_gia_max_bao_loi():
    with pytest.raises(ValueError):
        FilterService.apply_filters([xe(1)], {"gia_min": 700000, "gia_max": 600000})


# ----------------------------- Sắp xếp -----------------------------
DS_SORT = [
    xe(1, gia=600000, diem=4.2),
    xe(2, gia=400000, diem=4.9),
    xe(3, gia=500000, diem=4.5),
]


def test_sap_xep_gia_tang_dan():
    assert ids(FilterService.sort_vehicles(DS_SORT, "gia_asc")) == [2, 3, 1]


def test_sap_xep_gia_giam_dan():
    assert ids(FilterService.sort_vehicles(DS_SORT, "gia_desc")) == [1, 3, 2]


def test_sap_xep_danh_gia_cao_den_thap():
    assert ids(FilterService.sort_vehicles(DS_SORT, "danh_gia_desc")) == [2, 3, 1]


def test_sap_xep_bang_diem_uu_tien_nhieu_luot_thue():
    ds = [xe(1, diem=4.5, luot=3), xe(2, diem=4.5, luot=10)]
    assert ids(FilterService.sort_vehicles(ds, "danh_gia_desc")) == [2, 1]


def test_sap_xep_khong_chon_giu_nguyen_thu_tu_va_khong_sua_danh_sach_goc():
    goc = list(DS_SORT)
    assert ids(FilterService.sort_vehicles(DS_SORT, "")) == [1, 2, 3]
    FilterService.sort_vehicles(DS_SORT, "gia_asc")
    assert DS_SORT == goc


def test_sap_xep_sai_kieu_bao_loi():
    with pytest.raises(ValueError):
        FilterService.sort_vehicles(DS_SORT, "random")


def test_loc_roi_sap_xep():
    ds = [xe(1, hang="Toyota", gia=600000), xe(2, hang="Toyota", gia=400000), xe(3, hang="Ford", gia=300000)]
    ket_qua = FilterService.filter_and_sort(ds, {"hang_xe": "Toyota"}, "gia_asc")
    assert ids(ket_qua) == [2, 1]


# ----------------------------- parse_filters -----------------------------
def test_parse_filters_bo_trong_la_none():
    filters, sort = FilterService.parse_filters({})
    assert filters == {"loai_xe": None, "hang_xe": None, "so_cho": None,
                       "gia_min": None, "gia_max": None, "nhien_lieu": None,
                       "diem_danh_gia_min": None, "tien_ich": []}
    assert sort == ""


def test_parse_filters_doc_day_du_tieu_chi():
    filters, sort = FilterService.parse_filters({
        "loai_xe": "SUV", "hang_xe": "Ford", "so_cho": "7",
        "gia_min": "400000", "gia_max": "600000", "nhien_lieu": "Dau", "sort": "gia_asc",
    })
    assert filters["so_cho"] == 7
    assert filters["gia_min"] == Decimal("400000")
    assert filters["gia_max"] == Decimal("600000")
    assert filters["loai_xe"] == "SUV" and sort == "gia_asc"


@pytest.mark.parametrize("args", [
    {"so_cho": "abc"}, {"so_cho": "0"}, {"gia_min": "abc"}, {"gia_max": "-5"},
    {"gia_min": "700000", "gia_max": "600000"}, {"sort": "bay_ba"},
])
def test_parse_filters_du_lieu_sai_bao_loi(args):
    with pytest.raises(ValueError):
        FilterService.parse_filters(args)


# ----------------------------- Tùy chọn cho giao diện -----------------------------
def test_get_filter_options():
    ds = [xe(1, hang="Toyota", nhien_lieu="Xang", so_cho=5, gia=500000),
          xe(2, hang="Ford", nhien_lieu="Dien", so_cho=7, gia=900000)]
    opt = FilterService.get_filter_options(ds, all_amenities=[{"ma_tien_ich": 1, "ten_tien_ich": "GPS"}])
    assert opt["hang_xe"] == ["Ford", "Toyota"]
    assert opt["so_cho"] == [5, 7]
    assert {o["label"] for o in opt["nhien_lieu"]} == {"Xăng", "Điện"}
    assert opt["gia_min"] == Decimal(500000) and opt["gia_max"] == Decimal(900000)
    assert opt["tien_ich"][0]["ten_tien_ich"] == "GPS"


# ----------------------------- Controller -----------------------------
@pytest.fixture
def client(monkeypatch):
    from app import create_app
    from app.controllers import filter_controller

    ds = [
        xe(1, ten="Toyota Vios", hang="Toyota", so_cho=5, gia=500000, diem=4.8),
        xe(2, ten="Ford Everest", loai="SUV", hang="Ford", so_cho=7, nhien_lieu="Dau", gia=900000, diem=4.9),
        xe(3, ten="Innova", loai="MPV", hang="Toyota", so_cho=7, nhien_lieu="Dau", gia=700000, diem=4.8),
    ]

    def gia_lap_tim_kiem(ngay_nhan, ngay_tra, dia_diem):
        if not dia_diem:
            raise ValueError("Vui lòng chọn địa điểm nhận xe")
        return {"total": len(ds),
                "criteria": {"dia_diem": dia_diem, "ngay_nhan": ngay_nhan,
                             "ngay_tra": ngay_tra, "so_ngay_thue": 2},
                "data": ds}

    monkeypatch.setattr(filter_controller.SearchService, "search_vehicles", staticmethod(gia_lap_tim_kiem))
    monkeypatch.setattr(FilterService, "load_all_amenities", staticmethod(lambda: []))

    app = create_app()
    app.config["TESTING"] = True
    if "filter" not in app.blueprints:          # chưa đăng ký trong app/__init__.py
        app.register_blueprint(filter_controller.filter_bp)
    with app.test_client() as c:
        yield c


BASE = "dia_diem=Đà Nẵng&ngay_nhan=2026-12-10&ngay_tra=2026-12-12"


def test_api_loc_theo_hang_va_so_cho(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&hang_xe=Toyota&so_cho=7")
    data = r.get_json()
    assert r.status_code == 200 and data["success"] is True
    assert [v["ma_xe"] for v in data["data"]] == [3]
    assert data["total"] == 1


def test_api_sap_xep_gia_giam_dan(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&sort=gia_desc")
    assert [v["ma_xe"] for v in r.get_json()["data"]] == [2, 3, 1]


def test_api_khoang_gia_va_nhien_lieu(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&gia_min=600000&gia_max=900000&nhien_lieu=Dầu")
    assert [v["ma_xe"] for v in r.get_json()["data"]] == [2, 3]


def test_api_khong_chon_bo_loc_tra_toan_bo(client):
    r = client.get(f"/api/vehicles/filter?{BASE}")
    assert r.get_json()["total"] == 3


def test_api_khong_co_xe_phu_hop(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&gia_max=100000")
    data = r.get_json()
    assert r.status_code == 200 and data["total"] == 0 and data["data"] == []


def test_api_tieu_chi_loc_sai_tra_400(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&gia_min=900000&gia_max=100000")
    assert r.status_code == 400 and r.get_json()["success"] is False


def test_api_thieu_dia_diem_tra_400(client):
    r = client.get("/api/vehicles/filter?ngay_nhan=2026-12-10&ngay_tra=2026-12-12")
    assert r.status_code == 400


def test_trang_filter_hien_thi_ket_qua_da_loc(client):
    r = client.get(f"/filter?{BASE}&hang_xe=Ford")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "Ford Everest" in html and "Toyota Vios" not in html


def test_trang_filter_khong_co_xe_hien_thong_bao(client):
    html = client.get(f"/filter?{BASE}&gia_max=1").get_data(as_text=True)
    assert "Không tìm thấy xe phù hợp" in html


def test_trang_filter_loc_sai_tra_400_va_van_hien_danh_sach(client):
    r = client.get(f"/filter?{BASE}&so_cho=abc")
    assert r.status_code == 400
    assert "Toyota Vios" in r.get_data(as_text=True)


def test_filter_sidebar_hien_thi_lua_chon_da_chon(client):
    from flask import render_template
    app = client.application
    with app.test_request_context():
        html = render_template(
            "components/filter_sidebar.html",
            criteria={"dia_diem": "Đà Nẵng", "ngay_nhan": "2026-12-10", "ngay_tra": "2026-12-12"},
            vehicles=[xe(1, hang="Toyota", nhien_lieu="Xang"), xe(2, hang="Ford", nhien_lieu="Dien")],
            filters={"hang_xe": "Ford", "gia_min": Decimal(400000), "tien_ich": [2]},
            sort="gia_asc",
            filter_options={"tien_ich": [{"ma_tien_ich": 1, "ten_tien_ich": "GPS"},
                                         {"ma_tien_ich": 2, "ten_tien_ich": "Bluetooth"}]},
        )
    assert 'name="dia_diem" value="Đà Nẵng"' in html
    assert '<option value="Ford" selected>' in html
    assert '<option value="gia_asc" selected>' in html
    assert 'value="400000"' in html
    assert "Điện" in html and "Xăng" in html
    assert html.count("checked") == 1


def test_filter_sidebar_khong_loi_khi_khong_co_du_lieu(client):
    from flask import render_template
    with client.application.test_request_context():
        html = render_template("components/filter_sidebar.html",
                               criteria={"dia_diem": "", "ngay_nhan": "", "ngay_tra": ""})
    assert "filterForm" in html
