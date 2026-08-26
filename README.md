# CHECKLIST TEST API - Swagger / Postman

> Mục đích: test đầy đủ luồng chính của API, cả **case đúng** lẫn **case lỗi**.
> Cách dùng: chạy từng case trên Swagger (`/docs`)  
> Kỳ vọng: **không còn lỗi 500** ở các case nghiệp vụ thông thường.

---

## Chuẩn bị dữ liệu

| Nhân vật | Cách tạo | Vai trò |
|----------|----------|---------|
| **User A** | Đăng ký mới | OWNER của chiến dịch |
| **User B** | Đăng ký mới | MEMBER (được A thêm vào) |
| **User C** | Đăng ký mới | Người NGOÀI chiến dịch (không phải member) |

> Mẹo: tạo 3 user A/B/C bằng `POST /auth/register`, login để lấy `access_token` của từng user.

---

## 1️ Authentication

### POST /auth/register - Đăng ký
- [ ] **Đúng:** gửi `email/password/full_name` hợp lệ → **201**, trả user KHÔNG có `password_hash`
- [ ] **Lỗi:** email đã tồn tại → **400** "Tài khoản đã tồn tại"
- [ ] **Lỗi:** email sai định dạng (`abc`) → **422**
- [ ] **Lỗi:** thiếu field (`full_name`) → **422**

### POST /auth/login - Đăng nhập
- [ ] **Đúng:** email/password đúng → **200**, có `access_token` + `refresh_token`
- [ ] **Lỗi:** sai mật khẩu → **401**
- [ ] **Lỗi:** email không tồn tại → **401**
- [ ] **Lỗi:** tài khoản bị khóa (`is_active = false`) → **403** "Tài khoản đã bị vô hiệu hóa"

### POST /auth/refresh - Làm mới access token (Nâng cao)
- [ ] **Đúng:** gửi `refresh_token` hợp lệ (lấy từ login) → **200**, trả `access_token` MỚI + `refresh_token` mới
- [ ] **Đúng:** dùng `access_token` mới gọi `GET /users/me` → **200** (token mới dùng được)
- [ ] **Lỗi:** `refresh_token` giả mạo (sửa vài ký tự) → **401** "Refresh token không hợp lệ"
- [ ] **Lỗi:** thiếu field `refresh_token` → **422**

### Chống brute-force đăng nhập (Nâng cao)
> Logic: đếm số lần đăng nhập SAI theo (email + IP) trong 15 giây. Sai quá 5 lần -> KHÔNG khóa tài khoản, chỉ hiển thị **thông báo cảnh báo** (`warning`) trong response.
- [ ] **Đúng:** đăng nhập sai 5 lần liên tiếp → lần thứ 6 (kể cả đúng mật khẩu) vẫn **200** nhưng response có `warning` = "Cảnh báo: phát hiện nhiều lần đăng nhập sai..."
- [ ] **Đúng:** sai mật khẩu sau khi vượt ngưỡng → **401** kèm thông báo cảnh báo trong `detail`
- [ ] **Đúng:** đăng nhập đúng 1 lần → reset bộ đếm (sai 4 lần tiếp theo chưa hiện warning)
- [ ] **Đúng:** hết 15 giây → bộ đếm tự reset (không cần khóa chờ)

---

## 2️ Users

### GET /users/me - Thông tin cá nhân
- [ ] **Đúng:** gửi token hợp lệ → **200**, trả `email/full_name/role...` KHÔNG có `password_hash`
- [ ] **Lỗi:** không gửi token → **401**
- [ ] **Lỗi:** token giả mạo → **401** "Token không hợp lệ"
- [ ] **Lỗi:** token hết hạn → **401** "Token đã hết hạn"

### GET /users - Danh sách user (Admin)
- [ ] **Đúng:** token ADMIN → **200**, trả danh sách
- [ ] **Lỗi:** token user thường → **403**
- [ ] **Đúng:** `?search=abc` → lọc theo tên/email
- [ ] **Đúng:** `?is_active=true` → lọc trạng thái
- [ ] **Đúng:** `?limit=5&skip=0` → phân trang

---

## 3️ Campaigns (Chiến dịch)

### POST /campaigns - Tạo chiến dịch
- [ ] **Đúng:** user A đăng nhập tạo `{"name":"Du lịch Đà Nẵng"}` → **201**, `owner_id` = id của A
- [ ] **Đúng:** A tự động xuất hiện trong `GET /campaigns/{id}/members` với **role = OWNER**
- [ ] **Lỗi:** A tạo lại đúng tên "Du lịch Đà Nẵng" → **409**
- [ ] **Lỗi:** tên rỗng `""` hoặc toàn dấu cách `"   "` → **422**
- [ ] **Lỗi:** tên quá 100 ký tự → **422**
- [ ] **Lỗi:** không có token → **401**

### GET /campaigns - Danh sách
- [ ] **Đúng:** user A → **200**, thấy campaign A là owner
- [ ] **Đúng:** user B (sau khi được thêm làm member) → **200**, thấy campaign
- [ ] **Đúng:** `?search=Du lịch` → lọc theo tên
- [ ] **Lỗi:** user C (không liên quan) → **200 nhưng danh sách rỗng** (không lộ campaign của người khác)

