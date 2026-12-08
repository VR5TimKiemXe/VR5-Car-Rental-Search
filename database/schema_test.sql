
-- =====================================================
-- DATABASE: MODULE TIM KIEM THUE XE - VR5
-- MySQL 8.0.41
-- =====================================================

CREATE DATABASE IF NOT EXISTS module_tim_kiem_thue_xe_test
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE module_tim_kiem_thue_xe_test;

-- =====================================================
-- 1. XOA CAC BANG CU (NEU CO)
-- =====================================================

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS XE_TIEN_ICH;
DROP TABLE IF EXISTS HINH_ANH_XE;
DROP TABLE IF EXISTS DANH_GIA;
DROP TABLE IF EXISTS BAO_TRI_XE;
DROP TABLE IF EXISTS DON_DAT_XE;
DROP TABLE IF EXISTS LICH_SU_TIM_KIEM;
DROP TABLE IF EXISTS XE;
DROP TABLE IF EXISTS TIEN_ICH;
DROP TABLE IF EXISTS LOAI_XE;
DROP TABLE IF EXISTS NGUOI_DUNG;

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================
-- 2. NGUOI_DUNG
-- =====================================================

CREATE TABLE NGUOI_DUNG (
    ma_nguoi_dung INT AUTO_INCREMENT PRIMARY KEY,
    ho_ten VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    so_dien_thoai VARCHAR(20),
    vai_tro VARCHAR(30) NOT NULL DEFAULT 'KHACH_HANG',
    ngay_tao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_nguoi_dung_email UNIQUE (email),

    CONSTRAINT chk_nguoi_dung_vai_tro
    CHECK (vai_tro IN ('KHACH_HANG', 'CHU_XE', 'QUAN_TRI'))
) ENGINE = InnoDB;

-- =====================================================
-- 3. LOAI_XE
-- =====================================================

CREATE TABLE LOAI_XE (
    ma_loai_xe INT AUTO_INCREMENT PRIMARY KEY,
    ten_loai_xe VARCHAR(100) NOT NULL,
    mo_ta VARCHAR(500),

    CONSTRAINT uq_loai_xe_ten UNIQUE (ten_loai_xe)
) ENGINE = InnoDB;

-- =====================================================
-- 4. XE
-- =====================================================

CREATE TABLE XE (
    ma_xe INT AUTO_INCREMENT PRIMARY KEY,
    ma_chu_xe INT NOT NULL,
    ma_loai_xe INT NOT NULL,
    ten_xe VARCHAR(150) NOT NULL,
    hang_xe VARCHAR(100),
    so_cho INT,
    nhien_lieu VARCHAR(50),
    gia_thue_ngay DECIMAL(12,2) NOT NULL,
    dia_diem VARCHAR(255),
    trang_thai VARCHAR(50) NOT NULL DEFAULT 'DANG_HOAT_DONG',
    diem_danh_gia DECIMAL(3,2) NOT NULL DEFAULT 0,
    so_luot_thue INT NOT NULL DEFAULT 0,

    CONSTRAINT fk_xe_chu_xe
    FOREIGN KEY (ma_chu_xe)
    REFERENCES NGUOI_DUNG(ma_nguoi_dung)
    ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_xe_loai_xe
    FOREIGN KEY (ma_loai_xe)
    REFERENCES LOAI_XE(ma_loai_xe)
    ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT chk_xe_gia
    CHECK (gia_thue_ngay >= 0),

    CONSTRAINT chk_xe_so_cho
    CHECK (so_cho IS NULL OR so_cho > 0),

    CONSTRAINT chk_xe_danh_gia
    CHECK (diem_danh_gia BETWEEN 0 AND 5),

    CONSTRAINT chk_xe_luot_thue
    CHECK (so_luot_thue >= 0),

    CONSTRAINT chk_xe_trang_thai
    CHECK (trang_thai IN ('DANG_HOAT_DONG', 'NGUNG_HOAT_DONG'))
) ENGINE = InnoDB;

-- =====================================================
-- 5. LICH_SU_TIM_KIEM
-- =====================================================

