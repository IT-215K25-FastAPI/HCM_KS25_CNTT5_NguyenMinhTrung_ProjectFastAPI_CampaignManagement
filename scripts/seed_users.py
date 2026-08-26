r"""Seed USER mẫu.

Chạy BƯỚC 1 (trước seed_campaigns):
    .\.venv\Scripts\python.exe scripts\seed_users.py

AN TOÀN: bỏ qua user đã tồn tại, chạy lại nhiều lần được.
"""
import os
import sys

# Thêm thư mục gốc dự án vào sys.path để import được package `app`
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from datetime import datetime, timezone

from app.core.security import hash_password
from app.db.database import SessionLocal
from app.models.enums import Role
from app.models.user import Users

# Mật khẩu mẫu dùng chung cho mọi tài khoản demo
PASSWORD = "123456"


def next_id(db):
    """Tính id tiếp theo (giống logic tạo user trong service)."""
    max_row = db.query(Users.id).order_by(Users.id.desc()).first()
    return (max_row[0] if max_row else 0) + 1


def create_user(db, email, full_name, role=Role.USER):
    """Tạo user nếu email chưa tồn tại."""
    user = db.query(Users).filter(Users.email == email).first()
    if user:
        print(f"  = Bỏ qua (đã tồn tại): {email}")
        return user

    user = Users(
        id=next_id(db),
        email=email,
        password_hash=hash_password(PASSWORD),
        full_name=full_name,
        role=role,
        is_active=True,
        created_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.flush()
    print(f"  + Tạo user: {email} ({full_name})")
    return user


def run_seed_users():
    print("=" * 60)
    print("SEED USER")
    print("=" * 60)

    db = SessionLocal()

    try:
        create_user(db, "admin@example.com", "Admin Hệ Thống", Role.ADMIN)
        create_user(db, "owner1@example.com", "Nguyễn Văn A")
        create_user(db, "owner2@example.com", "Trần Thị B")
        create_user(db, "member1@example.com", "Lê Văn C")
        create_user(db, "member2@example.com", "Phạm Thị D")

        db.commit()

        print("\n" + "=" * 60)
        print("✅ SEED USER HOÀN TẤT!")
        print(f"   Mật khẩu mọi tài khoản: {PASSWORD}")
        print("   Tiếp theo chạy: scripts\\seed_campaigns.py")
        print("=" * 60)

    except Exception as e:
        db.rollback()
        print(f"\n❌ SEED USER LỖI: {type(e).__name__}: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed_users()
