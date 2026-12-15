from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def valid_payload() -> dict:
    return {
        "employee_name": "Ravi Kumar",
        "employer": "Tata Consultancy Services",
        "monthly_salary": 85000,
        "issue_date": (date.today() - timedelta(days=10)).isoformat(),
    }


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_valid_certificate_accepted():
    response = client.post("/validate/salary-certificate", json=valid_payload())
    assert response.status_code == 200
    assert response.json()["valid"] is True


def test_negative_salary_rejected():
    payload = valid_payload()
    payload["monthly_salary"] = -500
    response = client.post("/validate/salary-certificate", json=payload)
    assert response.status_code == 422


def test_old_certificate_rejected():
    payload = valid_payload()
    payload["issue_date"] = "2020-01-01"
    response = client.post("/validate/salary-certificate", json=payload)
    assert response.status_code == 422