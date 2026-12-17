import anthropic
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError

from app.models import SalaryCertificate

load_dotenv()

MODEL = "claude-haiku-5-5"

PROMPT = """Extract these fields from the salary certificate below.
Return ONLY a JSON object with exactly these keys:
- employee_name (string)
- employer (string)
- monthly_salary (number only, no currency symbol or commas)
- issue_date (YYYY-MM-DD)
If a field is not in the document, use null. Never guess.

<document>
{document}
</document>"""


class ExtractionResult(BaseModel):
    status: str                              # "ok" or "needs_review"
    data: SalaryCertificate | None = None
    issues: list[str] = []


def extract_salary_certificate(document: str) -> ExtractionResult:
    client = anthropic.Anthropic()
    response = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        messages=[{"role": "user", "content": PROMPT.replace("{document}", document)}],
    )
    text = "".join(b.text for b in response.content if b.type == "text").strip()

    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()

    try:
        cert = SalaryCertificate.model_validate_json(text)
        return ExtractionResult(status="ok", data=cert)
    except ValidationError as e:
        issues = [
            f"{'.'.join(str(part) for part in err['loc'])}: {err['msg']}"
            for err in e.errors()
        ]
        return ExtractionResult(status="needs_review", issues=issues)