# VR5 – MODULE TÌM KIẾM CHO THUÊ XE

## 1. Giới thiệu dự án

Dự án xây dựng module tìm kiếm cho thuê xe trên nền tảng web, sử dụng Python, Flask và MySQL.

Hệ thống cho phép khách hàng tìm kiếm xe theo địa điểm, thời gian thuê và các tiêu chí lọc. Khách hàng có thể xem thông tin xe, kiểm tra tình trạng khả dụng, tính chi phí thuê dự kiến và lựa chọn xe phù hợp.

Dự án được thực hiện bởi Nhóm 9, môn Công nghệ phần mềm, Trường Đại học Sư phạm – Đại học Đà Nẵng.

### 1.1. Thông tin dự án

| Hạng mục | Nội dung |
|---|---|
| Tên dự án | VR5 – Tìm kiếm cho thuê xe |
| Ngôn ngữ | Python |
| Framework | Flask |
| Cơ sở dữ liệu | MySQL |
| Kiến trúc | MVC |
| IDE | Visual Studio Code |
| Quản lý mã nguồn | Git và GitHub |
| Số thành viên | 6 |

### 1.2. Chức năng chính

- F01 – Tìm kiếm xe và kiểm tra khả dụng.
- F02 – Lọc và sắp xếp kết quả.
- F03 – Tính toán chi phí thuê.
- F04 – Xem chi tiết và chọn xe.
- F05 – Quản lý lịch sử tìm kiếm và gợi ý.
- F06 – Đề xuất xe.

## 2. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python | Ngôn ngữ lập trình backend |
| Flask | Xây dựng ứng dụng web |
| Flask-SQLAlchemy | Kết nối và thao tác với MySQL |
| PyMySQL | Driver kết nối MySQL |
| HTML, CSS, JavaScript | Xây dựng giao diện |
| Bootstrap | Hỗ trợ thiết kế giao diện |
| MySQL | Lưu trữ dữ liệu |
| Git | Quản lý phiên bản mã nguồn |
| GitHub | Lưu trữ và tích hợp mã nguồn |
| pytest | Kiểm thử phần mềm |

## 3. Kiến trúc hệ thống

Hệ thống được xây dựng theo mô hình MVC kết hợp Service và Repository để tách biệt giao diện, điều khiển, nghiệp vụ và truy cập dữ liệu.

### 3.1. Các lớp trong hệ thống

| Thành phần | Trách nhiệm |
|---|---|
| Model | Định nghĩa dữ liệu và quan hệ giữa các bảng |
| View | Hiển thị giao diện và kết quả cho người dùng |
| Controller | Tiếp nhận request, gọi Service và trả kết quả |
| Service | Xử lý nghiệp vụ của từng chức năng |
| Repository | Truy vấn và thao tác với cơ sở dữ liệu |

### 3.2. Cấu trúc thư mục

