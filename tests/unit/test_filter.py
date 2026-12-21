"""
test_filter.py - US03: Lọc và sắp xếp (F02 - Linh)

Chạy:  pytest tests/unit/test_filter.py -v
Không cần database: FilterService nhận danh sách xe đã có sẵn, còn controller
được kiểm thử bằng cách thay SearchService bằng dữ liệu giả.

Đối chiếu Test Case trong tài liệu: TC09-TC14, BS01-BS03.
(Các test SQL của stored procedure sp_loc_xe vẫn nằm ở nhóm JUnit/TC9-TC14.)
"""
from decimal import Decimal
from datetime import date, timedelta
import re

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


# TC12: Fixed daily price is not a filter criterion.
def test_gia_khong_duoc_dung_de_loc():
    ds = [xe(1, gia=100000), xe(2, gia=900000)]
    assert ids(FilterService.apply_filters(ds, {"gia_min": 400000, "gia_max": 600000})) == [1, 2]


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
TAT_CA = {"loai_xe": "Loai A", "hang_xe": "TestHangA", "so_cho": 7, "nhien_lieu": "Dien"}
XE_DUNG = dict(loai="Loại A", hang="TestHangA", so_cho=7, gia=500000, nhien_lieu="Điện")


@pytest.mark.parametrize("ma_test, thay_doi, mong_doi", [
    ("TC14.1", {}, 1),                       # thỏa cả 4 tiêu chí
    ("TC14.2", {"loai": "Loại B"}, 0),       # sai loại xe
    ("TC14.3", {"hang": "TestHangB"}, 0),    # sai hãng
    ("TC14.4", {"so_cho": 4}, 0),            # sai số chỗ
    ("TC14.5", {"gia": 700000}, 1),          # gia khong la tieu chi loc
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


def test_gia_khong_loai_xe_khoi_ket_qua():
    ds = [xe(1, gia=500000)]
    assert ids(FilterService.apply_filters(ds, {"gia_max": 100000})) == [1]


DS_SORT = [
    xe(1, gia=600000, diem=4.2),
    xe(2, gia=400000, diem=4.9),
    xe(3, gia=500000, diem=4.5),
]


@pytest.mark.parametrize("sort", ["gia_asc", "gia_desc"])
def test_khong_ho_tro_sap_xep_theo_gia(sort):
    with pytest.raises(ValueError):
        FilterService.sort_vehicles(DS_SORT, sort)


def test_sap_xep_danh_gia_cao_den_thap():
    assert ids(FilterService.sort_vehicles(DS_SORT, "danh_gia_desc")) == [2, 3, 1]


def test_sap_xep_bang_diem_uu_tien_nhieu_luot_thue():
    ds = [xe(1, diem=4.5, luot=3), xe(2, diem=4.5, luot=10)]
    assert ids(FilterService.sort_vehicles(ds, "danh_gia_desc")) == [2, 1]


def test_sap_xep_khong_chon_giu_nguyen_thu_tu_va_khong_sua_danh_sach_goc():
    goc = list(DS_SORT)
    assert ids(FilterService.sort_vehicles(DS_SORT, "")) == [1, 2, 3]
    FilterService.sort_vehicles(DS_SORT, "danh_gia_desc")
    assert DS_SORT == goc


def test_sap_xep_sai_kieu_bao_loi():
    with pytest.raises(ValueError):
        FilterService.sort_vehicles(DS_SORT, "random")


def test_loc_roi_sap_xep():
    ds = [xe(1, hang="Toyota", diem=4.0), xe(2, hang="Toyota", diem=4.5), xe(3, hang="Ford", diem=4.9)]
    ket_qua = FilterService.filter_and_sort(ds, {"hang_xe": "Toyota"}, "danh_gia_desc")
    assert ids(ket_qua) == [2, 1]


# ----------------------------- parse_filters -----------------------------
def test_parse_filters_bo_trong_la_none():
    filters, sort = FilterService.parse_filters({})
    assert filters == {"loai_xe": None, "hang_xe": None, "so_cho": None,
                       "nhien_lieu": None,
                       "diem_danh_gia_min": None, "tien_ich": []}
    assert sort == ""


def test_parse_filters_doc_day_du_tieu_chi():
    filters, sort = FilterService.parse_filters({
        "loai_xe": "SUV", "hang_xe": "Ford", "so_cho": "7",
        "nhien_lieu": "Dau", "sort": "danh_gia_desc",
    })
    assert filters["so_cho"] == 7
    assert filters["loai_xe"] == "SUV" and sort == "danh_gia_desc"


@pytest.mark.parametrize("args", [
    {"so_cho": "abc"}, {"so_cho": "0"}, {"sort": "gia_asc"},
    {"sort": "bay_ba"},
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
    assert {"Xăng", "Dầu", "Điện"}.issubset(
        {o["label"] for o in opt["nhien_lieu"]}
    )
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


NGAY_NHAN = date.today() + timedelta(days=1)
NGAY_TRA = NGAY_NHAN + timedelta(days=2)
BASE = f"dia_diem=Đà Nẵng&ngay_nhan={NGAY_NHAN.isoformat()}&ngay_tra={NGAY_TRA.isoformat()}"


def test_api_loc_theo_hang_va_so_cho(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&hang_xe=Toyota&so_cho=7")
    data = r.get_json()
    assert r.status_code == 200 and data["success"] is True
    assert [v["ma_xe"] for v in data["data"]] == [3]
    assert data["total"] == 1


def test_api_sap_xep_danh_gia_cao_den_thap(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&sort=danh_gia_desc")
    assert [v["ma_xe"] for v in r.get_json()["data"]] == [2, 1, 3]


def test_api_loai_bo_anh_huong_cua_tham_so_gia(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&gia_min=600000&gia_max=900000&nhien_lieu=Dau")
    assert [v["ma_xe"] for v in r.get_json()["data"]] == [2, 3]


def test_api_khong_chon_bo_loc_tra_toan_bo(client):
    r = client.get(f"/api/vehicles/filter?{BASE}")
    assert r.get_json()["total"] == 3


def test_api_bo_qua_tham_so_gia(client):
    r = client.get(f"/api/vehicles/filter?{BASE}&gia_max=100000")
    assert r.status_code == 200 and r.get_json()["total"] == 3


def test_api_thieu_dia_diem_tra_400(client):
    r = client.get("/api/vehicles/filter?ngay_nhan=2026-12-10&ngay_tra=2026-12-12")
    assert r.status_code == 400


def test_trang_filter_hien_thi_ket_qua_da_loc(client):
    r = client.get(f"/filter?{BASE}&hang_xe=Ford")
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "Ford Everest" in html and "Toyota Vios" not in html


def test_trang_filter_khong_co_xe_hien_thong_bao(client):
    html = client.get(f"/filter?{BASE}&hang_xe=KhongCo").get_data(as_text=True)
    assert "Chưa tìm thấy xe phù hợp" in html


def test_trang_filter_loc_sai_tra_400_va_van_hien_danh_sach(client):
    r = client.get(f"/filter?{BASE}&so_cho=abc")
    assert r.status_code == 400
    assert "Toyota Vios" in r.get_data(as_text=True)


def test_filter_sidebar_hien_thi_lua_chon_da_chon(client):
    from flask import render_template
    app = client.application
    vehicles = [xe(1, hang="Toyota", nhien_lieu="Xang"),
                xe(2, hang="Ford", nhien_lieu="Dien")]
    amenities = [{"ma_tien_ich": 1, "ten_tien_ich": "GPS"},
                 {"ma_tien_ich": 2, "ten_tien_ich": "Bluetooth"}]
    with app.test_request_context():
        html = render_template(
            "components/filter_sidebar.html",
            criteria={"dia_diem": "Đà Nẵng", "ngay_nhan": NGAY_NHAN.isoformat(),
                      "ngay_tra": NGAY_TRA.isoformat()},
            vehicles=vehicles,
            filters={"hang_xe": "Ford", "diem_danh_gia_min": Decimal("4.5"), "tien_ich": [2]},
            sort="",
            filter_options=FilterService.get_filter_options(
                vehicles, all_amenities=amenities
            ),
        )
    assert 'name="dia_diem" value="Đà Nẵng"' in html
    assert re.search(r'<option value="Ford"\s+selected>', html)
    assert 'id="fs_sort"' not in html
    assert 'name="gia_min"' not in html and 'name="gia_max"' not in html
    assert "Điện" in html and "Xăng" in html
    assert html.count("checked") == 1


def test_filter_sidebar_khong_loi_khi_khong_co_du_lieu(client):
    from flask import render_template
    with client.application.test_request_context():
        html = render_template("components/filter_sidebar.html",
                               criteria={"dia_diem": "", "ngay_nhan": "", "ngay_tra": ""})
    assert 'class="filter-sidebar"' in html
