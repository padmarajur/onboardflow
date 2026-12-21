from retrieve import search, semantic_search

QUERIES = [
    ("customer has no PAN card", "R2"),
    ("applicant is 16 years old", "R4"),
    ("date of birth is different on Aadhaar", "R5"),
    ("customer lives and works in Dubai", "R7"),
    ("applicant is 65 years old", "R6"),
    ("address on the form does not match the electricity bill", "R3"),
    ("customer forgot to bring a photo", "R8"),
    ("which ID documents are accepted", "R1"),
]


def run(name, find):
    print(f"=== {name} ===")
    top1 = top3 = 0
    for query, expected in QUERIES:
        found = [r["id"] for r in find(query)]
        top1 += found[:1] == [expected]
        hit = expected in found
        top3 += hit
        print(f"{'OK  ' if hit else 'MISS'} {query!r} -> {found}")
    n = len(QUERIES)
    print(f"Ranked first: {top1}/{n}   In top 3: {top3}/{n}\n")


run("Keyword search only", lambda q: search(q, k=3))
run("Keyword + query rewriting", lambda q: search(q, k=3, rewrite_query=True))
run("Semantic search", lambda q: semantic_search(q, k=3))