### GET /campaigns/{id} - Chi tiết
- [ ] **Đúng:** user A (owner) → **200**
- [ ] **Đúng:** user B (member) → **200**
- [ ] **Lỗi:** user C (ngoài) → **403** "Bạn không phải thành viên..."
- [ ] **Lỗi:** id không tồn tại (vd `999`) → **404**

### PUT /campaigns/{id} - Cập nhật
- [ ] **Đúng:** user A gửi `{"name":"Tên mới"}` → **200**, chỉ đổi name, `description` giữ nguyên
- [ ] **Lỗi:** user B (member, không phải owner) → **403**
- [ ] **Lỗi:** id không tồn tại → **404**

### DELETE /campaigns/{id} - Xóa
- [ ] **Đúng:** user A xóa campaign **có member + task** → **200**, kiểm tra member/task đã bị xóa theo (cascade) ✅ KHÔNG LỖI 500
- [ ] **Lỗi:** user B xóa → **403**
- [ ] **Lỗi:** id không tồn tại → **404**

---

## 4️ Campaign Members (Thành viên)

### POST /campaigns/{id}/members - Thêm thành viên
- [ ] **Đúng:** user A thêm `{"user_id": <id B>}` → **201**, B có **role = MEMBER** (mặc định)
- [ ] **Lỗi:** thêm lại B lần nữa → **409** "đã là thành viên"
- [ ] **Lỗi:** `user_id` không tồn tại → **404**
- [ ] **Lỗi:** user B (không phải owner) thêm → **403**

### GET /campaigns/{id}/members - Danh sách thành viên
- [ ] **Đúng:** user A hoặc B → **200**, có `user_id` + `role` (owner = **OWNER**, thành viên = **MEMBER**)
- [ ] **Lỗi:** user C (ngoài) → **403**

### DELETE /campaigns/{id}/members/{user_id} - Xóa thành viên
- [ ] **Đúng:** user A xóa B → **200**
- [ ] **Lỗi:** user A cố xóa chính mình (owner) → **400** "Không thể xóa chủ sở hữu"
- [ ] **Lỗi:** user_id không phải member → **404**
- [ ] **Lỗi:** user B xóa → **403**

---

## 5️ Campaign Tasks (Đầu việc)

### POST /campaigns/{id}/campaign-tasks - Tạo đầu việc
- [ ] **Đúng:** user A hoặc B tạo `{"title":"Viết content","priority":"HIGH"}` → **201**, `assignee_id` = user tạo, `status` = TODO
- [ ] **Lỗi:** trùng `title` trong cùng chiến dịch → **409**
- [ ] **Lỗi:** `status` sai (`"ABC"`) → **422**
- [ ] **Lỗi:** `priority` sai → **422**
- [ ] **Lỗi:** user C (ngoài chiến dịch) tạo → **403**

### GET /campaigns/{id}/campaign-tasks - Danh sách đầu việc
- [ ] **Đúng:** member → **200**, chỉ đầu việc của chiến dịch này (không lộ chiến dịch khác)
- [ ] **Đúng:** `?search=content` → tìm theo tiêu đề
- [ ] **Đúng:** `?status=DONE` → lọc trạng thái
- [ ] **Đúng:** `?priority=HIGH` → lọc ưu tiên
- [ ] **Đúng:** `?assignee_id=<id>` → lọc người thực hiện
- [ ] **Đúng:** kết hợp `?status=DONE&priority=HIGH` → lọc nhiều điều kiện
- [ ] **Đúng:** `?sort=due_date&order=asc` → sắp xếp
- [ ] **Đúng:** `?limit=5&offset=0` → phân trang

### GET /campaign-tasks/{id} - Chi tiết đầu việc
- [ ] **Đúng:** member → **200**
- [ ] **Lỗi:** user C → **403**
- [ ] **Lỗi:** id không tồn tại → **404**

### PATCH /campaign-tasks/{id} - Cập nhật đầu việc
- [ ] **Đúng:** user A (owner) gửi `{"status":"IN_PROGRESS"}` → **200**, các field khác giữ nguyên
- [ ] **Đúng:** user A gửi `{"assignee_id": <id B>}` → **200**
- [ ] **Lỗi:** gán `assignee_id` là user C (ngoài chiến dịch) → **400**
- [ ] **Lỗi:** user B (không phải owner) cập nhật → **403**
- [ ] **Lỗi:** `status` sai → **422**

### DELETE /campaign-tasks/{id} - Xóa đầu việc
- [ ] **Đúng:** user A (owner) xóa → **200**
- [ ] **Lỗi:** user B xóa → **403**
- [ ] **Lỗi:** id không tồn tại → **404**

---

## Tổng kết kiểm tra

- [ ] Không còn lỗi **500** ở các case nghiệp vụ thông thường
- [ ] Mọi case lỗi trả đúng HTTP status (400/401/403/404/409/422)
- [ ] Swagger `/docs` hiển thị đầy đủ summary, description, response model, status code, tags
- [ ] Token bảo vệ đúng: không token → 401, không đủ quyền → 403
