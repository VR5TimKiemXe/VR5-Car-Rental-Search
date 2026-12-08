# VR5 – MODULE TÌM KIẾM CHO THUÊ XE

## 1. Giới thiệu dự án

Dự án xây dựng hệ thống tìm kiếm cho thuê xe trên nền tảng web, sử dụng Python, Flask và MySQL.

Hệ thống cho phép khách hàng tìm kiếm xe theo địa điểm, thời gian thuê và các tiêu chí lọc. Khách hàng có thể xem thông tin xe, kiểm tra tình trạng khả dụng, tính chi phí thuê dự kiến và lựa chọn xe phù hợp.

Dự án được thực hiện bởi **Nhóm 9**, môn Công nghệ phần mềm, Trường Đại học Sư phạm – Đại học Đà Nẵng.

### 1.1. Thông tin dự án

| Hạng mục | Nội dung |
|---|---|
| Tên dự án | VR5 – Tìm kiếm cho thuê xe |
| Ngôn ngữ lập trình | Python 3.13.x |
| Framework | Flask |
| Cơ sở dữ liệu | MySQL 8.0 |
| Kiến trúc | MVC kết hợp Service và Repository |
| IDE | Visual Studio Code |
| Quản lý mã nguồn | Git và GitHub |
| Số thành viên | 6 |
| Repository | https://github.com/VR5TimKiemXe/VR5-Car-Rental-Search |

### 1.2. Các chức năng chính

| Mã chức năng | Tên chức năng | Nội dung |
|---|---|---|
| F01 | Tìm kiếm và kiểm tra khả dụng | Tìm kiếm xe theo địa điểm, ngày nhận, ngày trả và kiểm tra tình trạng xe |
| F02 | Lọc và sắp xếp | Lọc xe theo tiêu chí và sắp xếp kết quả |
| F03 | Tính chi phí thuê | Tính số ngày thuê và tổng chi phí dự kiến |
| F04 | Xem chi tiết và chọn xe | Hiển thị thông tin chi tiết và xử lý lựa chọn xe |
| F05 | Lịch sử tìm kiếm và gợi ý | Lưu lịch sử tìm kiếm và gợi ý từ khóa |
| F06 | Đề xuất xe | Xếp hạng và đề xuất xe phù hợp |

## 2. Công nghệ sử dụng

| Công nghệ | Mục đích |
|---|---|
| Python 3.13.x | Ngôn ngữ lập trình backend |
| Flask | Xây dựng ứng dụng web |
| Flask-SQLAlchemy | Kết nối và thao tác với cơ sở dữ liệu |
| PyMySQL | Driver kết nối MySQL |
| HTML | Xây dựng cấu trúc giao diện |
| CSS | Thiết kế giao diện |
| JavaScript | Xử lý tương tác phía người dùng |
| Bootstrap | Hỗ trợ thiết kế giao diện |
| MySQL 8.0 | Lưu trữ dữ liệu |
| Git | Quản lý phiên bản mã nguồn |
| GitHub | Lưu trữ và tích hợp mã nguồn |
| pytest | Kiểm thử phần mềm |

## 3. Kiến trúc hệ thống

Hệ thống được xây dựng theo mô hình MVC kết hợp Service và Repository nhằm tách biệt giao diện, điều khiển, xử lý nghiệp vụ và truy cập dữ liệu.

### 3.1. Các thành phần trong kiến trúc

| Thành phần | Trách nhiệm |
|---|---|
| Model | Định nghĩa dữ liệu và quan hệ giữa các bảng |
| View | Hiển thị giao diện và kết quả cho người dùng |
| Controller | Tiếp nhận request, gọi Service và trả kết quả |
| Service | Xử lý nghiệp vụ của từng chức năng |
| Repository | Truy vấn và thao tác với cơ sở dữ liệu |

### 3.2. Cấu trúc thư mục và phân công người phụ trách

