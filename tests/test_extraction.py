import json
from datetime import date, timedelta

import pytest

from app import extraction


class FakeBlock:
    type = "text"

    def __init__(self, text: str):
        self.text = text


class FakeResponse:
    def __init__(self, text: str):
        self.content = [FakeBlock(text)]


class FakeClient:
    """Stands in for anthropic.Anthropic() and returns a fixed reply."""

    def __init__(self, reply: str):
        self.messages = self
        self._reply = reply

    def create(self, **kwargs):
        return FakeResponse(self._reply)


def use_fake_reply(monkeypatch: pytest.MonkeyPatch, reply: str) -> None:
    monkeypatch.setattr(extraction.anthropic, "Anthropic", lambda: FakeClient(reply))


def recent_date() -> str:
    return (date.today() - timedelta(days=10)).isoformat()


def test_valid_reply_returns_ok(monkeypatch):
    reply = json.dumps({
        "employee_name": "Ravi Kumar",
        "employer": "Gulf Trading LLC",
        "monthly_salary": 18500,
        "issue_date": recent_date(),
    })
    use_fake_reply(monkeypatch, reply)

    result = extraction.extract_salary_certificate("any document")

    assert result.status == "ok"
    assert result.data.employee_name == "Ravi Kumar"


def test_reply_in_code_fences_is_handled(monkeypatch):
    body = json.dumps({
        "employee_name": "Anu Reddy",
        "employer": "Emirates Logistics LLC",
        "monthly_salary": 22750.5,
        "issue_date": recent_date(),
    })
    use_fake_reply(monkeypatch, f"```json\n{body}\n```")

    result = extraction.extract_salary_certificate("any document")

    assert result.status == "ok"


def test_missing_date_needs_review(monkeypatch):
    reply = json.dumps({
        "employee_name": "Ravi Kumar",
        "employer": "Gulf Trading LLC",
        "monthly_salary": 18500,
        "issue_date": None,
    })
    use_fake_reply(monkeypatch, reply)

    result = extraction.extract_salary_certificate("any document")

    assert result.status == "needs_review"
    assert any("issue_date" in issue for issue in result.issues)


def test_invalid_json_needs_review(monkeypatch):
    use_fake_reply(monkeypatch, "Sorry, I could not read this document.")

    result = extraction.extract_salary_certificate("any document")

    assert result.status == "needs_review"