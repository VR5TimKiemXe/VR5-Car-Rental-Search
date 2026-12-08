
-- =====================================================
-- DATABASE: MODULE TIM KIEM THUE XE - VR5
-- FILE: seed.sql
-- MySQL 8.0.41
-- Chi quan ly O TO
-- Gia thue: 500000 VND/ngay
-- =====================================================

USE module_tim_kiem_thue_xe_test;

-- =====================================================
-- 1. NGUOI_DUNG
-- =====================================================

INSERT INTO NGUOI_DUNG
(ho_ten, email, so_dien_thoai, vai_tro)
VALUES
('Nguyen Van An', 'an@gmail.com', '0905000001', 'CHU_XE'),
('Tran Thi Binh', 'binh@gmail.com', '0905000002', 'CHU_XE'),
('Le Van Cuong', 'cuong@gmail.com', '0905000003', 'CHU_XE'),
('Pham Thi Dung', 'dung@gmail.com', '0905000004', 'KHACH_HANG'),
('Hoang Van Em', 'em@gmail.com', '0905000005', 'KHACH_HANG'),
('Admin VR5', 'admin@gmail.com', '0905000006', 'QUAN_TRI');

-- =====================================================
-- 2. LOAI_XE
-- =====================================================

INSERT INTO LOAI_XE (ten_loai_xe, mo_ta)
VALUES
('Sedan', 'O to 4-5 cho, phu hop di pho va du lich'),
('SUV', 'O to gam cao, khong gian rong rai'),
('MPV', 'O to da dung, phu hop gia dinh'),
('Hatchback', 'O to co thiet ke duoi ngan');

-- =====================================================
-- 3. XE
-- Gia thue tat ca xe: 500000 VND/ngay
-- =====================================================

INSERT INTO XE
(ma_chu_xe, ma_loai_xe, ten_xe, hang_xe, so_cho,
 nhien_lieu, gia_thue_ngay, dia_diem, trang_thai,
 diem_danh_gia, so_luot_thue)
VALUES
(1, 1, 'Toyota Vios G', 'Toyota', 5,
 'Xang', 500000, 'Da Nang', 'DANG_HOAT_DONG', 4.8, 25),

(1, 3, 'Mitsubishi Xpander', 'Mitsubishi', 7,
 'Xang', 500000, 'Da Nang', 'DANG_HOAT_DONG', 4.7, 18),

(2, 2, 'Hyundai Tucson', 'Hyundai', 5,
 'Xang', 500000, 'Da Nang', 'DANG_HOAT_DONG', 4.9, 32),

(2, 1, 'Honda City', 'Honda', 5,
 'Xang', 500000, 'Hue', 'DANG_HOAT_DONG', 4.6, 12),

(3, 4, 'Kia Morning', 'Kia', 5,
 'Xang', 500000, 'Hoi An', 'DANG_HOAT_DONG', 4.5, 9),

(3, 3, 'Toyota Innova', 'Toyota', 7,
 'Dau', 500000, 'Da Nang', 'DANG_HOAT_DONG', 4.8, 20),

(1, 2, 'Ford Everest', 'Ford', 7,
 'Dau', 500000, 'Quang Nam', 'DANG_HOAT_DONG', 4.9, 40),

(2, 1, 'Mazda 3', 'Mazda', 5,
 'Xang', 500000, 'Da Nang', 'NGUNG_HOAT_DONG', 4.4, 15),

(3, 4, 'Hyundai Grand i10', 'Hyundai', 5,
 'Xang', 500000, 'Hue', 'DANG_HOAT_DONG', 4.3, 7),

(1, 3, 'Suzuki XL7', 'Suzuki', 7,
 'Xang', 500000, 'Da Nang', 'DANG_HOAT_DONG', 4.6, 11);

-- =====================================================
-- 4. TIEN_ICH
-- =====================================================

INSERT INTO TIEN_ICH (ten_tien_ich)
VALUES
('GPS'),
('Camera hanh trinh'),
('Bluetooth'),
('Cam bien lui'),
('Ghe tre em'),
('Man hinh giai tri'),
('Dieu hoa'),
('Cam bien ap suat lop');

-- =====================================================
-- 5. XE_TIEN_ICH
-- =====================================================

INSERT INTO XE_TIEN_ICH (ma_xe, ma_tien_ich)
VALUES
(1, 1), (1, 2), (1, 3), (1, 7),
(2, 1), (2, 4), (2, 5), (2, 7),
(3, 1), (3, 2), (3, 6), (3, 7),
(4, 2), (4, 3), (4, 7),
(5, 3), (5, 4), (5, 7),
(6, 1), (6, 5), (6, 7),
(7, 1), (7, 2), (7, 6), (7, 8),
(8, 2), (8, 3), (8, 7),
(9, 3), (9, 4), (9, 7),
(10, 1), (10, 5), (10, 7);