```text

VR5-Car-Rental-Search/
│
├── app/
│   ├── __init__.py                       # Chung – Cả nhóm
│   ├── config.py                          # Chung – Cả nhóm
│   │
│   ├── common/                            # Thành phần dùng chung
│   │   ├── base_controller.py              # Chung
│   │   ├── base_service.py                 # Chung
│   │   ├── base_repository.py               # Chung
│   │   ├── validators.py                    # Chung
│   │   ├── exceptions.py                    # Chung
│   │   └── constants.py                     # Chung
│   │
│   ├── models/                             # Database dùng chung
│   │   # Huyền điều phối cấu trúc, cả nhóm phối hợp
│   │   ├── base.py
│   │   ├── nguoi_dung.py
│   │   ├── xe.py
│   │   ├── loai_xe.py
│   │   ├── lich_su_tim_kiem.py
│   │   ├── don_dat_xe.py
│   │   ├── hinh_anh_xe.py
│   │   ├── bao_tri_xe.py
│   │   ├── tien_ich.py
│   │   ├── xe_tien_ich.py
│   │   └── danh_gia.py
│   │
│   ├── repositories/
│   │   ├── xe_repository.py               # Huyền – F01
│   │   ├── lich_su_repository.py          # Phúc – F05
│   │   └── danh_gia_repository.py         # Chung – Phối hợp
│   │
│   ├── services/
│   │   ├── search_service.py              # Huyền – F01
│   │   ├── availability_service.py        # Huyền – F01
│   │   ├── filter_service.py              # Linh – F02
│   │   ├── pricing_service.py             # Lũy – F03
│   │   ├── history_service.py             # Phúc – F05
│   │   └── recommendation_service.py       # Sang – F06
│   │
│   ├── controllers/
│   │   ├── search_controller.py           # Huyền – F01
│   │   ├── filter_controller.py            # Linh – F02
│   │   ├── pricing_controller.py           # Lũy – F03
│   │   ├── history_controller.py            # Phúc – F05
│   │   ├── detail_controller.py             # Trâm – F04
│   │   └── recommendation_controller.py     # Sang – F06
│   │
│   ├── templates/
│   │   ├── base.html                      # Chung – Cả nhóm
│   │   ├── search/
│   │   │   ├── index.html                 # Huyền – F01
│   │   │   └── results.html               # Huyền – F01, tích hợp F02/F03/F06
│   │   ├── vehicle/
│   │   │   └── detail.html                # Trâm – F04 (nếu tích hợp)
│   │   └── components/
│   │       ├── search_form.html           # Huyền – F01
│   │       ├── filter_sidebar.html        # Linh – F02
│   │       └── vehicle_card.html          # Phối hợp Huyền + Trâm
│   │
│   └── static/
│       ├── css/                           # Chung – Cả nhóm
│       ├── js/                            # Chung – Cả nhóm
│       └── images/                        # Chung – Cả nhóm
│
├── tests/
│   ├── unit/                              # Mỗi thành viên kiểm thử module
│   ├── integration/                        # Cả nhóm
│   └── conftest.py                        # Chung – Cả nhóm
│
├── database/
│   ├── schema.sql                         # Huyền – Điều phối database
│   └── seed.sql                           # Huyền – Điều phối database
│
├── docs/
│   ├── architecture.md                    # Chung – Cả nhóm
│   └── api.md                             # Chung – Cả nhóm
│
├── .env.example                           # Chung – Cả nhóm
├── .gitignore                             # Chung – Cả nhóm
├── requirements.txt                        # Chung – Cả nhóm
├── run.py                                 # Chung – Cả nhóm
└── README.md                               # Chung – Cả nhóm


**Lưu ý:**

- Đây là cấu trúc thư mục mục tiêu, các file được tạo theo từng giai đoạn phát triển.
- Tên thành viên trong cấu trúc thể hiện người chịu trách nhiệm chính.
- Các thành viên có thể phối hợp chỉnh sửa file khi cần tích hợp.
- Huyền phụ trách thiết kế database dùng chung và phối hợp thống nhất Model; không có nghĩa Huyền phải lập trình nghiệp vụ của tất cả các module.
- Các file chưa được tạo không bắt buộc phải có ngay từ đầu.

## 4. Phân công công việc cho 6 thành viên

Mỗi thành viên chịu trách nhiệm chính một module nghiệp vụ, bao gồm Controller, Service, View và kiểm thử tương ứng.

Ngoài nhiệm vụ phát triển F01, Phan Thị Thanh Huyền phụ trách điều phối thiết kế cấu trúc cơ sở dữ liệu dùng chung để đảm bảo các module sử dụng thống nhất dữ liệu.

### 4.1. Bảng phân công tổng quan

| STT | Thành viên | Module | Nhiệm vụ chính |
|---:|---|---|---|
| 1 | **Phan Thị Thanh Huyền** | F01 – Tìm kiếm và kiểm tra khả dụng | Tìm kiếm xe, kiểm tra ngày thuê, kiểm tra tình trạng xe; thiết kế database dùng chung |
| 2 | **Nguyễn Võ Khánh Linh** | F02 – Lọc và sắp xếp | Lọc xe theo tiêu chí, kết hợp nhiều bộ lọc, sắp xếp kết quả |
| 3 | **Thới Đình Thị Thanh Lũy** | F03 – Tính chi phí thuê | Tính số ngày thuê, tổng chi phí và cập nhật chi phí dự kiến |
| 4 | **Đoàn Thị Thảo Trâm** | F04 – Xem chi tiết và chọn xe | Hiển thị thông tin chi tiết xe, xử lý lựa chọn xe |
| 5 | **Đồng Ngọc Phúc** | F05 – Lịch sử tìm kiếm và gợi ý | Lưu lịch sử, sử dụng lại điều kiện tìm kiếm, gợi ý từ khóa |
| 6 | **Trần Xuân Sang** | F06 – Đề xuất xe | Xếp hạng xe, đề xuất và hiển thị xe phù hợp |

### 4.2. Phân công chi tiết

#### Thành viên 1 – Phan Thị Thanh Huyền

**Module F01: Tìm kiếm xe và kiểm tra khả dụng**

Các công việc:

- Xây dựng form tìm kiếm theo địa điểm, ngày nhận và ngày trả.
- Kiểm tra dữ liệu tìm kiếm hợp lệ.
- Truy vấn danh sách xe phù hợp với điều kiện tìm kiếm.
- Kiểm tra xe đã được đặt, đang thuê hoặc đang bảo trì trong khoảng thời gian khách yêu cầu.
- Loại bỏ các xe không khả dụng khỏi kết quả tìm kiếm.
- Hiển thị kết quả tìm kiếm.
- Kiểm thử US01, US04, US07.

**Nhiệm vụ bổ sung: Thiết kế cơ sở dữ liệu dùng chung**

- Phân tích yêu cầu dữ liệu của toàn bộ 6 module.
- Thiết kế cấu trúc bảng, thuộc tính, kiểu dữ liệu, khóa chính và khóa ngoại.
- Thống nhất các bảng dùng chung như người dùng, xe, loại xe, đơn đặt xe, bảo trì xe, hình ảnh, tiện ích và đánh giá.
- Xây dựng file `database/schema.sql` và dữ liệu mẫu `database/seed.sql`.
- Kiểm tra tính nhất quán giữa các bảng và quan hệ dữ liệu.
- Trao đổi với các thành viên trước khi thay đổi cấu trúc database.
- Hỗ trợ các thành viên tích hợp Model với database đã thống nhất.

**Phạm vi không phụ trách:** Huyền thiết kế cấu trúc dữ liệu đơn đặt xe để các module sử dụng, nhưng không phụ trách lập trình toàn bộ nghiệp vụ tạo đơn, xác nhận đơn, hủy đơn hoặc thanh toán.

File phụ trách chính:

```text
app/controllers/search_controller.py
app/services/search_service.py
app/services/availability_service.py
app/templates/search/index.html
app/templates/search/results.html
app/templates/components/search_form.html
app/repositories/xe_repository.py

