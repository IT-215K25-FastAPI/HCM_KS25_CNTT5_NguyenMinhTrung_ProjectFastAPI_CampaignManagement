"""Chẩn đoán: kiểm tra user usera@gmail.com và luồng login -> get profile."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from app.db.database import SessionLocal
from app.model.user import Users
from app.core.security import verify_password

db = SessionLocal()

# 1. Tìm user usera@gmail.com
user = db.query(Users).filter(Users.email == "usera@gmail.com").first()

if user is None:
    print("KHONG TIM THAY user usera@gmail.com trong DB")
    print("Danh sach user hien co:")
    for u in db.query(Users).all():
        print(f"  id={u.id} | email={u.email} | is_active={u.is_active} | role={u.role} | password_hash={str(u.password_hash)[:30]}...")
else:
    print(f"Tim thay user: id={user.id} | email={user.email}")
    print(f"  is_active = {user.is_active}")
    print(f"  role = {user.role}")
    print(f"  password_hash = {user.password_hash[:30]}...")

    # 2. Kiểm tra password_hash có đúng dạng bcrypt không
    if user.password_hash.startswith("$2"):
        print(f"  => password_hash la hash bcrypt hop le")
        # 3. Kiểm tra mật khẩu 122345 có khớp không
        ok = verify_password("122345", user.password_hash)
        print(f"  => verify_password('122345', hash) = {ok}")
        if not ok:
            print("  => MAT KHAU 122345 KHONG Khop - login se that bai o day!")
    else:
        print(f"  => CANH BAO: password_hash KHONG phai bcrypt (dang: {user.password_hash[:30]})")
        print("     Day la mat khau PLAIN TEXT hoac sai dinh dang -> login se loi!")

db.close()
