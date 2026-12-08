
# F03 – PRICING MODULE

## 1. Thông tin chung

- Dự án: VR5 – Car Rental Search
- Module: F03 – Pricing
- Thành viên phụ trách: Thới Đình Thị Thanh Lũy
- Nhánh phát triển: feature/pricing
- User Story: US05
- Test Case nghiệp vụ: TC19, TC20, TC21
- Ngôn ngữ lập trình: Python 3.13.11
- Framework: Flask
- Database: MySQL-compatible
- Công cụ kiểm thử: pytest, pytest-cov
- Trạng thái: Hoàn thành triển khai và kiểm thử F03,
  chờ rà soát cuối và tích hợp vào nhánh chung.

## 2. Mục tiêu chức năng

Module F03 chịu trách nhiệm xử lý nghiệp vụ tính
số ngày thuê và tổng chi phí thuê xe dự kiến,
giúp khách hàng biết được chi phí trước khi
lựa chọn phương tiện.

Các chức năng chính:

- Kiểm tra tính hợp lệ của ngày nhận và ngày trả xe.
- Tính số ngày thuê.
- Lấy đơn giá thuê xe từ database.
- Tính tổng chi phí thuê dự kiến.
- Tính lại chi phí khi thay đổi thời gian thuê.
- Hiển thị chi phí trên trang kết quả tìm kiếm.
- Cung cấp API tính chi phí thuê xe.
- Xử lý các trường hợp dữ liệu không hợp lệ.

## 3. Phạm vi triển khai

### 3.1. Các file tạo mới

| File | Chức năng |
|---|---|
| app/services/pricing_service.py | Xử lý nghiệp vụ tính chi phí |
| app/controllers/pricing_controller.py | Xử lý Pricing API |
| tests/test_pricing_service.py | Unit Test cho Pricing Service |
| tests/test_pricing_api.py | Kiểm thử Pricing API |
| docs/F03_PRICING.md | Tài liệu bàn giao F03 |

### 3.2. Các file dùng chung được chỉnh sửa

| File | Nội dung thay đổi |
|---|---|
| app/__init__.py | Đăng ký Pricing Blueprint |
| app/repositories/xe_repository.py | Bổ sung phương thức lấy đơn giá xe |
| app/controllers/search_controller.py | Tích hợp kết quả tính chi phí |
| app/services/search_service.py | Sử dụng chung nghiệp vụ kiểm tra ngày thuê |
| app/templates/search/results.html | Hiển thị số ngày và tổng chi phí dự kiến |

## 4. Kiến trúc hệ thống

Module F03 được triển khai theo kiến trúc
MVC kết hợp Service và Repository.

### 4.1. Controller

Pricing Controller chịu trách nhiệm:

- Tiếp nhận yêu cầu từ client.
- Đọc các tham số đầu vào.
- Gọi Pricing Service để kiểm tra dữ liệu.
- Gọi XeRepository để lấy đơn giá.
- Trả về dữ liệu JSON.
- Xử lý các trường hợp ngoại lệ.

### 4.2. Service

Pricing Service chịu trách nhiệm:

- Kiểm tra ngày nhận và ngày trả.
- Tính số ngày thuê.
- Kiểm tra đơn giá.
- Tính tổng chi phí thuê.
- Sử dụng Decimal để xử lý dữ liệu tiền tệ.

### 4.3. Repository

XeRepository chịu trách nhiệm truy xuất dữ liệu.

Phương thức được bổ sung:

    get_daily_price(ma_xe)

Phương thức trả về đơn giá thuê của xe
theo mã xe hoặc None nếu không tìm thấy.

### 4.4. Luồng xử lý Pricing API

    Client
      |
      v
    Pricing Controller
      |
      +--> Pricing Service: Kiểm tra ngày thuê
      |
      +--> XeRepository: Lấy đơn giá
      |         |
      |         v
      |      Database
      |
      +--> Pricing Service: Tính chi phí
      |
      v
    JSON Response

## 5. Quy tắc nghiệp vụ

### 5.1. Tính số ngày thuê