database/schema.sql
database/seed.sql
app/models/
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
- Tính số ngày thuê theo ngày nhận và ngày trả.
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

## 5. Các thành phần dùng chung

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

### 5.1. Trách nhiệm quản lý thành phần dùng chung

- **Phan Thị Thanh Huyền:** Phụ trách thiết kế database dùng chung, xây dựng schema và phối hợp thống nhất Model.
- **Các thành viên còn lại:** Sử dụng database và Model đã thống nhất để phát triển nghiệp vụ của module được giao.
- **Toàn nhóm:** Phối hợp xây dựng và thống nhất App Factory, Config, Base Controller, Base Service, Base Repository, Validators, Exceptions và các thành phần kiến trúc dùng chung.

Các thành phần dùng chung không được tự ý thay đổi bởi từng thành viên. Khi cần sửa, phải thông báo và thống nhất với nhóm trước khi tạo Pull Request.

### 5.2. Quan hệ kế thừa

**BaseController**

```text
BaseController
    ├── SearchController
    ├── FilterController
    ├── PricingController
    ├── HistoryController
    ├── DetailController
    └── RecommendationController
```

**BaseService**

```text
BaseService
    ├── SearchService
    ├── AvailabilityService
    ├── FilterService
    ├── PricingService
    ├── HistoryService
    └── RecommendationService
```

