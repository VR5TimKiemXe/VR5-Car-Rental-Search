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
| Repository | [VR5-Car-Rental-Search](https://github.com/VR5TimKiemXe/VR5-Car-Rental-Search) |


### 1.2. Các chức năng chính và thành viên thực hiện 

| Mã chức năng | Tên chức năng | Nội dung |
|---|---|---|
| F01 | Tìm kiếm và kiểm tra khả dụng | Tìm kiếm xe theo địa điểm, ngày nhận, ngày trả và kiểm tra tình trạng xe |
| F02 | Lọc và sắp xếp | Lọc xe theo tiêu chí và sắp xếp kết quả |
| F03 | Tính chi phí thuê | Tính số ngày thuê và tổng chi phí dự kiến |
| F04 | Xem chi tiết và chọn xe | Hiển thị thông tin chi tiết và xử lý lựa chọn xe |
| F05 | Lịch sử tìm kiếm và gợi ý | Lưu lịch sử tìm kiếm và gợi ý từ khóa |
| F06 | Đề xuất xe | Xếp hạng và đề xuất xe phù hợp |

Nhóm gồm 6 thành viên, phân công công việc và tỷ lệ đóng góp như sau:

| STT | Họ và tên | Chức năng phụ trách | Tỷ lệ đóng góp |
|---|---|---|---:|
| 1 | Phan Thị Thanh Huyền | F01 – Tìm kiếm và kiểm tra khả dụng | 16,67% |
| 2 | Nguyễn Võ Khánh Linh | F02 – Lọc và sắp xếp | 16,67% |
| 3 | Thới Đình Thị Thanh Lũy | F03 – Tính chi phí thuê | 16,67% |
| 4 | Đoàn Thị Thảo Trâm | F04 – Xem chi tiết và chọn xe | 16,67% |
| 5 | Đồng Ngọc Phúc | F05 – Lịch sử tìm kiếm và gợi ý | 16,67% |
| 6 | Trần Xuân Sang | F06 – Đề xuất xe | 16,65% |
| | **Tổng cộng** | | **100%** |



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

## 4. Cài đặt và chạy dự án trên máy cá nhân

### 4.1. Yêu cầu môi trường

Trước khi cài đặt dự án, cần chuẩn bị:

- Python 3.13.x.
- Git.
- MySQL Server 8.0.
- MySQL Workbench (khuyến nghị).
- Visual Studio Code (khuyến nghị).

Kiểm tra phiên bản sau khi cài đặt:

```bash
python --version
git --version
mysql --version
```

### 4.2. Clone dự án từ GitHub

Mở Terminal hoặc PowerShell tại thư mục muốn lưu dự án và chạy:

```bash
git clone https://github.com/VR5TimKiemXe/VR5-Car-Rental-Search.git
```

Di chuyển vào thư mục dự án:

```bash
cd VR5-Car-Rental-Search
```

Mở dự án bằng Visual Studio Code:

```bash
code .
```

### 4.3. Tạo và kích hoạt môi trường ảo

Tạo môi trường ảo Python:

```bash
python -m venv .venv
```

**Trên Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

Nếu PowerShell chặn việc thực thi script, chạy:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Sau đó kích hoạt lại:

```powershell
.\.venv\Scripts\Activate.ps1
```

**Trên macOS/Linux:**

```bash
source .venv/bin/activate
```

Khi kích hoạt thành công, terminal sẽ hiển thị tiền tố `(.venv)`.

### 4.4. Cài đặt thư viện

Khi môi trường ảo đã được kích hoạt, chạy:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Nếu quá trình cài đặt hoàn tất, các thư viện cần thiết cho dự án đã được chuẩn bị.

### 4.5. Tạo và cấu hình cơ sở dữ liệu MySQL

Mở MySQL Workbench hoặc MySQL Command Line và tạo database:

```sql
CREATE DATABASE IF NOT EXISTS module_tim_kiem_thue_xe
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```

Sau đó, thực hiện lần lượt:

1. Mở file `database/schema.sql` và chạy để tạo cấu trúc các bảng.
2. Mở file `database/seed.sql` và chạy để thêm dữ liệu mẫu.

Database sau khi khởi tạo sẽ được sử dụng bởi ứng dụng Flask.

### 4.6. Cấu hình biến môi trường

Tại thư mục gốc của dự án, tạo file `.env`.

Nội dung:

```env
SECRET_KEY=your_secret_key
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=module_tim_kiem_thue_xe
```

Thay `your_mysql_password` bằng mật khẩu MySQL trên máy tính của bạn.

Lưu ý:

- Thông tin trong `.env` phải phù hợp với cấu hình MySQL trên máy cá nhân.
- Không chia sẻ mật khẩu database.
- Không đưa file `.env` lên GitHub.
- Có thể sử dụng `.env.example` làm file mẫu cấu hình nếu repository cung cấp.

### 4.7. Khởi chạy ứng dụng

Đảm bảo rằng:

- Môi trường ảo `.venv` đã được kích hoạt.
- Các thư viện đã được cài đặt.
- MySQL Server đang hoạt động.
- Database đã được tạo và nhập dữ liệu.
- File `.env` đã được cấu hình chính xác.

Tại thư mục gốc dự án, chạy:

```bash
python run.py
```

Nếu ứng dụng khởi chạy thành công, mở trình duyệt và truy cập:

```text
http://127.0.0.1:5000
```

Để dừng ứng dụng, nhấn `Ctrl + C` trong terminal.

Để thoát môi trường ảo:

```bash
deactivate
```

## 5. Kiểm thử

Dự án sử dụng pytest để kiểm thử các chức năng.

Chạy toàn bộ kiểm thử:

```bash
pytest -v
```

Chạy kiểm thử trong thư mục unit:

```bash
pytest tests/unit/ -v
```

Chạy kiểm thử trong thư mục integration:

```bash
pytest tests/integration/ -v
.\.venv\Scripts\python.exe -m pytest tests\unit\test_detail.py -v
```
Lưu ý: Các lệnh kiểm thử theo thư mục chỉ áp dụng khi những thư mục tương ứng đã tồn tại trong repository.

## 6. Tài liệu tham khảo

- Tài liệu yêu cầu và thiết kế: `09_VR5_requirement_design.docx`.
- Flask: https://flask.palletsprojects.com/
- Flask-SQLAlchemy: https://flask-sqlalchemy.palletsprojects.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- MySQL: https://dev.mysql.com/doc/
- Git: https://git-scm.com/doc
- GitHub: https://docs.github.com/

---

**Lưu ý:** Người sử dụng cần cấu hình Python, MySQL và file `.env` phù hợp với máy tính cá nhân. Các thông tin nhạy cảm như mật khẩu database không được đưa lên repository công khai.