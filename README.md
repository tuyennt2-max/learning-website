# Learning Website

Khung thư mục cho website quản lý lớp online và offline của một giáo viên với khoảng 200 học sinh. Xem tài liệu gốc trong [doc](doc/).

## Chạy trên máy phát triển

Cần Docker Compose v2 và kết nối mạng khi build lần đầu. Nếu chưa có `.env`, sao chép `.env.example` thành `.env`, điền SECRET_KEY và POSTGRES_PASSWORD bằng hai chuỗi riêng tạo với `openssl rand -hex 48`. Giữ nguyên mật khẩu khi dùng lại volume PostgreSQL.

```bash
docker compose up --build
```

Compose chờ PostgreSQL sẵn sàng, chạy migration rồi mở [trang chủ](http://localhost:8000/). Tạo tài khoản giáo viên trong terminal thứ hai và kiểm tra hệ thống.

```bash
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py check
docker compose exec web python manage.py makemigrations --check --dry-run
docker compose exec web python manage.py test apps.accounts
```

Đăng nhập [Django Admin](http://localhost:8000/admin/) bằng tên người dùng vừa tạo. Đăng ký công khai chỉ tạo tài khoản học sinh. Các chức năng lớp học vẫn là khung. Build lại khi thay đổi mã hoặc template để cập nhật CSS Tailwind. Dùng `docker compose down` để dừng và giữ lại dữ liệu.

Compose chỉ dùng cho phát triển. Image mặc định dùng Gunicorn và cấu hình production. Khi triển khai cần đặt ALLOWED_HOSTS theo tên miền, chạy migrate và collectstatic --noinput trong môi trường triển khai, đặt Gunicorn sau proxy HTTPS tin cậy ghi đè X-Forwarded-Proto.

## Các ứng dụng

| Ứng dụng | Trách nhiệm | Giai đoạn |
| --- | --- | --- |
| [accounts](src/apps/accounts/) | Tài khoản, đăng nhập và vai trò | MVP |
| [students](src/apps/students/) | Hồ sơ học sinh và thông tin riêng của phụ huynh | MVP |
| [classes](src/apps/classes/) | Lớp online hoặc offline, lịch học và mã tham gia | MVP |
| [enrollments](src/apps/enrollments/) | Thành viên và hạn học phí theo từng lớp | MVP |
| [sessions](src/apps/sessions/) | Buổi học và nội dung từng buổi | MVP |
| [lectures](src/apps/lectures/) | Bài giảng, tài liệu, quyền xem và tiến độ | MVP |
| [attendance](src/apps/attendance/) | Điểm danh và chuyên cần theo buổi | MVP |
| [grades](src/apps/grades/) | Điểm, hệ số và lịch sử chỉnh sửa | MVP |
| [feedback](src/apps/feedback/) | Nhận xét chung và riêng theo buổi | MVP |
| [payments](src/apps/payments/) | Học phí và xác nhận thủ công, tích hợp cổng thanh toán ở giai đoạn 2 | MVP |
| [audit_logs](src/apps/audit_logs/) | Nhật ký thay đổi điểm, điểm danh và thanh toán | MVP |
| [assignments](src/apps/assignments/) | Bài tập, bài nộp và chấm điểm | 2 |
| [notifications](src/apps/notifications/) | Thông báo Zalo và SMS | 3 |
| [reports](src/apps/reports/) | Báo cáo và thống kê | 3 |

## Quy ước phát triển

- Dùng Django với PostgreSQL. Đặt cấu hình chung, phát triển và triển khai trong src/config/settings. Khi khởi tạo Django, dùng src làm thư mục gốc Python và đăng ký từng ứng dụng MVP theo đường dẫn apps.<tên>. Buổi học dùng nhãn class_sessions để tránh trùng với phiên đăng nhập Django.
- Trong mỗi ứng dụng, models định nghĩa dữ liệu, selectors đọc dữ liệu, services xử lý nghiệp vụ và permissions kiểm tra quyền. urls chuyển yêu cầu đến views, forms kiểm tra đầu vào và admin cấu hình trang quản trị. Đặt migration và kiểm thử đơn vị ngay trong ứng dụng.
- src/core chứa thành phần dùng chung. src/integrations chứa mã giao tiếp với R2, cổng thanh toán và dịch vụ nhắn tin.
- src/templates dùng Django Templates với giao diện teacher và student riêng, dùng chung layouts và components. src/static chứa CSS của Tailwind, JavaScript, ảnh và phông chữ. Ưu tiên màn hình điện thoại.
- tests/integration kiểm tra phối hợp giữa các ứng dụng. tests/e2e kiểm tra luồng sử dụng từ trình duyệt.
- requirements dành cho danh sách thư viện chung, phát triển và triển khai. infrastructure dành cho Docker, Nginx, Gunicorn và cron. scripts chứa công cụ sao lưu, khôi phục và xử lý video trên máy cá nhân.

## Quy tắc cần kiểm thử khi triển khai

- Một học sinh có thể tham gia nhiều lớp. Backend kiểm tra tư cách thành viên và hạn học phí riêng cho từng lớp online trước khi cấp link video hoặc cho làm bài.
- Lưu object_key trong PostgreSQL. Cấp URL R2 riêng tư có hạn 2–4 giờ khi đủ quyền, trả 403 khi bị từ chối. Trình duyệt tải video trực tiếp từ R2.
- Học sinh chỉ xem kết quả cá nhân của mình. Chỉ giáo viên xem số điện thoại phụ huynh và ghi chú nội bộ.
- Ghi nhật ký thay đổi điểm, điểm danh và học phí. Sao lưu PostgreSQL hằng đêm sang bucket riêng và kiểm tra khôi phục định kỳ.
- Giữ bí mật trong biến môi trường. Không lưu thông tin đăng nhập hoặc dữ liệu học sinh thật trong kho mã nguồn.

Xem [sơ đồ ERD và quy tắc dữ liệu](doc/database/README.md).

## Tài khoản và phân quyền

- Học sinh vào `/register/`, nhập họ tên và một email hoặc số di động Việt Nam. Email được chuyển thành chữ thường, đầu số +84 chuyển thành 0. Tên đăng nhập này là định danh duy nhất. Hệ thống chưa xác minh quyền sở hữu email hoặc số điện thoại.
- Đăng nhập tại `/login/`. Trang `/account/` phân luồng theo quyền. Giáo viên duy nhất dùng superuser có quyền staff tạo bằng createsuperuser và vào `/teacher/`. Học sinh cần hồ sơ Student và không có quyền staff hoặc superuser để vào `/student/`. Tài khoản thiếu vai trò nhận 403. Đăng xuất qua POST `/logout/`.
- Các trang nghiệp vụ mới cần dùng require_role và lọc dữ liệu theo tài khoản đăng nhập. Không dựa vào việc ẩn liên kết để bảo vệ dữ liệu.
- Đặt lại mật khẩu tại `/password/reset/`. Môi trường phát triển in email ra console (docker compose logs web). Bảo mật log vì có liên kết đặt lại mật khẩu. Production cần SMTP STARTTLS và các biến EMAIL_* cùng DEFAULT_FROM_EMAIL trong .env.example. Tài khoản chỉ dùng điện thoại cần giáo viên xác minh và hỗ trợ thủ công.
- Sau 5 lần sai, backend chặn đăng nhập cho đến hết cửa sổ 5 phút tính từ lần sai đầu. Cache mặc định chỉ có hiệu lực trong một tiến trình. Cấu hình cache dùng chung khi chạy nhiều worker.
- Kiểm thử bằng `docker compose exec web python manage.py test apps.accounts`.

## Tổng quan lớp học

Sau đăng nhập, giáo viên vào /teacher/ và học sinh vào /student/. Lịch tuần tính từ thứ Hai theo giờ Việt Nam. Số học sinh được tính theo người, không cộng trùng khi tham gia nhiều lớp. Mỗi trang hiển thị tối đa 5 điểm và 5 nhận xét mới nhất từ các lớp đang hoạt động.

Mở trực tiếp [bản giáo viên](doc/preview/teacher.html) hoặc [bản học sinh](doc/preview/student.html) bằng trình duyệt để xem mẫu ngoại tuyến. Hai tệp này là ảnh chụp giao diện dạng HTML dùng dữ liệu minh họa, không tự cập nhật theo Django.