**BaseRepository**

```text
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

- Python 3.13.x.
- Visual Studio Code.
- Git.
- MySQL Server 8.0.
- MySQL Workbench.
- Extension Python và Python Debugger trong VS Code.

Kiểm tra cài đặt:

```bash
python --version
git --version
mysql --version
```

Lưu ý: Nhóm thống nhất sử dụng Python phiên bản 3.13.x. Các thành viên nên sử dụng cùng dòng phiên bản để hạn chế lỗi khác biệt môi trường.

### 6.2. Clone repository

Mở VS Code, chọn Terminal → New Terminal.

```bash
git clone https://github.com/VR5TimKiemXe/VR5-Car-Rental-Search.git
```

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

Nếu PowerShell chặn thực thi script, chạy:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Sau đó kích hoạt lại:

```powershell
.\.venv\Scripts\Activate.ps1
```

Nếu sử dụng Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Sau khi kích hoạt, terminal sẽ hiển thị tiền tố `(.venv)`.

### 6.4. Cài đặt thư viện

Nếu repository đã có `requirements.txt`:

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

Lưu ý: Chỉ cập nhật `requirements.txt` khi đã thống nhất với nhóm để tránh ghi đè danh sách thư viện dùng chung.

## 7. Cấu hình MySQL

### 7.1. Tạo database

Mở MySQL Workbench và chạy:

```sql
CREATE DATABASE IF NOT EXISTS module_tim_kiem_thue_xe
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

### 7.2. Import cấu trúc database

Chạy file:

```text
database/schema.sql
```

File này chứa cấu trúc các bảng đã được nhóm thống nhất.

Nếu có dữ liệu mẫu, chạy tiếp:

```text
database/seed.sql
```

Lưu ý:

- Database được thiết kế dùng chung cho các module.
- Không tự ý tạo bảng trùng với bảng đã có.
- Không tự ý thay đổi tên cột, kiểu dữ liệu, khóa chính hoặc khóa ngoại.
- Khi cần sửa schema, phải trao đổi với thành viên phụ trách database và thống nhất với nhóm.
- Các module chỉ sử dụng những bảng và trường dữ liệu cần thiết cho nghiệp vụ của mình.
- Dữ liệu đơn đặt xe và bảo trì được sử dụng để kiểm tra khả dụng; nghiệp vụ quản lý đơn và bảo trì thuộc phạm vi chức năng tương ứng của hệ thống.

### 7.3. Tạo file môi trường

Tạo file `.env` trong thư mục gốc:

```env
SECRET_KEY=your_secret_key
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=module_tim_kiem_thue_xe
```

Thay `your_password` bằng mật khẩu MySQL trên máy cá nhân.

Không đưa file `.env` lên GitHub.

File `.env.example` chỉ chứa các biến môi trường mẫu, không chứa mật khẩu thật.

## 8. Chạy ứng dụng trên local

Thực hiện các bước sau để tạo môi trường và chạy ứng dụng:

### 8.1. Tạo và kích hoạt môi trường ảo `.venv` trên Windows

