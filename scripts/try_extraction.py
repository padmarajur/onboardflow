from app.extraction import extract_salary_certificate

sample = """
SALARY CERTIFICATE

Date: 10 December 2026

To Whom It May Concern,

This is to certify that Mr. Ravi Kumar has been employed with
Gulf Trading LLC, Dubai, since March 2021 as Senior Accountant.

His gross monthly salary is AED 18,500.00 (Eighteen Thousand Five Hundred Dirhams).

This certificate is issued at the request of the employee for bank account opening.

Sincerely,
HR Department, Gulf Trading LLC
"""

result = extract_salary_certificate(sample)
print(result)