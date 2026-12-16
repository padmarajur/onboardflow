import os
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import DateTime, Numeric, String, create_engine, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://onboard:onboard_dev@localhost:5432/onboardflow",
)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


class SalaryCertificateRecord(Base):
    __tablename__ = "salary_certificates"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_name: Mapped[str] = mapped_column(String(100))
    employer: Mapped[str] = mapped_column(String(150))
    monthly_salary: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    issue_date: Mapped[date]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )