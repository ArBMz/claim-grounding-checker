"""Public entry point for policy checks."""
import re
from concepts import sentences
from retrieval import retrieve
from verification import compare, extract


def check_claim(claim, policy):
    attributes = extract(claim)
    fallback = None
    for score, window in retrieve(claim, policy):
        # Adjacent sentences give context, but never pool unrelated facts.
        for sentence in window:
            result = compare(attributes, extract(sentence))
            if result is None:
                continue
            verdict, reason = result
            row = dict(claim=claim, verdict=verdict, evidence=sentence, reason=reason)
            if verdict == "SUPPORTED":
                return row
            if fallback is None:
                fallback = row
    return fallback or dict(claim=claim, verdict="UNSUPPORTED", evidence=None,
                            reason="No matching policy assertion for all claim terms.")


def check_grounding(reference, answer):
    policy = sentences(reference)
    claims = [part.strip() for sentence in sentences(answer)
              for part in re.split(r",?\s+(?:and|but)\s+(?=\w+(?:\s+\w+)?\s+(?:is|are|can|must)\b)",
                                   sentence, flags=re.I)]
    if not claims:
        raise ValueError("Provide a non-empty answer.")
    return [check_claim(claim, policy) for claim in claims]
