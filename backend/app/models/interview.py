from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.models.enums import InterviewResult, InterviewType, sql_in


class Interview(Base):
    __tablename__ = "interviews"
    __table_args__ = (
        Index("ix_interviews_application_id", "application_id"),
        Index("ix_interviews_interview_date", "interview_date"),
        CheckConstraint(f"interview_type IN ({sql_in(InterviewType)})", name="ck_interviews_type"),
        CheckConstraint(f"result IN ({sql_in(InterviewResult)})", name="ck_interviews_result"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey("applications.id", ondelete="CASCADE"))
    interview_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    interview_type: Mapped[str] = mapped_column(String(20))
    interviewer: Mapped[str | None] = mapped_column(String(150))
    meeting_link: Mapped[str | None] = mapped_column(String(2048))
    notes: Mapped[str | None] = mapped_column(Text)
    result: Mapped[str] = mapped_column(String(20), default=InterviewResult.PENDING.value)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    application: Mapped["Application"] = relationship(back_populates="interviews")