CREATE TABLE LICH_SU_TIM_KIEM (
    ma_lich_su INT AUTO_INCREMENT PRIMARY KEY,
    ma_nguoi_dung INT NOT NULL,
    tu_khoa VARCHAR(255),
    dia_diem VARCHAR(255),
    ngay_nhan DATE,
    ngay_tra DATE,
    tieu_chi_loc VARCHAR(500),
    thoi_gian_tim DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_lich_su_nguoi_dung
    FOREIGN KEY (ma_nguoi_dung)
    REFERENCES NGUOI_DUNG(ma_nguoi_dung)
    ON DELETE CASCADE ON UPDATE CASCADE,

    CONSTRAINT chk_lich_su_ngay
    CHECK (
        ngay_nhan IS NULL
        OR ngay_tra IS NULL
        OR ngay_tra >= ngay_nhan
    )
) ENGINE = InnoDB;

-- =====================================================
-- 6. TIEN_ICH
-- =====================================================

CREATE TABLE TIEN_ICH (
    ma_tien_ich INT AUTO_INCREMENT PRIMARY KEY,
    ten_tien_ich VARCHAR(100) NOT NULL,

    CONSTRAINT uq_tien_ich_ten UNIQUE (ten_tien_ich)
) ENGINE = InnoDB;

-- =====================================================
-- 7. XE_TIEN_ICH
-- =====================================================

