from app.extraction import ExtractionResult, extract_salary_certificate
from collections.abc import Iterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from app.db import Base, SalaryCertificateRecord, SessionLocal, engine
from app.models import SalaryCertificate


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)    # create tables when the app starts
    yield


app = FastAPI(title="OnboardFlow", lifespan=lifespan)


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/validate/salary-certificate")
def validate_salary_certificate(cert: SalaryCertificate) -> dict:
    return {"valid": True, "data": cert.model_dump()}


@app.post("/salary-certificates", status_code=201)
def save_salary_certificate(
    cert: SalaryCertificate, db: Session = Depends(get_db)
) -> dict:
    record = SalaryCertificateRecord(**cert.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return {"id": record.id, "created_at": record.created_at.isoformat()}

from pydantic import BaseModel


class DocumentText(BaseModel):
    text: str


@app.post("/extract/salary-certificate")
def extract(document: DocumentText) -> ExtractionResult:
    return extract_salary_certificate(document.text)