Mở PowerShell tại thư mục gốc của dự án và chạy:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Khi môi trường ảo được kích hoạt, đầu dòng lệnh sẽ có tiền tố `(.venv)`. Nếu PowerShell chặn việc kích hoạt script, chỉ cho phép trong cửa sổ hiện tại rồi kích hoạt lại:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Trước khi chạy ứng dụng, bảo đảm MySQL đang hoạt động, đã tạo database và đã chạy `database/schema.sql` cùng `database/seed.sql` theo mục 7. Cấu hình file `.env` theo mục 7.3; thay thông tin mẫu bằng tài khoản và tên database trên máy của bạn. Không đưa `.env` lên GitHub.

### 8.2. Khởi động ứng dụng

Với `(.venv)` đang hoạt động, chạy:

```bash
python run.py
```

Nếu ứng dụng chạy thành công, mở trình duyệt tại:

```text
http://127.0.0.1:5000
```

Để dừng máy chủ, nhấn `Ctrl+C` trong terminal. Khi hoàn tất, có thể thoát môi trường ảo bằng:

```powershell
deactivate
```

Mỗi thành viên cần kiểm tra ứng dụng hoạt động trước khi bắt đầu phát triển module.

## 9. Quy trình làm việc với Git và GitHub

### 9.1. Quy tắc nhánh

Không phát triển trực tiếp trên `main`.

Mỗi thành viên sử dụng nhánh riêng:

| Thành viên | Module | Nhánh |
|---|---|---|
| Phan Thị Thanh Huyền | F01 – Tìm kiếm | `feature/search` |
| Nguyễn Võ Khánh Linh | F02 – Lọc và sắp xếp | `feature/filter` |
| Thới Đình Thị Thanh Lũy | F03 – Tính chi phí | `feature/pricing` |
| Đoàn Thị Thảo Trâm | F04 – Chi tiết xe | `feature/vehicle-detail` |
| Đồng Ngọc Phúc | F05 – Lịch sử tìm kiếm | `feature/search-history` |
| Trần Xuân Sang | F06 – Đề xuất xe | `feature/recommendation` |

### 9.2. Tạo nhánh làm việc

Ví dụ thành viên phụ trách F02:

```bash
git checkout main
git pull origin main
git checkout -b feature/filter
```

Nếu nhánh đã tồn tại trên GitHub:

```bash
git fetch origin
git checkout -b feature/filter origin/feature/filter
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

Đối với các thay đổi liên quan đến database, chỉ đưa file đã được thống nhất vào commit.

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
- Các module phải thống nhất cách sử dụng trạng thái và dữ liệu chung.

### 10.3. Quy tắc commit

Sử dụng các tiền tố:

| Tiền tố | Ý nghĩa |
|---|---|
| `feat:` | Thêm chức năng |
| `fix:` | Sửa lỗi |
| `test:` | Bổ sung kiểm thử |
| `refactor:` | Tái cấu trúc code |
| `docs:` | Cập nhật tài liệu |
| `chore:` | Công việc cấu hình |

Ví dụ:

```bash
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
- Ngày nhận và ngày trả hợp lệ.
- Ngày trả không hợp lệ hoặc không sau ngày nhận.
- Thiếu ngày nhận hoặc ngày trả.
- Xe đã được đặt, đang thuê hoặc bảo trì trong khoảng thời gian tìm kiếm.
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

**Đối với database dùng chung:**

1. Phan Thị Thanh Huyền thiết kế và thống nhất cấu trúc database với nhóm.
2. Các thành viên kiểm tra Model và truy vấn của module tương thích với schema.
3. Khi cần thêm hoặc sửa bảng, cột, khóa hoặc quan hệ, thành viên đề xuất thay đổi và trao đổi với Huyền cùng nhóm.
4. Sau khi thay đổi database được thống nhất, cập nhật schema và các Model liên quan.
5. Các thành viên chạy kiểm thử lại module sau khi cập nhật.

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

**Lưu ý:** README này là tài liệu hướng dẫn phát triển dự án. Cấu trúc thư mục, database, API, cấu hình môi trường và các thành phần dùng chung cần được cập nhật theo trạng thái triển khai thực tế của nhóm. Mọi thay đổi ảnh hưởng đến nhiều module phải được trao đổi và thống nhất trước khi tích hợp.
