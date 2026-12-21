import re
from cases import CASES
from extract import extract

FIELDS = ["full_name", "date_of_birth", "pan_number", "address", "phone"]


def norm(v):
    # Ignore case, spaces and punctuation, so "4 Temple Road," matches "4 temple road"
    return None if v is None else re.sub(r"[^a-z0-9]", "", str(v).lower())


field_correct = {f: 0 for f in FIELDS}
invented = 0   # expected null, but the model gave a value (dangerous)
missed = 0     # expected a value, but the model gave null (extra manual work)

for case in CASES:
    got = extract(case["text"]).model_dump()
    errors = []
    for f in FIELDS:
        exp, out = case["expected"][f], got[f]
        if norm(exp) == norm(out):
            field_correct[f] += 1
            continue
        if exp is None:
            invented += 1
        elif out is None:
            missed += 1
        errors.append(f"{f}: expected {exp!r}, got {out!r}")
    status = "OK  " if not errors else "FAIL"
    print(f"{status} case {case['id']} ({case['note']})")
    for e in errors:
        print("      ", e)

total = len(CASES) * len(FIELDS)
correct = sum(field_correct.values())
print(f"\nOverall: {correct}/{total} fields correct ({correct / total:.0%})")
for f in FIELDS:
    print(f"  {f:<14} {field_correct[f]}/{len(CASES)}")
print(f"Invented values (should have been null): {invented}")
print(f"Missed values (returned null wrongly):   {missed}")