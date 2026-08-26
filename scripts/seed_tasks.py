r"""Seed ĐẦU VIỆC mẫu.

Chạy BƯỚC 3 (sau seed_users + seed_campaigns):
    .\.venv\Scripts\python.exe scripts\seed_tasks.py

AN TOÀN: bỏ qua đầu việc đã tồn tại, chạy lại nhiều lần được.
"""
import os
import sys

# Thêm thư mục gốc dự án vào sys.path để import được package `app`
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from datetime import datetime, timedelta

from app.db.database import SessionLocal
from app.models.campaign import Campaign
from app.models.campaign_task import CampaignTasks, StatusCampaign, Priority
from app.models.user import Users


def next_id(db):
    """Tính id tiếp theo."""
    max_row = db.query(CampaignTasks.id).order_by(CampaignTasks.id.desc()).first()
    return (max_row[0] if max_row else 0) + 1


def get_campaign(db, name):
    """Lấy chiến dịch theo tên (yêu cầu đã chạy seed_campaigns)."""
    return db.query(Campaign).filter(Campaign.name == name).first()


def get_user(db, email):
    """Lấy user theo email."""
    return db.query(Users).filter(Users.email == email).first()


def create_task(db, campaign, title, description, assignee, status, priority, due_date=None):
    """Tạo đầu việc nếu chưa tồn tại (cùng chiến dịch + cùng tiêu đề)."""
    task = db.query(CampaignTasks).filter(
        CampaignTasks.campaign_id == campaign.id,
        CampaignTasks.title == title,
    ).first()
    if task:
        print(f"  = Bỏ qua (đã tồn tại): {title}")
        return task

    task = CampaignTasks(
        id=next_id(db),
        campaign_id=campaign.id,
        title=title,
        description=description,
        assignee_id=assignee.id,
        status=status,
        priority=priority,
        due_date=due_date,
        created_at=datetime.now(),
    )
    db.add(task)
    db.flush()
    print(f"  + Tạo đầu việc: {title} (campaign: {campaign.name})")
    return task


def run_seed_tasks():
    print("=" * 60)
    print("SEED ĐẦU VIỆC")
    print("=" * 60)

    db = SessionLocal()

    try:
        # Lấy các chiến dịch đã seed ở bước 2
        c1 = get_campaign(db, "Du lịch Đà Nẵng 2026")
        c2 = get_campaign(db, "Chiến dịch Marketing Tết")

        if not (c1 and c2):
            print("\n❌ Thiếu chiến dịch mẫu! Hãy chạy seed_campaigns.py TRƯỚC.")
            db.close()
            return

        # Lấy các user đã seed
        owner1 = get_user(db, "owner1@example.com")
        owner2 = get_user(db, "owner2@example.com")
        member1 = get_user(db, "member1@example.com")
        member2 = get_user(db, "member2@example.com")

        today = datetime.now()

        # Đầu việc cho "Du lịch Đà Nẵng 2026"
        create_task(db, c1, "Đặt vé máy bay", "Đặt vé khứ hồi cho cả team",
                    owner1, StatusCampaign.DONE, Priority.HIGH, today + timedelta(days=7))
        create_task(db, c1, "Book khách sạn", "Đặt 3 phòng gần biển Mỹ Khê",
                    member1, StatusCampaign.IN_PROGRESS, Priority.MEDIUM, today + timedelta(days=14))
        create_task(db, c1, "Lên lịch trình tham quan", "Lên kế hoạch 5 điểm tham quan",
                    member2, StatusCampaign.TODO, Priority.LOW, today + timedelta(days=21))

        # Đầu việc cho "Chiến dịch Marketing Tết"
        create_task(db, c2, "Thiết kế banner Tết", "Thiết kế 3 mẫu banner",
                    owner2, StatusCampaign.DONE, Priority.HIGH, today + timedelta(days=3))
        create_task(db, c2, "Viết content quảng cáo", "Viết bài đăng Facebook",
                    member1, StatusCampaign.TODO, Priority.MEDIUM, today + timedelta(days=5))

        db.commit()

        print("\n" + "=" * 60)
        print("✅ SEED ĐẦU VIỆC HOÀN TẤT!")
        print("   Đã seed xong toàn bộ dữ liệu demo.")
        print("=" * 60)

    except Exception as e:
        db.rollback()
        print(f"\n❌ SEED ĐẦU VIỆC LỖI: {type(e).__name__}: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed_tasks()