Công thức:

    so_ngay_thue = max(1, ngay_tra - ngay_nhan)

Trong đó hiệu hai ngày được tính theo số ngày.

Ví dụ:

| Ngày nhận | Ngày trả | Số ngày thuê |
|---|---|---:|
| 2026-12-10 | 2026-12-13 | 3 |
| 2026-12-11 | 2026-12-15 | 4 |
| 2026-12-10 | 2026-12-10 | 1 |

Trường hợp nhận và trả xe cùng ngày được tính
tối thiểu một ngày thuê, phù hợp với cách xử lý
hiện tại của module F01.

Nhóm đã xác nhận: nhận và trả xe cùng ngày được phép và tính phí tối thiểu 1 ngày thuê.

### 5.2. Tính tổng chi phí thuê

Công thức:

    tong_chi_phi = so_ngay_thue * don_gia_ngay

Ví dụ:

| Số ngày | Đơn giá (VNĐ/ngày) | Tổng chi phí (VNĐ) |
|---:|---:|---:|
| 1 | 500000 | 500000 |
| 3 | 500000 | 1500000 |
| 4 | 500000 | 2000000 |

Chi phí trên là chi phí dự kiến,
chưa bao gồm các khoản phụ phí nếu có.

### 5.3. Kiểm tra dữ liệu đầu vào

- Ngày nhận và ngày trả không được bỏ trống.
- Ngày được phân tích theo định dạng YYYY-MM-DD.
- Ngày nhận không được trước ngày hiện tại.
- Ngày trả không được trước ngày nhận.
- Số ngày thuê phải là số nguyên dương.
- Đơn giá thuê phải là giá trị số hữu hạn.
- Đơn giá thuê không được âm.
- Mã xe phải là số nguyên dương.
- Xe phải tồn tại trong database để tính giá qua API.

## 6. Các phương thức của Pricing Service

| Phương thức | Chức năng |
|---|---|
| validate_dates(ngay_nhan, ngay_tra) | Kiểm tra ngày thuê |
| calculate_rental_days(ngay_nhan, ngay_tra) | Tính số ngày thuê |
| calculate_total_cost(so_ngay_thue, don_gia_ngay) | Tính tổng chi phí |
| calculate_pricing(ngay_nhan, ngay_tra, don_gia_ngay) | Tổng hợp kết quả tính giá |

## 7. Tài liệu Pricing API

### 7.1. Endpoint

    GET /api/pricing/calculate

### 7.2. Tham số đầu vào

| Tham số | Kiểu dữ liệu | Bắt buộc |
|---|---|---|
| ma_xe | Integer | Có |
| ngay_nhan | String (YYYY-MM-DD) | Có |
| ngay_tra | String (YYYY-MM-DD) | Có |

### 7.3. Ví dụ Request

    GET /api/pricing/calculate?ma_xe=1&ngay_nhan=2026-12-10&ngay_tra=2026-12-13

Ngày trong ví dụ chỉ mang tính minh họa.
Khi kiểm thử thực tế, cần sử dụng ngày nhận
không trước ngày hiện tại.

### 7.4. Response thành công

HTTP Status: 200 OK

    {
        "success": true,
        "data": {
            "ma_xe": 1,
            "so_ngay_thue": 3,
            "don_gia_ngay": "500000.00",
            "tong_chi_phi": "1500000.00"
        }
    }

Các giá trị tiền tệ được trả về dưới dạng chuỗi
để giữ độ chính xác của Decimal.

### 7.5. Response thất bại

Ví dụ khi ngày trả trước ngày nhận:

HTTP Status: 400 Bad Request

    {
        "success": false,
        "message": "Ngày trả phải lớn hơn hoặc bằng ngày nhận"
    }

### 7.6. Danh sách HTTP Status

| HTTP Status | Ý nghĩa |
|---|---|
| 200 | Tính chi phí thành công |
| 400 | Dữ liệu đầu vào không hợp lệ |
| 404 | Không tìm thấy xe |
| 500 | Lỗi hệ thống |

