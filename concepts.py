"""Small, explicit support-policy vocabulary."""
import re

GROUPS = {
    "return": ("returns", "send back", "give back"),
    "refund": ("refunds", "money back", "reimbursement"),
    "delivery": ("delivered", "receiving", "receipt of goods"),
    "purchase": ("purchased", "bought"),
    "allowed": ("accepted", "permitted", "allow"),
    "not allowed": ("prohibited", "forbidden"),
    "not refundable": ("non refundable",),
    "not": ("never", "no", "cannot"),
    "day": ("days",),
    "week": ("weeks",),
    "month": ("months",),
    "hour": ("hours",),
    "fee": ("fees",),
    "if": ("provided that",),
    "except": ("excluding",),
}
NUMBERS = "zero one two three four five six seven eight nine ten".split()
STOP = set("a an the is are be can to of for them it customer customers product products".split())


def normalize(text):
    text = text.strip(". ").lower().replace("can't", "cannot").replace("n't", " not")
    text = re.sub(r"^(if|unless) ([^,]+),\s*(.+)", r"\3 \1 \2", text)
    text = re.sub(r"[^\w$%.]+", " ", text.strip(". "))
    for concept, variants in GROUPS.items():
        text = re.sub(r"\b(?:" + "|".join(variants) + r")\b", concept, text)
    return " ".join(str(NUMBERS.index(w)) if w in NUMBERS else w
                    for w in text.split() if w not in STOP)


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|[;\n]+", text) if s.strip()]