CREATE TABLE XE_TIEN_ICH (
    ma_xe INT NOT NULL,
    ma_tien_ich INT NOT NULL,

    PRIMARY KEY (ma_xe, ma_tien_ich),

    CONSTRAINT fk_xe_tien_ich_xe
    FOREIGN KEY (ma_xe)
    REFERENCES XE(ma_xe)
    ON DELETE CASCADE ON UPDATE CASCADE,

    CONSTRAINT fk_xe_tien_ich_tien_ich
    FOREIGN KEY (ma_tien_ich)
    REFERENCES TIEN_ICH(ma_tien_ich)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB;

-- =====================================================
-- 8. DON_DAT_XE
-- =====================================================

CREATE TABLE DON_DAT_XE (
    ma_don_dat INT AUTO_INCREMENT PRIMARY KEY,
    ma_khach_hang INT NOT NULL,
    ma_xe INT NOT NULL,
    ngay_nhan DATE NOT NULL,
    ngay_tra DATE NOT NULL,
    so_ngay_thue INT NOT NULL,
    don_gia_ngay DECIMAL(12,2) NOT NULL,
    tong_chi_phi DECIMAL(12,2) NOT NULL,
    trang_thai_don VARCHAR(50) NOT NULL DEFAULT 'CHO_XAC_NHAN',
    ngay_tao DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_don_dat_khach_hang
    FOREIGN KEY (ma_khach_hang)
    REFERENCES NGUOI_DUNG(ma_nguoi_dung)
    ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT fk_don_dat_xe
    FOREIGN KEY (ma_xe)
    REFERENCES XE(ma_xe)
    ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT chk_don_dat_ngay
    CHECK (ngay_tra >= ngay_nhan),

    CONSTRAINT chk_don_dat_so_ngay
    CHECK (so_ngay_thue > 0),

    CONSTRAINT chk_don_dat_gia
    CHECK (
        don_gia_ngay >= 0
        AND tong_chi_phi >= 0
    ),

    CONSTRAINT chk_don_dat_trang_thai
    CHECK (
        trang_thai_don IN (
            'CHO_XAC_NHAN',
            'DA_XAC_NHAN',
            'DANG_THUE',
            'HOAN_THANH',
            'DA_HUY',
            'TU_CHOI'
        )
    )
) ENGINE = InnoDB;

-- =====================================================
-- 9. HINH_ANH_XE
-- =====================================================

CREATE TABLE HINH_ANH_XE (
    ma_hinh_anh INT AUTO_INCREMENT PRIMARY KEY,
    ma_xe INT NOT NULL,
    duong_dan_anh VARCHAR(500) NOT NULL,
    la_anh_chinh BOOLEAN NOT NULL DEFAULT FALSE,

    CONSTRAINT fk_hinh_anh_xe
    FOREIGN KEY (ma_xe)
    REFERENCES XE(ma_xe)
    ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE = InnoDB;

-- =====================================================
-- 10. BAO_TRI_XE
-- =====================================================

CREATE TABLE BAO_TRI_XE (
    ma_bao_tri INT AUTO_INCREMENT PRIMARY KEY,
    ma_xe INT NOT NULL,
    ngay_bat_dau DATE NOT NULL,
    ngay_ket_thuc DATE,
    ly_do_bao_tri VARCHAR(500),

    CONSTRAINT fk_bao_tri_xe
    FOREIGN KEY (ma_xe)
    REFERENCES XE(ma_xe)
    ON DELETE CASCADE ON UPDATE CASCADE,

    CONSTRAINT chk_bao_tri_ngay
    CHECK (
        ngay_ket_thuc IS NULL
        OR ngay_ket_thuc >= ngay_bat_dau
    )
) ENGINE = InnoDB;

-- =====================================================
-- 11. DANH_GIA
-- =====================================================

CREATE TABLE DANH_GIA (
    ma_danh_gia INT AUTO_INCREMENT PRIMARY KEY,
    ma_xe INT NOT NULL,
    ma_khach_hang INT NOT NULL,
    so_sao INT NOT NULL,
    noi_dung TEXT,
    ngay_danh_gia DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_danh_gia_xe
    FOREIGN KEY (ma_xe)
    REFERENCES XE(ma_xe)
    ON DELETE CASCADE ON UPDATE CASCADE,

    CONSTRAINT fk_danh_gia_khach_hang
    FOREIGN KEY (ma_khach_hang)
    REFERENCES NGUOI_DUNG(ma_nguoi_dung)
    ON DELETE RESTRICT ON UPDATE CASCADE,

    CONSTRAINT chk_danh_gia_so_sao
    CHECK (so_sao BETWEEN 1 AND 5)
) ENGINE = InnoDB;

-- =====================================================
-- 12. CAC CHI MUC TOI UU TIM KIEM
-- =====================================================

-- Tim xe theo dia diem
CREATE INDEX idx_xe_dia_diem
ON XE(dia_diem);

-- Loc xe theo trang thai
CREATE INDEX idx_xe_trang_thai
ON XE(trang_thai);

-- Loc xe theo gia
CREATE INDEX idx_xe_gia_thue
ON XE(gia_thue_ngay);

-- Tim xe theo loai
CREATE INDEX idx_xe_loai
ON XE(ma_loai_xe);

-- Tim xe theo chu xe
CREATE INDEX idx_xe_chu_xe
ON XE(ma_chu_xe);

-- Tim don dat xe theo xe va khoang thoi gian
CREATE INDEX idx_don_dat_xe_kiem_tra
ON DON_DAT_XE(ma_xe, trang_thai_don, ngay_nhan, ngay_tra);

-- Tim don dat theo khach hang
CREATE INDEX idx_don_dat_khach_hang
ON DON_DAT_XE(ma_khach_hang);

-- Tim lich bao tri
CREATE INDEX idx_bao_tri_xe_kiem_tra
ON BAO_TRI_XE(ma_xe, ngay_bat_dau, ngay_ket_thuc);

-- Tim lich su cua nguoi dung
CREATE INDEX idx_lich_su_nguoi_dung
ON LICH_SU_TIM_KIEM(ma_nguoi_dung, thoi_gian_tim);

-- Tim danh gia theo xe
CREATE INDEX idx_danh_gia_xe
ON DANH_GIA(ma_xe);

-- Tim hinh anh theo xe
CREATE INDEX idx_hinh_anh_xe
ON HINH_ANH_XE(ma_xe);

-- =====================================================
-- 13. KIEM TRA CAC BANG
-- =====================================================

SHOW TABLES;
SHOW CREATE TABLE XE;

SHOW CREATE TABLE DON_DAT_XE;

SHOW INDEX FROM XE;

SHOW INDEX FROM DON_DAT_XE;