```text
VR5-Car-Rental-Search/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   │
│   ├── common/
│   │   ├── base_controller.py
│   │   ├── base_service.py
│   │   ├── base_repository.py
│   │   ├── validators.py
│   │   ├── exceptions.py
│   │   └── constants.py
│   │
│   ├── models/
│   │   ├── base.py
│   │   ├── nguoi_dung.py
│   │   ├── xe.py
│   │   ├── loai_xe.py
│   │   ├── lich_su_tim_kiem.py
│   │   ├── don_dat_xe.py
│   │   ├── hinh_anh_xe.py
│   │   ├── bao_tri_xe.py
│   │   ├── tien_ich.py
│   │   └── danh_gia.py
│   │
│   ├── repositories/
│   │   ├── xe_repository.py
│   │   ├── lich_su_repository.py
│   │   └── danh_gia_repository.py
│   │
│   ├── services/
│   │   ├── search_service.py
│   │   ├── availability_service.py
│   │   ├── filter_service.py
│   │   ├── pricing_service.py
│   │   ├── history_service.py
│   │   └── recommendation_service.py
│   │
│   ├── controllers/
│   │   ├── search_controller.py
│   │   ├── filter_controller.py
│   │   ├── pricing_controller.py
│   │   ├── history_controller.py
│   │   ├── detail_controller.py
│   │   └── recommendation_controller.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── search/
│   │   │   ├── index.html
│   │   │   └── results.html
│   │   ├── vehicle/
│   │   │   └── detail.html
│   │   └── components/
│   │       ├── search_form.html
│   │       ├── filter_sidebar.html
│   │       └── vehicle_card.html
│   │
│   └── static/
│       ├── css/
│       ├── js/
│       └── images/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── conftest.py
│
├── database/
│   ├── schema.sql
│   └── seed.sql
│
├── docs/
│   ├── architecture.md
│   └── api.md
│
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

Đây là cấu trúc đích của dự án. Các thư mục và file được tạo theo từng giai đoạn, không bắt buộc phải có đầy đủ ngay từ đầu.

## 4. Phân công công việc cho 6 thành viên

Mỗi thành viên chịu trách nhiệm chính một module nghiệp vụ, bao gồm Controller, Service, View và kiểm thử tương ứng.

### 4.1. Bảng phân công

| STT | Thành viên | Module | Nhiệm vụ |
|---|---|---|---|
| 1 | Phan Thị Thanh Huyền | F01 – Tìm kiếm và kiểm tra khả dụng | Tìm kiếm xe, kiểm tra ngày thuê, kiểm tra tình trạng xe |
| 2 | Nguyễn Võ Khánh Linh | F02 – Lọc và sắp xếp | Lọc xe theo tiêu chí, kết hợp nhiều bộ lọc, sắp xếp kết quả |
| 3 | Thới Đình Thị Thanh Lũy | F03 – Tính chi phí thuê | Tính số ngày thuê, tính tổng chi phí, cập nhật chi phí |
| 4 | Đoàn Thị Thảo Trâm | F04 – Xem chi tiết và chọn xe | Hiển thị thông tin chi tiết xe, xử lý lựa chọn xe |
| 5 | Đồng Ngọc Phúc | F05 – Lịch sử tìm kiếm và gợi ý | Lưu lịch sử, sử dụng lại điều kiện tìm kiếm, gợi ý từ khóa |
| 6 | Trần Xuân Sang | F06 – Đề xuất xe | Xếp hạng xe, đề xuất và hiển thị xe phù hợp |

### 4.2. Phân công chi tiết

#### Thành viên 1 – Phan Thị Thanh Huyền

**Module F01: Tìm kiếm xe và kiểm tra khả dụng**

Các công việc:

- Xây dựng form tìm kiếm theo địa điểm, ngày nhận và ngày trả.
- Kiểm tra dữ liệu tìm kiếm hợp lệ.
- Tính số ngày thuê.
- Kiểm tra xe đã đặt, đang thuê hoặc đang bảo trì.
- Truy vấn danh sách xe phù hợp.
- Hiển thị kết quả tìm kiếm.
- Kiểm thử US01, US04, US07.

File phụ trách chính:

```text
app/controllers/search_controller.py
app/services/search_service.py
app/services/availability_service.py
app/templates/search/index.html
app/templates/search/results.html
```

Nhánh Git:

```text
feature/search
```

#### Thành viên 2 – Nguyễn Võ Khánh Linh

**Module F02: Lọc và sắp xếp kết quả**

Các công việc:

- Lọc theo loại xe, hãng xe, số chỗ, giá thuê, nhiên liệu và tiện ích.
- Kết hợp nhiều tiêu chí lọc theo logic AND.
- Sắp xếp theo giá tăng dần, giảm dần và đánh giá.
- Xây dựng giao diện bộ lọc.
- Kiểm thử US03.

File phụ trách chính:

```text
app/controllers/filter_controller.py
app/services/filter_service.py
app/templates/components/filter_sidebar.html
```

Nhánh Git:

```text
feature/filter
```

#### Thành viên 3 – Thới Đình Thị Thanh Lũy

**Module F03: Tính toán chi phí thuê**

Các công việc:

- Xây dựng Pricing Service.
- Tính số ngày thuê.
- Tính tổng chi phí thuê dự kiến.
- Cập nhật chi phí khi thay đổi ngày nhận hoặc ngày trả.
- Kiểm tra dữ liệu ngày và giá thuê.
- Kiểm thử US05.

File phụ trách chính:

```text
app/controllers/pricing_controller.py
app/services/pricing_service.py
```

Nhánh Git:

```text
feature/pricing
```

#### Thành viên 4 – Đoàn Thị Thảo Trâm

**Module F04: Xem chi tiết và chọn xe**

Các công việc:

- Xây dựng trang chi tiết xe.
- Hiển thị tên xe, hình ảnh, giá thuê, số chỗ, tình trạng và đánh giá.
- Xử lý việc khách hàng lựa chọn xe.
- Tích hợp giao diện chi tiết với danh sách kết quả.
- Kiểm thử US06, US08.

File phụ trách chính:

```text
app/controllers/detail_controller.py
app/templates/vehicle/detail.html
app/templates/components/vehicle_card.html
```

Nhánh Git:

```text
feature/vehicle-detail
```

#### Thành viên 5 – Đồng Ngọc Phúc

**Module F05: Lịch sử tìm kiếm và gợi ý**

Các công việc:

- Lưu điều kiện tìm kiếm gần đây.
- Hiển thị lịch sử tìm kiếm.
- Cho phép sử dụng lại điều kiện tìm kiếm.
- Xây dựng chức năng gợi ý từ khóa.
- Kiểm thử US02.

File phụ trách chính:

```text
app/controllers/history_controller.py
app/services/history_service.py
app/repositories/lich_su_repository.py
```

Nhánh Git:

```text
feature/search-history
```

#### Thành viên 6 – Trần Xuân Sang

**Module F06: Đề xuất xe**

Các công việc:

- Xây dựng Recommendation Service.
- Xếp hạng xe theo lượt thuê, đánh giá và mức độ yêu thích.
- Hiển thị danh sách xe đề xuất.
- Tái sử dụng Model và giao diện dùng chung.
- Kiểm thử chức năng đề xuất xe.

File phụ trách chính:

```text
app/controllers/recommendation_controller.py
app/services/recommendation_service.py
```

Nhánh Git:

```text
feature/recommendation
```

## 5. Các module dùng chung

Các thành phần dùng chung được thống nhất trước khi phát triển module nghiệp vụ.

| Thành phần | Trách nhiệm chính |
|---|---|
| Flask App Factory | Khởi tạo ứng dụng Flask |
| Config | Cấu hình ứng dụng và database |
| Base Controller | Cấu trúc Controller cơ sở |
| Base Service | Các phương thức dùng chung của Service |
| Base Repository | Các phương thức truy cập dữ liệu cơ sở |
| Validators | Kiểm tra dữ liệu đầu vào |
| Exceptions | Quản lý lỗi nghiệp vụ |
| Constants | Các giá trị và trạng thái dùng chung |
| Models | Định nghĩa các bảng dữ liệu |
| Base View | Khung giao diện chung |
| Vehicle Card | Giao diện hiển thị một xe |
| Database Schema | Cấu trúc database thống nhất |

Các thành phần dùng chung không được tự ý thay đổi bởi từng thành viên. Khi cần sửa, phải thông báo và thống nhất với nhóm trước khi tạo Pull Request.

### 5.1. Quan hệ kế thừa

```text
BaseController
    ├── SearchController
    ├── FilterController
    ├── PricingController
    ├── HistoryController
    ├── DetailController
    └── RecommendationController


