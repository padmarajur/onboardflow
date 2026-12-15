from fastapi import FastAPI
from app.models import SalaryCertificate

app = FastAPI(title="OnboardFlow")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/validate/salary-certificate")
def validate_salary_certificate(cert: SalaryCertificate) -> dict:
    return {"valid": True, "data": cert.model_dump()}