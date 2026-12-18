# Cơ sở dữ liệu lớp học — PostgreSQL 16

```mermaid
erDiagram
    User ||--o| Student : user
    Student ||--o| StudentPrivate : student
    User ||--o{ Classroom : teacher
    Classroom ||--o{ InviteCode : classroom
    Student ||--o{ Enrollment : student
    Classroom ||--o{ Enrollment : classroom
    Classroom ||--o{ LessonSession : classroom
    LessonSession ||--o{ Lecture : session
    Lecture ||--o{ Attachment : lecture
    Lecture ||--o{ WatchProgress : lecture
    Enrollment ||--o{ WatchProgress : enrollment
    LessonSession ||--o{ Attendance : session
    Enrollment ||--o{ Attendance : enrollment
    LessonSession ||--o{ Grade : session
    Enrollment ||--o{ Grade : enrollment
    LessonSession ||--o{ Feedback : session
    Enrollment |o--o{ Feedback : enrollment
    Enrollment ||--o{ TuitionPeriod : enrollment
    TuitionPeriod ||--o{ Payment : period
    User |o--o{ Payment : confirmed_by
    User |o--o{ AuditLog : actor
```

## Quy ước dữ liệu

Mỗi bảng dùng khóa chính bigint tự tăng. Tên bảng theo dạng Django app_label_modelname. Riêng buổi học là class_sessions_lessonsession. Các khóa ngoại dùng PROTECT để tránh xóa dây chuyền lịch sử.

| Nhóm | Cách sử dụng |
|---|---|
| User, Student, StudentPrivate | Dùng User có sẵn. Mỗi học sinh có một hồ sơ. Chỉ trả parent_phone và internal_notes cho giáo viên có quyền. Tách bảng không tự cấp hoặc kiểm tra quyền. |
| Classroom, InviteCode | Hình thức học thuộc lớp. Mã duy nhất toàn hệ thống. Khi tham gia phải khóa dòng mã bằng select_for_update trong giao dịch, kiểm tra enabled, expires_at và max_uses trước khi tăng uses. Giá trị NULL nghĩa là không giới hạn. |
| Enrollment | Một dòng cho mỗi cặp học sinh và lớp. Chuyển pending sang active khi duyệt, removed khi rời lớp. Kích hoạt lại cùng dòng nếu quay lại. |
| LessonSession, Attendance | Mỗi lớp có nhiều buổi. Mỗi học sinh có tối đa một bản ghi điểm danh mỗi buổi. Không có bản ghi nghĩa là chưa điểm danh. |
| Lecture, Attachment, WatchProgress | Chỉ lưu khóa tệp R2. Kiểm tra đúng học sinh, lớp online, published, opens_at và quyền học trước khi ký URL. Tiến độ từ 0 đến 100. |
| Grade, Feedback | Điểm không âm, hệ số dương. Chưa áp đặt thang điểm. Mỗi buổi có tối đa một nhận xét chung (enrollment rỗng) và một nhận xét riêng mỗi học sinh. |
| TuitionPeriod, Payment | Tiền tính bằng VND nguyên. Kỳ đóng theo khoảng ngày bao gồm cả hai đầu, múi giờ Việt Nam. due_on là hạn đóng. Quá hạn khi đã qua ngày này mà chưa trả đủ. MVP chỉ xác nhận một giao dịch toàn phần mỗi kỳ. Dùng has_paid_access để kiểm tra kỳ đã trả đủ và còn hiệu lực. |
| AuditLog | Trigger PostgreSQL ghi INSERT, UPDATE, DELETE cho điểm, điểm danh, kỳ phí và giao dịch, kể cả cập nhật hàng loạt. Bao thao tác ghi bằng with audited_change(request.user) để ghi người thực hiện. Nếu không có ngữ cảnh, actor để trống. |

Trigger kiểm tra cùng lớp khi ghi điểm, nhận xét riêng, điểm danh và tiến độ. Không chuyển buổi học hay đăng ký sang lớp khác, không đổi học sinh trên đăng ký hoặc chuyển bài giảng sang buổi khác. Tạo bản ghi mới khi cần thay đổi các liên kết này.

## Áp dụng và kiểm tra

Sao lưu trước nếu có dữ liệu. Compose chạy migrate khi khởi động. Với môi trường hiện có, build lại image để nhận các migration mới.

```bash
docker compose up -d --build
docker compose exec web python manage.py showmigrations
docker compose exec web python manage.py makemigrations --check --dry-run
docker compose exec web python manage.py test apps.accounts apps.enrollments
```

Giai đoạn 2 bổ sung bài tập thuộc lớp, bài nộp theo đăng ký và lần làm, liên kết bài nộp với điểm. Cổng thanh toán tự động cần điều chỉnh điều kiện người xác nhận thủ công. Giai đoạn 3 bổ sung thông báo và báo cáo.