API tính giá không thay thế chức năng kiểm tra
tình trạng khả dụng của xe thuộc F01.

## 8. Tích hợp giao diện

Module F03 được tích hợp vào trang:

    app/templates/search/results.html

Thông tin hiển thị trên mỗi thẻ xe:

- Đơn giá thuê theo ngày.
- Số ngày thuê.
- Tổng chi phí thuê dự kiến.

Ví dụ:

    500.000 VNĐ/ngày
    Số ngày thuê: 3 ngày
    Tổng chi phí dự kiến: 1.500.000 VNĐ

Khi người dùng thay đổi ngày thuê và thực hiện
tìm kiếm lại, hệ thống tính lại chi phí dự kiến
theo khoảng thời gian mới.

Việc cập nhật hiện tại thực hiện thông qua
gửi lại yêu cầu tìm kiếm, không phải cập nhật
tức thời khi thay đổi trường ngày.

## 9. Hướng dẫn thiết lập môi trường

### 9.1. Yêu cầu

- Python 3.13.x.
- Flask.
- Flask-SQLAlchemy.
- PyMySQL.
- python-dotenv.
- pytest.
- MySQL hoặc môi trường database tương thích.
- pytest-cov nếu cần đo Code Coverage.

### 9.2. Tạo môi trường ảo

    py -3.13 -m venv .venv

Kích hoạt trên Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

### 9.3. Cài đặt thư viện

    python -m pip install -r requirements.txt

Cài đặt công cụ đo Coverage:

    python -m pip install pytest-cov

Phiên bản sử dụng khi kiểm thử:

- pytest: 9.2.0
- pytest-cov: 7.1.0
- coverage: 7.18.0

### 9.4. Cấu hình database

Tạo file .env tại thư mục gốc của dự án.

Ví dụ cấu hình môi trường phát triển cục bộ:

    SECRET_KEY=your-local-development-key
    DB_USER=root
    DB_PASSWORD=
    DB_HOST=localhost
    DB_PORT=3306
    DB_NAME=module_tim_kiem_thue_xe_dev
    TEST_DB_NAME=module_tim_kiem_thue_xe_dev

Điều chỉnh thông tin kết nối theo môi trường
của từng thành viên.

TEST_DB_NAME dùng để xác nhận database
được phép sử dụng khi kiểm thử Pricing API.

Biến này không tự tạo database hoặc tự chuyển
kết nối sang database kiểm thử.

Không sử dụng database production để chạy test.

### 9.5. Chuẩn bị dữ liệu

Import schema và seed của nhóm vào database DEV.

Lưu ý: cần kiểm tra các câu lệnh USE, CREATE
và DROP trong file SQL trước khi import để tránh
thao tác nhầm trên database đang sử dụng.

Bộ Integration Test hiện yêu cầu:

- Xe mã 1 tồn tại.
- Đơn giá xe mã 1 là 500000.00 VNĐ/ngày.
- Xe mã 999999 không tồn tại.

### 9.6. Chạy ứng dụng

    python run.py

Truy cập:

    http://127.0.0.1:5000

## 10. Kiểm thử phần mềm

### 10.1. Phương pháp kiểm thử

Các Test Case được xây dựng theo mô hình AAA:

- Arrange: Chuẩn bị dữ liệu.
- Act: Thực thi chức năng cần kiểm thử.
- Assert: So sánh kết quả thực tế với kỳ vọng.

Phạm vi kiểm thử gồm:

- Luồng xử lý thành công.
- Luồng xử lý thất bại.
- Giá trị biên.
- Kiểm thử tích hợp.
- Kiểm thử hồi quy.

### 10.2. Unit Test

File:

    tests/test_pricing_service.py

Lệnh thực thi:

    python -m pytest tests/test_pricing_service.py -v

Kết quả xác nhận:

    18 passed

Unit Test của Pricing Service không yêu cầu
truy vấn database thực tế.

### 10.3. Kiểm thử Pricing API

File:

    tests/test_pricing_api.py

Lệnh thực thi:

    python -m pytest tests/test_pricing_api.py -v

Phạm vi:

