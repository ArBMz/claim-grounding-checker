"""Shallow policy trees. Preserve actor roles before normalization removes them."""
import re

from verification import extract

TRANSFER = re.compile(r"(\w+) (pay|reimburse)s? (\w+)(.*)")
PASSIVE = re.compile(r"(\w+) are (paid|reimbursed) by (\w+)(.*)")


def parse(text):
    raw = text.lower().strip(". ")
    roles = {}
    passive = PASSIVE.fullmatch(raw)
    if passive:
        recipient, verb, payer, rest = passive.groups()
        verb = {"paid": "pay", "reimbursed": "reimburse"}[verb]
        raw = f"{payer} {verb} {recipient}{rest}"
    transfer = TRANSFER.fullmatch(raw)
    if transfer:
        payer, verb, recipient, rest = transfer.groups()
        roles = {"payer": payer, "recipient": recipient}
        raw = verb + rest

    restrictions = {}
    if re.search(r"\b(?:only )?premium members\b", raw):
        restrictions["actor"] = {"membership": "premium"}
        raw = re.sub(r"\b(?:only )?premium members\b", "members", raw)
    state = re.search(r"\b(?:only )?(unopened|opened) products?\b", raw)
    if state:
        restrictions["object"] = {"state": state[1]}
        raw = raw.replace(state[0], "products")
    receipt = re.search(r"\bwith (?:a )?(valid )?receipt\b", raw)
    if receipt:
        restrictions["receipt"] = {"required": True}
        if receipt[1]:
            restrictions["receipt"]["valid"] = True
        raw = raw.replace(receipt[0], "")
    raw = re.sub(r"\bmay\b", "can", raw)
    attrs = extract(raw)
    if attrs["condition"]:
        restrictions["condition"] = attrs["condition"]
    for i, (op, value, unit, anchor) in enumerate(attrs["times"]):
        deadline = {"operator": op, "value": int(value), "unit": unit}
        if anchor:
            deadline["anchor"] = anchor
        restrictions[f"time{i}"] = deadline
    return {"action": attrs["core"], "roles": roles, "negative": attrs["negated"],
            "restrictions": restrictions}


def differences(expected, actual, path=""):
    for key in sorted(expected.keys() | actual.keys()):
        name = f"{path}.{key}" if path else key
        if key not in actual:
            yield "missing", name
        elif key not in expected:
            yield "added", name
        elif isinstance(expected[key], dict):
            yield from differences(expected[key], actual[key], name)
        elif expected[key] != actual[key]:
            yield "changed", name


def duration(deadline):
    suffix = "" if deadline["value"] == 1 else "s"
    return f"{deadline['value']} {deadline['unit']}{suffix}"


def describe_missing(path, restrictions):
    key, _, field = path.partition(".")
    value = restrictions[key]
    if key.startswith("time"):
        if field == "anchor":
            return f"starting event ({value['anchor']})"
        anchor = f" of {value['anchor']}" if "anchor" in value else ""
        return f"time restriction ({value['operator']} {duration(value)}{anchor})"
    if key == "receipt":
        return "valid receipt requirement" if value.get("valid") else "receipt requirement"
    if key == "object":
        return f"product state ({value['state']})"
    if key == "actor":
        return "premium membership requirement"
    return f"condition ({value})"


def verify(claim, policy):
    if not claim["action"] or claim["action"] != policy["action"]:
        return None
    if claim["roles"] != policy["roles"]:
        return "UNSUPPORTED", "The payer or recipient differs."
    expected, actual = policy["restrictions"], claim["restrictions"]
    diff = list(differences(expected, actual))
    if diff == [("changed", "time0.value")]:
        deadline = expected["time0"]
        if (not policy["negative"] and not claim["negative"]
                and "allowed" in claim["action"] and deadline["operator"] in ("within", "up to")
                and actual["time0"]["value"] > deadline["value"]):
            return "CONTRADICTED", f"Exceeds the policy limit of {duration(deadline)}."
    for kind, path in diff:
        if kind != "missing":
            return "UNSUPPORTED", f"Unverified restriction ({kind} {path})."
    if claim["negative"] != policy["negative"]:
        return "CONTRADICTED", "The claim reverses the policy's polarity."
    if diff:
        missing = [describe_missing(path, expected) for _, path in diff]
        return "PARTIALLY_SUPPORTED", "Missing " + ", ".join(missing) + "."
    return "SUPPORTED", "Action, roles and recognized restrictions match."
