import re
from rank_bm25 import BM25Okapi


def load_rules(path="kyc_rules.md"):
    text = open(path, encoding="utf-8").read()
    rules = []
    for part in re.split(r"^## ", text, flags=re.M)[1:]:
        title, _, body = part.partition("\n")
        rules.append({"id": title.split()[0], "title": title.strip(), "text": body.strip()})
    return rules


def tokens(s):
    return re.findall(r"[a-z0-9]+", s.lower())


RULES = load_rules()
BM25 = BM25Okapi([tokens(r["title"] + " " + r["text"]) for r in RULES])


from anthropic import Anthropic

REWRITE_PROMPT = """A bank officer describes a customer's situation below.
Rewrite it as search keywords for a KYC rulebook. Add the formal terms such a
rulebook would use, such as age categories, residency status and document names.
Return only the keywords, on one line.

Situation: {query}"""


def rewrite(query):
    client = Anthropic()
    response = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": REWRITE_PROMPT.format(query=query)}],
    )
    text = "".join(b.text for b in response.content if b.type == "text")
    if not text.strip():
        raise RuntimeError(f"No keywords returned (stop_reason={response.stop_reason})")
    return text.strip()


def search(query, k=3, rewrite_query=False):
    if rewrite_query:
        query = query + " " + rewrite(query)
    scores = BM25.get_scores(tokens(query))
    ranked = sorted(zip(scores, RULES), key=lambda x: -x[0])
    return [r for score, r in ranked[:k] if score > 0]
import numpy as np
from fastembed import TextEmbedding

EMBED = TextEmbedding("BAAI/bge-small-en-v1.5")
RULE_VECS = np.array(list(EMBED.passage_embed([r["title"] + ". " + r["text"] for r in RULES])))
RULE_VECS /= np.linalg.norm(RULE_VECS, axis=1, keepdims=True)


def semantic_search(query, k=3):
    q = np.array(list(EMBED.query_embed([query])))[0]
    q /= np.linalg.norm(q)
    scores = RULE_VECS @ q   # cosine similarity: higher means closer in meaning
    best = np.argsort(-scores)[:k]
    return [RULES[i] for i in best]