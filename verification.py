"""Compare policy attributes within one assertion."""
import re
from concepts import normalize

TIME = re.compile(
    r"\b(within|after|before|up to|at least) (\d+) ((?:business )?(?:day|week|month|hour))"
    r"(?: (delivery|purchase|shipment))?\b"
)
CONDITION = re.compile(r"\b(?:if|unless|except|only when)\b.*")
TOPICS = {"return", "refund", "shipping", "cancellation", "warranty", "exchange"}


def extract(text):
    normalized = normalize(text)
    condition = CONDITION.search(normalized)
    core = CONDITION.sub("", normalized)
    times = TIME.findall(core)
    words = set(TIME.sub("", core).split())
    return {
        "topics": sorted(words & TOPICS),
        "core": sorted(words - {"not"}),
        "negated": "not" in words,
        "times": times,
        "condition": condition.group() if condition else "",
    }