-- =====================================================
-- 6. DON_DAT_XE
-- So ngay = ngay tra - ngay nhan
-- Tong chi phi = so ngay * 500000
-- =====================================================

INSERT INTO DON_DAT_XE
(ma_khach_hang, ma_xe, ngay_nhan, ngay_tra,
 so_ngay_thue, don_gia_ngay, tong_chi_phi, trang_thai_don)
VALUES
(4, 1, '2026-12-05', '2026-12-08',
 3, 500000, 1500000, 'DA_XAC_NHAN'),

(5, 2, '2026-12-10', '2026-12-13',
 3, 500000, 1500000, 'CHO_XAC_NHAN'),

(4, 3, '2026-12-01', '2026-12-04',
 3, 500000, 1500000, 'HOAN_THANH'),

(5, 6, '2026-12-15', '2026-12-18',
 3, 500000, 1500000, 'DA_HUY');

-- =====================================================
-- 7. BAO_TRI_XE
-- =====================================================

INSERT INTO BAO_TRI_XE
(ma_xe, ngay_bat_dau, ngay_ket_thuc, ly_do_bao_tri)
VALUES
(3, '2026-12-10', '2026-12-12',
 'Bao duong dinh ky'),

(5, '2026-12-01', '2026-12-05',
 'Sua chua he thong phanh'),

(7, '2026-12-15', NULL,
 'Dang cho sua chua');

-- =====================================================
-- 8. HINH_ANH_XE
-- =====================================================

INSERT INTO HINH_ANH_XE
(ma_xe, duong_dan_anh, la_anh_chinh)
VALUES
(1, 'images/toyota_vios.jpg', TRUE),
(2, 'images/mitsubishi_xpander.jpg', TRUE),
(3, 'images/hyundai_tucson.jpg', TRUE),
(4, 'images/honda_city.jpg', TRUE),
(5, 'images/kia_morning.jpg', TRUE),
(6, 'images/toyota_innova.jpg', TRUE),
(7, 'images/ford_everest.jpg', TRUE),
(8, 'images/mazda_3.jpg', TRUE),
(9, 'images/hyundai_i10.jpg', TRUE),
(10, 'images/suzuki_xl7.jpg', TRUE);

-- =====================================================
-- 9. LICH_SU_TIM_KIEM
-- =====================================================

INSERT INTO LICH_SU_TIM_KIEM
(ma_nguoi_dung, tu_khoa, dia_diem,
 ngay_nhan, ngay_tra, tieu_chi_loc)
VALUES
(4, 'Toyota', 'Da Nang',
 '2026-12-10', '2026-12-13', 'Gia 500000 VND/ngay'),

(4, 'SUV', 'Da Nang',
 '2026-12-15', '2026-12-18', 'Loai xe SUV'),

(5, 'Hyundai', 'Hue',
 '2026-12-20', '2026-12-22', 'Gia 500000 VND/ngay');

-- =====================================================
-- 10. DANH_GIA
-- =====================================================

INSERT INTO DANH_GIA
(ma_xe, ma_khach_hang, so_sao, noi_dung)
VALUES
(1, 4, 5, 'Xe sach se, chay tot'),
(2, 5, 5, 'Xe rong rai, phu hop gia dinh'),
(3, 4, 4, 'Xe tot, giao xe dung gio'),
(5, 5, 4, 'Xe nho gon, tiet kiem nhien lieu');

-- =====================================================
-- 11. KIEM TRA DU LIEU
-- =====================================================

SELECT COUNT(*) AS tong_nguoi_dung FROM NGUOI_DUNG;
SELECT COUNT(*) AS tong_loai_xe FROM LOAI_XE;
SELECT COUNT(*) AS tong_xe FROM XE;
SELECT COUNT(*) AS tong_tien_ich FROM TIEN_ICH;
SELECT COUNT(*) AS tong_lien_ket_tien_ich FROM XE_TIEN_ICH;
SELECT COUNT(*) AS tong_don_dat FROM DON_DAT_XE;
SELECT COUNT(*) AS tong_bao_tri FROM BAO_TRI_XE;
SELECT COUNT(*) AS tong_hinh_anh FROM HINH_ANH_XE;
SELECT COUNT(*) AS tong_lich_su FROM LICH_SU_TIM_KIEM;
SELECT COUNT(*) AS tong_danh_gia FROM DANH_GIA;

