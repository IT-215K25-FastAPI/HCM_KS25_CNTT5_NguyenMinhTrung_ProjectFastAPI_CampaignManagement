r"""Seed CHIẾN DỊCH + THÀNH VIÊN mẫu.

Chạy BƯỚC 2 (sau seed_users, trước seed_tasks):
    .\.venv\Scripts\python.exe scripts\seed_campaigns.py

AN TOÀN: bỏ qua dữ liệu đã tồn tại, chạy lại nhiều lần được.
"""
import os
import sys

# Thêm thư mục gốc dự án vào sys.path để import được package `app`
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from datetime import datetime

from app.db.database import SessionLocal
from app.models.campaign import Campaign, CampaignMembers
from app.models.enums import CampaignRole
from app.models.user import Users


def next_id(db, model):
    """Tính id tiếp theo."""
    max_row = db.query(model.id).order_by(model.id.desc()).first()
    return (max_row[0] if max_row else 0) + 1


def get_user(db, email):
    """Lấy user theo email (yêu cầu đã chạy seed_users)."""
    return db.query(Users).filter(Users.email == email).first()


def create_campaign(db, name, description, owner):
    """Tạo chiến dịch nếu chưa tồn tại (cùng tên + cùng owner)."""
    campaign = db.query(Campaign).filter(
        Campaign.name == name,
        Campaign.owner_id == owner.id,
    ).first()
    if campaign:
        print(f"  = Bỏ qua (đã tồn tại): {name}")
        return campaign

    campaign = Campaign(
        id=next_id(db, Campaign),
        name=name,
        description=description,
        owner_id=owner.id,
        created_at=datetime.now(),
    )
    db.add(campaign)
    db.flush()
    print(f"  + Tạo chiến dịch: {name} (owner: {owner.email})")

    # Owner tự động trở thành thành viên với vai trò OWNER
    create_member(db, campaign, owner, CampaignRole.OWNER)
    return campaign


def create_member(db, campaign, user, role=CampaignRole.MEMBER):
    """Thêm thành viên nếu chưa tồn tại."""
    member = db.query(CampaignMembers).filter(
        CampaignMembers.campaign_id == campaign.id,
        CampaignMembers.user_id == user.id,
    ).first()
    if member:
        print(f"  = Bỏ qua (đã là member): {user.email}")
        return member

    member = CampaignMembers(
        id=next_id(db, CampaignMembers),
        campaign_id=campaign.id,
        user_id=user.id,
        role=role,
        joined_at=datetime.now(),
    )
    db.add(member)
    db.flush()
    print(f"  + Thêm thành viên: {user.email} vào '{campaign.name}' (role: {role.value})")
    return member


def run_seed_campaigns():
    print("=" * 60)
    print("SEED CHIẾN DỊCH + THÀNH VIÊN")
    print("=" * 60)

    db = SessionLocal()

    try:
        # Lấy các user đã seed ở bước 1
        owner1 = get_user(db, "owner1@example.com")
        owner2 = get_user(db, "owner2@example.com")
        member1 = get_user(db, "member1@example.com")
        member2 = get_user(db, "member2@example.com")

        if not (owner1 and owner2 and member1 and member2):
            print("\n❌ Thiếu user mẫu! Hãy chạy seed_users.py TRƯỚC.")
            db.close()
            return

        # Tạo chiến dịch
        print("\n[CAMPAIGNS]")
        c1 = create_campaign(db, "Du lịch Đà Nẵng 2026", "Kế hoạch du lịch team 5 ngày 3 đêm", owner1)
        c2 = create_campaign(db, "Chiến dịch Marketing Tết", "Chạy quảng cáo và content dịp Tết", owner2)

        # Tạo thành viên
        print("\n[MEMBERS]")
        create_member(db, c1, member1)
        create_member(db, c1, member2)
        create_member(db, c2, member1)

        db.commit()

        print("\n" + "=" * 60)
        print("✅ SEED CHIẾN DỊCH HOÀN TẤT!")
        print("   Tiếp theo chạy: scripts\\seed_tasks.py")
        print("=" * 60)

    except Exception as e:
        db.rollback()
        print(f"\n❌ SEED CHIẾN DỊCH LỖI: {type(e).__name__}: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed_campaigns()
