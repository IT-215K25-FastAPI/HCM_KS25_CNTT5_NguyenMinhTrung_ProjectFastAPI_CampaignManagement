"""Test nhanh các endpoint auth và user - KHÔNG xóa dữ liệu sau khi chạy."""
import os
import sys
import time

# Thêm thư mục gốc dự án vào sys.path để import được package `app`
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Chuyển stdout sang UTF-8 để in được tiếng Việt (tránh lỗi cp1252)
sys.stdout.reconfigure(encoding="utf-8")

from fastapi.testclient import TestClient

from app.main import app
from app.db.database import SessionLocal
from app.model.user import Users
from app.model.enums import Role

client = TestClient(app)

# Email unique theo timestamp để không trùng user cũ
EMAIL = f"test_{int(time.time())}@gmail.com"
PASSWORD = "matkhau123"

print("=" * 50)
print("1. TEST REGISTER")
print("=" * 50)
resp = client.post("/auth/register", json={
    "email": EMAIL,
    "password": PASSWORD,
    "full_name": "Nguyen Van Test",
})
print("Status:", resp.status_code)
print("Body:", resp.json())
assert resp.status_code == 201, "Register phai tra 201"
data = resp.json()["data"]
assert data["email"] == EMAIL
assert "password" not in str(data).lower() or "password_hash" not in str(data).lower(), "Khong duoc lo password!"
print("OK: Register thanh cong, khong lo password\n")

print("=" * 50)
print("2. TEST REGISTER TRUNG EMAIL")
print("=" * 50)
resp = client.post("/auth/register", json={
    "email": EMAIL,
    "password": PASSWORD,
    "full_name": "Trung Email",
})
print("Status:", resp.status_code)
print("Body:", resp.json())
assert resp.status_code == 400, "Register trung email phai tra 400"
print("OK: Register trung email tra 400\n")

print("=" * 50)
print("3. TEST LOGIN DUNG")
print("=" * 50)
resp = client.post("/auth/login", json={"email": EMAIL, "password": PASSWORD})
print("Status:", resp.status_code)
body = resp.json()
assert resp.status_code == 200, "Login dung phai tra 200"
assert "access_token" in body and body["access_token"]
print("OK: Login thanh cong, co access_token\n")
TOKEN = body["access_token"]

print("=" * 50)
print("4. TEST LOGIN SAI MAT KHAU")
print("=" * 50)
resp = client.post("/auth/login", json={"email": EMAIL, "password": "sai-mat-khau"})
print("Status:", resp.status_code, "| Body:", resp.json())
assert resp.status_code == 401, "Login sai mat khau phai tra 401"
print("OK: Login sai mat khau tra 401\n")

print("=" * 50)
print("5. TEST GET /users/me (co token)")
print("=" * 50)
resp = client.get("/users/me", headers={"Authorization": f"Bearer {TOKEN}"})
print("Status:", resp.status_code)
print("Body:", resp.json())
assert resp.status_code == 200
assert resp.json()["data"]["email"] == EMAIL
assert "password_hash" not in str(resp.json()), "Khong duoc lo password_hash!"
print("OK: /users/me tra dung, khong lo password_hash\n")

print("=" * 50)
print("6. TEST GET /users/me (khong co token)")
print("=" * 50)
resp = client.get("/users/me")
print("Status:", resp.status_code, "| Body:", resp.json())
assert resp.status_code == 401, "Thieu token phai tra 401"
print("OK: Thieu token tra 401\n")

print("=" * 50)
print("7. TEST GET /users voi USER role (phai bi chan 403)")
print("=" * 50)
resp = client.get("/users", headers={"Authorization": f"Bearer {TOKEN}"})
print("Status:", resp.status_code, "| Body:", resp.json())
assert resp.status_code == 403, "User thuong khong duoc xem danh sach user"
print("OK: User role bi chan 403\n")

print("=" * 50)
print("8. TEST GET /users voi ADMIN role (phai duoc 200)")
print("=" * 50)
# Tao nhanh 1 admin truc tiep trong DB de test (neu chua co)
from app.core.security import hash_password
from datetime import datetime, timezone

db = SessionLocal()
admin = db.query(Users).filter(Users.email == "admin@test.com").first()

if admin is None:
    # Tinh id tiep theo (dua tren max id hien co)
    max_id_row = db.query(Users.id).order_by(Users.id.desc()).first()
    new_id = (max_id_row[0] if max_id_row else 0) + 1
    admin = Users(
        id=new_id,
        email="admin@test.com",
        password_hash=hash_password("admin123"),
        full_name="Admin Test",
        role=Role.ADMIN,
        is_active=True,
        created_at=datetime.now(timezone.utc),
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
db.close()


resp_login_admin = client.post("/auth/login", json={"email": "admin@test.com", "password": "admin123"})
print("Login admin status:", resp_login_admin.status_code)
admin_token = resp_login_admin.json()["access_token"]

resp = client.get("/users", headers={"Authorization": f"Bearer {admin_token}"})
print("Status:", resp.status_code)
if resp.status_code == 200:
    print("So user tra ve:", len(resp.json()["data"]))
else:
    print("Body:", resp.json())
assert resp.status_code == 200, "Admin phai xem duoc danh sach user"
print("OK: Admin xem danh sach user thanh cong\n")

print("=" * 50)
print("9. TEST GET /users co search (admin)")
print("=" * 50)
resp = client.get("/users?search=Test", headers={"Authorization": f"Bearer {admin_token}"})
print("Status:", resp.status_code, "| So user:", len(resp.json()["data"]))
assert resp.status_code == 200
print("OK: Search hoat dong\n")

print("=" * 50)
print("10. TEST TOKEN HET HAN")
print("=" * 50)
import jwt
from datetime import datetime, timezone, timedelta
from app.core.config import setting
expired_payload = {
    "sub": "1",
    "full_name": "Test",
    "role": "USER",
    "exp": datetime.now(timezone.utc) - timedelta(minutes=1),
    "iat": datetime.now(timezone.utc) - timedelta(minutes=10),
}
expired_token = jwt.encode(expired_payload, setting.SECRET_KEY, algorithm=setting.ALGORITHM)
resp = client.get("/users/me", headers={"Authorization": f"Bearer {expired_token}"})
print("Status:", resp.status_code, "| Body:", resp.json())
assert resp.status_code == 401, "Token het han phai tra 401"
print("OK: Token het han tra 401\n")

print("=" * 50)
print("11. TEST TOKEN SAI (gia mao)")
print("=" * 50)
resp = client.get("/users/me", headers={"Authorization": "Bearer token.gia.mao"})
print("Status:", resp.status_code, "| Body:", resp.json())
assert resp.status_code == 401, "Token gia mao phai tra 401"
print("OK: Token gia mao tra 401\n")

print("\n===== TAT CA TEST PASSED =====")