BaseService
    ├── SearchService
    ├── AvailabilityService
    ├── FilterService
    ├── PricingService
    ├── HistoryService
    └── RecommendationService


BaseRepository
    ├── XeRepository
    ├── LichSuRepository
    └── DanhGiaRepository
```

Các module nghiệp vụ sử dụng chung Model và Repository, không tự xây dựng các bản sao của cùng một thành phần.

## 6. Cài đặt môi trường phát triển trên local

Mỗi thành viên thực hiện các bước sau trên máy tính cá nhân.

### 6.1. Cài đặt công cụ

Cài đặt:

- Python 3.11 hoặc phiên bản đã thống nhất.
- Visual Studio Code.
- Git.
- MySQL Server.
- MySQL Workbench.
- Extension Python và Python Debugger trong VS Code.

Kiểm tra cài đặt:

```bash
python --version
git --version
mysql --version
```

### 6.2. Clone repository

Mở VS Code, chọn Terminal → New Terminal.

```bash
git clone https://github.com/USERNAME/VR5-Car-Rental-Search.git
```

Thay `USERNAME` bằng tên tài khoản hoặc tổ chức sở hữu repository.

Di chuyển vào thư mục dự án:

```bash
cd VR5-Car-Rental-Search
```

Mở dự án:

```bash
code .
```

Nếu lệnh `code .` không hoạt động, chọn File → Open Folder trong VS Code.

### 6.3. Tạo môi trường ảo Python

```bash
python -m venv .venv
```

Kích hoạt môi trường trên Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Nếu sử dụng Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Sau khi kích hoạt, terminal sẽ hiển thị tiền tố `(.venv)`.

### 6.4. Cài đặt thư viện

```bash
pip install -r requirements.txt
```

Nếu nhóm chưa có `requirements.txt`, có thể cài đặt các thư viện ban đầu:

```bash
pip install flask flask-sqlalchemy pymysql python-dotenv pytest
```

Sau khi cài đặt, cập nhật danh sách thư viện:

```bash
pip freeze > requirements.txt
```

Lưu ý: Chỉ cập nhật `requirements.txt` khi đã thống nhất với nhóm để tránh ghi đè danh sách thư viện của người khác.

## 7. Cấu hình MySQL

### 7.1. Tạo database

Mở MySQL Workbench và chạy:

```sql
CREATE DATABASE module_tim_kiem_thue_xe
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### 7.2. Import cấu trúc database

