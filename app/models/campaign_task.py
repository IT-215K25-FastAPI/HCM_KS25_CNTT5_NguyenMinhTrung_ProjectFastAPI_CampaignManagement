from sqlalchemy import String, Text, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base
from datetime import datetime

from app.models.enums import StatusCampaign, Priority


class CampaignTasks(Base):
    __tablename__ = "CampaignTasks"

    id: Mapped[int] = mapped_column(primary_key=True)
    # ondelete="CASCADE": ở cấp DATABASE, xóa Campaign thì task cũng bị xóa
    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("Campaigns.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    assignee_id: Mapped[int] = mapped_column(ForeignKey("Users.id"), nullable=True)
    status: Mapped[StatusCampaign] = mapped_column(Enum(StatusCampaign), default=StatusCampaign.TODO, nullable=False)
    priority: Mapped[Priority] = mapped_column(Enum(Priority), default=Priority.MEDIUM, nullable=False)
    due_date: Mapped[datetime] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    campaigns: Mapped["Campaign"] = relationship(back_populates="campaign_tasks")
    assignee: Mapped["Users"] = relationship(back_populates="campaign_tasks")

