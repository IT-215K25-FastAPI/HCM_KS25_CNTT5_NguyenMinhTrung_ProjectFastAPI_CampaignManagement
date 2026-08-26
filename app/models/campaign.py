from sqlalchemy import String, Text, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.database import Base
from datetime import datetime

from app.models.enums import Role, CampaignRole


class Campaign(Base):
    __tablename__ = "Campaigns"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("Users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)

    user: Mapped["Users"] = relationship(back_populates="campaigns")

    # cascade="all, delete-orphan":
    # khi xóa Campaign thì tự xóa luôn các member của nó
    campaign_members: Mapped[list["CampaignMembers"]] = relationship(
        back_populates="campaigns",
        cascade="all, delete-orphan",
    )

    # cascade="all, delete-orphan":
    # khi xóa Campaign thì tự xóa luôn các task của nó
    campaign_tasks: Mapped[list["CampaignTasks"]] = relationship(
        back_populates="campaigns",
        cascade="all, delete-orphan",
    )


class CampaignMembers(Base):
    __tablename__ = "CampaignMembers"

    id: Mapped[int] = mapped_column(primary_key=True)
    # ondelete="CASCADE": ở cấp DATABASE, xóa Campaign thì member cũng bị xóa
    campaign_id: Mapped[int] = mapped_column(
        ForeignKey("Campaigns.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("Users.id"), nullable=False)
    role: Mapped[CampaignRole] = mapped_column(Enum(CampaignRole), nullable=False)
    joined_at: Mapped[datetime] = mapped_column(nullable=False)

    campaigns: Mapped["Campaign"] = relationship(back_populates="campaign_members")
    user: Mapped["Users"] = relationship(back_populates="campaign_members")