- 12 Integration Test sử dụng database.
- 1 Test xử lý ngoại lệ với Repository giả lập.

Test HTTP 500 sử dụng monkeypatch để giả lập
RuntimeError tại Repository, không làm gián đoạn
database thực tế.

### 10.4. Kết quả TC19 – TC21

| Test Case | Nội dung | Kỳ vọng | Thực tế | Kết quả |
|---|---|---|---|---|
| TC19 | Tính số ngày thuê | 3 ngày | 3 ngày | PASS |
| TC20 | Tính tổng chi phí | 1500000 VNĐ | 1500000 VNĐ | PASS |
| TC21 | Thay đổi thời gian thuê | 2000000 VNĐ | 2000000 VNĐ | PASS |

### 10.5. Danh sách kiểm thử Pricing API

| Mã Test | Nội dung | HTTP | Kết quả |
|---|---|---:|---|
| IT-F03-01 | Tính chi phí thành công | 200 | PASS |
| IT-F03-02 | Tính lại khi thay đổi ngày | 200 | PASS |
| IT-F03-03 | Thuê xe cùng ngày | 200 | PASS |
| IT-F03-04 | Thiếu ngày nhận | 400 | PASS |
| IT-F03-05 | Thiếu ngày trả | 400 | PASS |
| IT-F03-06 | Sai định dạng ngày | 400 | PASS |
| IT-F03-07 | Ngày trả trước ngày nhận | 400 | PASS |
| IT-F03-08 | Ngày nhận trong quá khứ | 400 | PASS |
| IT-F03-09 | Thiếu mã xe | 400 | PASS |
| IT-F03-10 | Mã xe không hợp lệ | 400 | PASS |
| IT-F03-11 | Mã xe bằng 0 | 400 | PASS |
| IT-F03-12 | Xe không tồn tại | 404 | PASS |
| IT-F03-13 | Lỗi hệ thống giả lập | 500 | PASS |

### 10.6. Tổng hợp kết quả F03

| Loại kiểm thử | Tổng | PASS | FAIL |
|---|---:|---:|---:|
| Unit Test | 18 | 18 | 0 |
| Integration Test | 12 | 12 | 0 |
| API Test với Repository giả lập | 1 | 1 | 0 |
| Tổng cộng | 31 | 31 | 0 |

- Tỷ lệ PASS: 100%.
- Thời gian lượt chạy có đo Coverage: 2.41 giây.
- Ngày kiểm thử: 07/12/2026.


### 10.7. Kiểm thử hồi quy

Lệnh thực thi:

    python -m pytest tests -v

Môi trường kiểm thử:

- Hệ điều hành: Windows.
- Python: 3.13.11.
- pytest: 9.2.0.
- pytest-cov: 7.1.0.
- Database: module_tim_kiem_thue_xe_dev.
- Ngày kiểm thử: 07/12/2026.

Kết quả kiểm thử hồi quy cuối cùng:

    collected 44 items
    44 passed in 1.51s

| Phạm vi kiểm thử | Tổng | PASS | FAIL |
|---|---:|---:|---:|
| F03 - Unit Test | 18 | 18 | 0 |
| F03 - Integration Test | 12 | 12 | 0 |
| F03 - API Mock Test | 1 | 1 | 0 |
| F01 - Search & Availability | 13 | 13 | 0 |
| Tổng cộng | 44 | 44 | 0 |

Tỷ lệ Test Case thành công: 100%.

Kết quả xác nhận các thay đổi của F03 không
gây lỗi hồi quy trong 13 Test Case hiện có
của module F01.

Toàn bộ 31 Test Case của F03 và 13 Test Case
của F01 đều thực thi thành công.

Chưa xác nhận khả năng tương thích với các
module khác chưa được tích hợp vào nhánh này.

## 11. Code Coverage

### 11.1. Lệnh đo Coverage

    python -m pytest tests/test_pricing_service.py tests/test_pricing_api.py --cov=app.services.pricing_service --cov=app.controllers.pricing_controller --cov-branch --cov-report=term-missing -v

