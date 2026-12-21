from anthropic import Anthropic
from pydantic import BaseModel
from retrieve import semantic_search


class Requirement(BaseModel):
    document: str
    rule_id: str
    reason: str


class Answer(BaseModel):
    requirements: list[Requirement]
    needs_human_review: bool
    note: str


PROMPT = """You help a bank officer check KYC requirements.
Use ONLY the rules below. For every requirement, cite the rule ID (for example R2).
List every requirement the rules support, even if they only cover part of the situation.
If any part of the situation is not covered by the rules, set needs_human_review
to true and explain in note what is missing. Never invent a rule.

<rules>
{rules}
</rules>

<situation>
{situation}
</situation>"""


def answer(situation, k=3):

        # Rules that apply to every applicant are always included, not left to search
    ALWAYS = {"R1", "R8"}
    from retrieve import RULES
    found = semantic_search(situation, k=k)
    ids = {r["id"] for r in found}
    rules = [r for r in RULES if r["id"] in ALWAYS and r["id"] not in ids] + found


    
    rule_text = "\n\n".join(f"{r['title']}\n{r['text']}" for r in rules)
    client = Anthropic()
    response = client.messages.parse(
        model="claude-haiku-5-5",
        max_tokens=2048,
        messages=[{"role": "user", "content": PROMPT.format(rules=rule_text, situation=situation)}],
        output_format=Answer,
    )
    result = response.parsed_output

    # Grounding check: every cited rule must be one we actually retrieved
    allowed = {r["id"] for r in rules}
    bad = [q.rule_id for q in result.requirements if q.rule_id not in allowed]
    if bad:
        result.needs_human_review = True
        result.note += f" [Check failed: cited rules that were not retrieved: {bad}]"
    return rules, result


if __name__ == "__main__":
    situations = [
        "Applicant is 16 years old and has no PAN card",
        "Customer wants to open a joint account with his brother",
    ]
    for s in situations:
        rules, result = answer(s)
        print("SITUATION:", s)
        print("Retrieved:", [r["id"] for r in rules])
        print(result.model_dump_json(indent=2), "\n")