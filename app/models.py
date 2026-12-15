from datetime import date, timedelta
from pydantic import BaseModel, Field, field_validator


class SalaryCertificate(BaseModel):
    employee_name: str = Field(min_length=2, max_length=100)
    employer: str = Field(min_length=2, max_length=150)
    monthly_salary: float = Field(gt=0)
    issue_date: date

    @field_validator("issue_date")
    @classmethod
    def must_be_recent(cls, v: date) -> date:
        if v > date.today():
            raise ValueError("issue date cannot be in the future")
        if v < date.today() - timedelta(days=90):
            raise ValueError("certificate older than 90 days")
        return v