"""Chẩn đoán luồng: login usera@gmail.com -> GET /users/me với các kiểu header khác nhau."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

print("=" * 55)
print("BUOC 1: LOGIN voi usera@gmail.com / 122345")
print("=" * 55)
resp = client.post("/auth/login", json={"email": "usera@gmail.com", "password": "122345"})
print("Status:", resp.status_code)
if resp.status_code != 200:
    print("Body:", resp.json())
    print("=> Login that bai! Khong co token de test tiep.")
    sys.exit(1)

token = resp.json()["access_token"]
print("Login OK. Token (40 ky tu dau):", token[:40], "...")
print("Do dai token:", len(token))
print()

print("=" * 55)
print("BUOC 2: GET /users/me voi header DUNG")
print('  Authorization: Bearer <token>')
print("=" * 55)
resp = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
print("Status:", resp.status_code, "| Body:", resp.json())
print()

print("=" * 55)
print("BUOC 3: GET /users/me - THIEU chu 'Bearer' (chi token khong)")
print("  Authorization: <token>")
print("=" * 55)
resp = client.get("/users/me", headers={"Authorization": token})
print("Status:", resp.status_code, "| Body:", resp.json())
print()

print("=" * 55)
print("BUOC 4: GET /users/me - KHONG co header Authorization")
print("=" * 55)
resp = client.get("/users/me")
print("Status:", resp.status_code, "| Body:", resp.json())
print()

print("=" * 55)
print("BUOC 5: Giai ma token de xem payload ben trong")
print("=" * 55)
import jwt
from app.core.config import setting
payload = jwt.decode(token, setting.SECRET_KEY, algorithms=[setting.ALGORITHM])
print("Payload:", {k: v for k, v in payload.items()})