### 11.2. Kết quả đo

| File | Statements | Miss | Branch | BrPart | Coverage |
|---|---:|---:|---:|---:|---:|
| pricing_controller.py | 23 | 0 | 4 | 0 | 100% |
| pricing_service.py | 41 | 0 | 12 | 0 | 100% |
| TOTAL | 64 | 0 | 16 | 0 | 100% |

### 11.3. Đánh giá

- Statement Coverage: 100%.
- Branch Coverage: 100%.
- Không còn câu lệnh chưa được thực thi.
- Không còn nhánh chưa được bao phủ theo báo cáo.

Kết quả chỉ áp dụng cho Pricing Service
và Pricing Controller, không đại diện cho
toàn bộ mã nguồn dự án.

Coverage 100% không đồng nghĩa với việc
phần mềm hoàn toàn không có lỗi.

## 12. Hướng dẫn tích hợp

Khi tích hợp F03 vào nhánh chung, cần:

1. Rà soát Pricing Service và Pricing Controller.
2. Kiểm tra đăng ký Pricing Blueprint.
3. Giữ phương thức get_daily_price trong XeRepository.
4. Thống nhất nghiệp vụ kiểm tra ngày thuê với F01.
5. Giữ các trường dữ liệu chi phí trên giao diện.
6. Kiểm tra tương thích với F02, F04, F05 và F06.
7. Chạy lại toàn bộ bộ kiểm thử sau khi tích hợp.
8. Xử lý xung đột mã nguồn nếu phát sinh.

Không ghi đè các thay đổi của thành viên khác
trong quá trình merge.

## 13. Bảo mật và quản lý mã nguồn

Không đưa các file sau lên GitHub:

- .env
- .venv/
- __pycache__/
- .pytest_cache/
- .coverage
- htmlcov/

Không đưa mật khẩu hoặc thông tin kết nối
database thực tế vào mã nguồn.

Mã nguồn F03 được phát triển trên nhánh:

    feature/pricing

Thực hiện Pull Request để nhóm trưởng
rà soát trước khi merge vào nhánh chung.

## 14. Hạn chế và lưu ý

- Chi phí hiện tại chỉ tính theo số ngày thuê
  và đơn giá thuê theo ngày.
- Chưa tính phụ phí, thuế hoặc khuyến mãi.
- Pricing API không xác nhận xe còn khả dụng.
- Integration Test phụ thuộc dữ liệu seed.
- Stored Procedure cũ chưa đồng bộ hoàn toàn
  với nghiệp vụ Python về thuê cùng ngày.
- Flask hiện không gọi Stored Procedure cũ.
- Quy tắc thuê cùng ngày đã được nhóm xác nhận: tính phí 1 ngày.
- Cấu hình TEST_DB_NAME cần thống nhất trong nhóm.
- Cần rà soát các file dùng chung với F01.
- Chưa xác nhận tương thích với toàn bộ module khác.
- Cần kiểm thử lại sau khi merge nhánh chung.

## 15. Kết luận

Module F03 đã hoàn thành các chức năng
tính số ngày thuê, tính tổng chi phí,
kiểm tra dữ liệu đầu vào và cung cấp Pricing API.

Các yêu cầu nghiệp vụ TC19, TC20 và TC21
đã được kiểm thử thành công.


Kết quả kiểm thử F03:

- 18/18 Unit Test PASS.
- 12/12 Integration Test PASS.
- 1/1 API Mock Test PASS.
- Tổng cộng F03: 31/31 Test Case PASS.
- Kiểm thử hồi quy F01: 13/13 Test Case PASS.
- Tổng kiểm thử hồi quy: 44/44 Test Case PASS.
- Thời gian kiểm thử hồi quy: 1.51 giây.
- Pricing Service Coverage: 100%.
- Pricing Controller Coverage: 100%.
- Statement Coverage: 100% trong phạm vi đo.
- Branch Coverage: 100% trong phạm vi đo.

Module sẵn sàng để rà soát cuối,
tạo Pull Request và tích hợp sau khi
được nhóm phê duyệt.
