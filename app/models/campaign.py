from sqlalchemy import String, Text, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base
from datetime import datetime

from app.models.enums import Role


class Campaign(Base):
    __tablename__ = "Campaigns"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("Users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    user: Mapped["Users"] = relationship(back_populates="campaigns")
    campaign_members: Mapped[list["CampaignMembers"]] = relationship(back_populates="campaigns")
    campaign_tasks: Mapped[list["CampaignTasks"]] = relationship(back_populates="campaigns")


class CampaignMembers(Base):
    __tablename__ = "CampaignMembers"

    id: Mapped[int] = mapped_column(primary_key=True)
    campaign_id: Mapped[int] = mapped_column(ForeignKey("Campaigns.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("Users.id"), nullable=False)
    role: Mapped[Role] = mapped_column(Enum(Role), nullable=False)
    joined_at: Mapped[datetime] = mapped_column(nullable=False)

    campaigns: Mapped["Campaign"] = relationship(back_populates="campaign_members")
    user: Mapped["Users"] = relationship(back_populates="campaign_members")