Chạy file:

```text
database/schema.sql
```

File này chứa cấu trúc các bảng đã thống nhất của dự án.

Nếu có dữ liệu mẫu, chạy tiếp:

```text
database/seed.sql
```

Không tự ý sửa schema hoặc thêm trường dữ liệu nếu chưa thống nhất với thành viên phụ trách database.

### 7.3. Tạo file môi trường

Tạo file `.env` trong thư mục gốc:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=mysql+pymysql://root:your_password@localhost/module_tim_kiem_thue_xe
```

Thay `your_password` bằng mật khẩu MySQL trên máy cá nhân.

Không đưa file `.env` lên GitHub.

File `.env.example` chỉ chứa các biến môi trường mẫu, không chứa mật khẩu thật.

## 8. Chạy ứng dụng trên local

Sau khi cài đặt môi trường và cấu hình database:

```bash
python run.py
```

Nếu ứng dụng chạy thành công, mở trình duyệt tại:

```text
http://127.0.0.1:5000
```

Mỗi thành viên cần kiểm tra ứng dụng hoạt động trước khi bắt đầu phát triển module.

## 9. Quy trình làm việc với Git và GitHub

### 9.1. Quy tắc nhánh

Không phát triển trực tiếp trên `main`.

Mỗi thành viên sử dụng nhánh riêng:

| Module | Nhánh |
|---|---|
| Tìm kiếm | `feature/search` |
| Lọc | `feature/filter` |
| Tính chi phí | `feature/pricing` |
| Chi tiết xe | `feature/vehicle-detail` |
| Lịch sử tìm kiếm | `feature/search-history` |
| Đề xuất xe | `feature/recommendation` |

### 9.2. Tạo nhánh làm việc

Ví dụ thành viên phụ trách F02:

```bash
git checkout main
git pull origin main
git checkout -b feature/filter
```

### 9.3. Phát triển module

Thành viên chỉ làm việc trong phạm vi module được giao.

Trước khi commit, kiểm tra:

```bash
git status
```

Chạy kiểm thử:

```bash
pytest
```

Nếu đã hoàn thành phần việc:

```bash
git add app/
git commit -m "feat: implement vehicle filtering"
```

### 9.4. Push code lên GitHub

```bash
git push -u origin feature/filter
```

Các lần tiếp theo:

```bash
git add .
git commit -m "feat: update vehicle filtering"
git push
```

Không đưa các file sau lên GitHub:

```text
.venv/
.env
__pycache__/
*.pyc
.pytest_cache/
```

### 9.5. Tạo Pull Request

Sau khi hoàn thành module:

1. Truy cập repository trên GitHub.
2. Chọn Pull requests.
3. Chọn New pull request.
4. Chọn nhánh module làm nhánh nguồn.
5. Chọn `main` làm nhánh đích.
6. Viết mô tả các chức năng đã hoàn thành.
7. Gửi Pull Request để review.
8. Chỉ merge khi đã kiểm tra và kiểm thử thành công.

Không merge code chưa kiểm thử hoặc đang có lỗi.

### 9.6. Cập nhật code mới nhất

Sau khi các module khác được merge vào `main`:

```bash
git checkout main
git pull origin main
```

Chuyển lại nhánh đang làm:

```bash
git checkout feature/filter
```

Đồng bộ code mới:

```bash
git merge main
```

Nếu có xung đột, giải quyết xung đột và chạy lại test trước khi tiếp tục.

## 10. Quy tắc lập trình

### 10.1. Quy tắc đặt tên

| Thành phần | Quy tắc | Ví dụ |
|---|---|---|
| File Python | snake_case | `search_service.py` |
| Class | PascalCase | `SearchService` |
| Hàm | snake_case | `search_vehicles()` |
| Biến | snake_case | `vehicle_list` |
| Hằng số | UPPER_SNAKE_CASE | `MAX_PRICE` |
| Branch | feature/tên-module | `feature/search` |

### 10.2. Quy tắc kiến trúc

- Controller không viết truy vấn SQL trực tiếp.
- View không xử lý nghiệp vụ tính giá hoặc kiểm tra khả dụng.
- Service không phụ thuộc vào giao diện HTML.
- Repository chịu trách nhiệm truy cập dữ liệu.
- Model phản ánh cấu trúc database đã thống nhất.
- Các module sử dụng thành phần dùng chung thay vì viết lại.
- Không tự ý thay đổi cấu trúc thư mục, API hoặc schema.

### 10.3. Quy tắc commit

Sử dụng các tiền tố:

```text
feat: thêm chức năng
fix: sửa lỗi
test: bổ sung kiểm thử
refactor: tái cấu trúc code
docs: cập nhật tài liệu
chore: công việc cấu hình
```

Ví dụ:

```text
feat: add vehicle search
feat: implement vehicle filtering
fix: validate rental dates
test: add pricing test cases
docs: update installation guide
```

## 11. Kiểm thử

Dự án sử dụng pytest để kiểm thử.

### 11.1. Kiểm thử đơn vị

```bash
pytest tests/unit/
```

Kiểm thử các Service độc lập với database thật khi có thể.

### 11.2. Kiểm thử tích hợp

```bash
pytest tests/integration/
```

Kiểm thử các module khi kết nối với database và các thành phần khác.

### 11.3. Các trường hợp cần kiểm tra

- Tìm kiếm với dữ liệu hợp lệ.
- Ngày nhận lớn hơn hoặc bằng ngày trả.
- Thiếu ngày nhận hoặc ngày trả.
- Xe đã được đặt, đang thuê hoặc bảo trì.
- Lọc theo nhiều tiêu chí.
- Tính số ngày thuê và tổng chi phí.
- Không tìm thấy xe phù hợp.
- Xem chi tiết và chọn xe.
- Lưu và sử dụng lại lịch sử tìm kiếm.
- Hiển thị danh sách xe đề xuất.

Các trường hợp kiểm thử chi tiết được thực hiện theo 27 Test Case trong tài liệu yêu cầu.

## 12. Quy trình tích hợp và bàn giao

Mỗi thành viên cần hoàn thành các bước:

1. Hoàn thành Controller, Service và View của module.
2. Kiểm thử module trên local.
3. Kiểm tra không có lỗi cú pháp hoặc lỗi import.
4. Commit code trên nhánh riêng.
5. Push code lên GitHub.
6. Tạo Pull Request.
7. Gửi thành viên phụ trách tích hợp review.
8. Sửa lỗi nếu có.
9. Merge sau khi được chấp thuận.

Sau khi tất cả module được tích hợp, nhóm chạy kiểm thử hệ thống và hoàn thiện tài liệu báo cáo.

## 13. Checklist hoàn thành module

- [ ] Đã hoàn thành chức năng được phân công.
- [ ] Đã tuân thủ kiến trúc MVC.
- [ ] Đã sử dụng Model và thành phần dùng chung.
- [ ] Đã kiểm thử các Test Case được giao.
- [ ] Module chạy được trên local.
- [ ] Không có lỗi cú pháp hoặc lỗi import.
- [ ] Không có mật khẩu hoặc thông tin cá nhân trong code.
- [ ] Đã cập nhật tài liệu module.
- [ ] Đã commit code trên nhánh riêng.
- [ ] Đã push code lên GitHub.
- [ ] Đã tạo Pull Request.
- [ ] Đã được review và tích hợp vào `main`.

## 14. Tài liệu tham khảo

- File yêu cầu và thiết kế: `09_VR5_requirement_design.docx`.
- Tài liệu Flask: https://flask.palletsprojects.com/
- Tài liệu SQLAlchemy: https://docs.sqlalchemy.org/
- Tài liệu Git: https://git-scm.com/doc
- Tài liệu GitHub: https://docs.github.com/

---

**Lưu ý:** README này là tài liệu hướng dẫn phát triển dự án. Các thông tin như tên repository, tài khoản GitHub, cấu hình MySQL và các file dùng chung cần được cập nhật theo cấu trúc thực tế của nhóm khi triển khai.
