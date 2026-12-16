from datetime import date, timedelta
from pydantic import BaseModel, Field, field_validator
from decimal import Decimal


class SalaryCertificate(BaseModel):
    employee_name: str = Field(min_length=2, max_length=100)
    employer: str = Field(min_length=2, max_length=150)
    monthly_salary: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    issue_date: date

    @field_validator("issue_date")
    @classmethod
    def must_be_recent(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("issue date cannot be in the future")
        if v < date.today() - timedelta(days=90):
            raise ValueError("certificate older than 90 days")
        return v