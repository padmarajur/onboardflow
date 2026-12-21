from anthropic import Anthropic
from pydantic import BaseModel


class Application(BaseModel):
    full_name: str | None
    date_of_birth: str | None
    pan_number: str | None
    address: str | None
    phone: str | None


PROMPT = """Extract the customer details from this account-opening document.
Rules:
- Copy values exactly as written. Write date_of_birth as YYYY-MM-DD.
- These are Indian forms, so numeric dates are in DD/MM/YYYY order (05/11/1985 means 5 November 1985).
- If a value is missing or unclear, return null. Never guess.

<document>
{text}
</document>"""


def extract(text: str) -> Application:
    client = Anthropic()
    response = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": PROMPT.format(text=text)}],
        output_format=Application,
    )
    return response.parsed_output


SAMPLE = """
SAVINGS ACCOUNT APPLICATION
Applicant: Test Customer One
DOB: 14 March 1990
PAN: ABCDE1234F
Address: 12 Sample Street, Kakinada, Andhra Pradesh
Mobile:
"""

if __name__ == "__main__":
    print(extract(SAMPLE).model_dump_json(indent=2))