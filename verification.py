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


def compare(claim, evidence):
    """Return None for unrelated assertions so retrieval can keep looking."""
    c, e = claim, evidence
    if not c["core"] or c["topics"] != e["topics"]:
        return None
    if not set(c["core"]).issubset(e["core"]):
        return None
    if c["core"] != e["core"]:
        return "UNSUPPORTED", "The policy contains additional terms I cannot safely resolve."
    if c["condition"] and c["condition"] != e["condition"]:
        return "UNSUPPORTED", "The stated condition differs from the policy."
    if c["negated"] != e["negated"]:
        return "CONTRADICTED", "The claim reverses the policy's polarity."

    missing = []
    if e["condition"] and not c["condition"]:
        missing.append(f"condition ({e['condition']})")
    if c["times"] != e["times"]:
        if not c["times"]:
            missing.append("time restriction")
        elif len(c["times"]) == len(e["times"]) == 1:
            op, value, unit, anchor = c["times"][0]
            expected_op, expected, expected_unit, start = e["times"][0]
            if (op, unit) != (expected_op, expected_unit) or (anchor and anchor != start):
                return "UNSUPPORTED", "The time relation, unit or starting event differs."
            if value != expected:
                if not c["negated"] and "allowed" in c["core"] and op in ("within", "up to") and int(value) > int(expected):
                    suffix = "" if expected == "1" else "s"
                    return "CONTRADICTED", f"Claim exceeds the policy limit of {expected} {unit}{suffix}."
                return "UNSUPPORTED", "The stated time value differs."
            missing.append(f"starting event ({start})")
        else:
            return "UNSUPPORTED", "No matching time restriction."
    if missing:
        return "PARTIALLY_SUPPORTED", "Missing " + ", ".join(missing) + "."
    return "SUPPORTED", "Core terms, polarity and recognized qualifiers match."
