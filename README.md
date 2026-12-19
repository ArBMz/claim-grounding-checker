# Claim grounding checker

Check short customer support answers against a policy using Python 3.10+ and the standard library. No installation, API keys or network access required.

Run the seven built-in examples from the repository root.

```sh
python cli.py
```

Check your own UTF-8 text files, optionally adding `--json` for machine-readable results.

```sh
python cli.py --reference policy.txt --answer answer.txt --json
python -m unittest -v
```

## The missing deadline

```python
from checker import check_grounding

print(check_grounding(
    "Returns are accepted within 5 days of delivery.",
    "Returns are accepted."
))
```

The result is `PARTIALLY_SUPPORTED`. Every word in the claim appears in the policy, but a customer acting on this answer could miss the deadline. The checker treats omitted restrictions on the asserted action as material. It does not require an answer to repeat unrelated policy facts.

Each result includes the original claim, verdict, reason and evidence sentence when available.

| Verdict | Meaning |
|---|---|
| SUPPORTED | Core terms, polarity and recognized qualifiers match. |
| PARTIALLY_SUPPORTED | A matching assertion omits a recognized condition, time restriction or starting event. |
| CONTRADICTED | Polarity is reversed or a permitted time window exceeds the stated maximum. |
| UNSUPPORTED | The checker cannot establish support, including when the answer adds a new benefit. |

## How it works

1. Split answers on sentence boundaries, newlines, semicolons and simple independent clauses joined by “and” or “but”.
2. Normalize selected phrases such as “send back” and “return”, plus number words from zero through ten. Rank sentences and adjacent pairs by token F1, twice the shared token count divided by the sum of the two set sizes. Ignore negation during retrieval so opposite claims still find the relevant policy.
3. Compare each candidate sentence separately to avoid borrowing deadlines from neighboring rules. Check core terms, polarity, time expressions and simple conditions. An exact supported match wins. Otherwise the first comparable result in ranked order wins.

I used Codex to plan, implement and test this checker. During design review, the five-day example exposed a problem with maximizing similarity over arbitrary word windows. The best window could stop just before “within 5 days”. Keeping the full evidence sentence preserves that restriction.

## Limits and next change

This is a small rule set for English support policies. It works best with one rule per sentence. It cannot reliably resolve conflicting policies, unfamiliar paraphrases, pronouns or restrictions in separate sentences. For example, “Returns are allowed. The deadline is five days.” can incorrectly support “Returns are allowed.” Core token sets also lose word order, so swapping who pays whom can produce a false match.

The next change I'd make is to link follow-up restrictions to their governing rule and test those cases alongside unrelated neighboring sentences. The trade-off is accidentally attaching a deadline to the wrong action.

## Semantic tree experiment

Run `python benchmark.py` from this branch with Python 3.10+ and Git history available.
The runner reads the original checker from commit f39fe42 using git show and runs it
in a temporary directory. It compares each ordered list of verdicts with the expected
list. A mixed answer counts as correct only if all its verdicts match.

| Dataset | Baseline | Tree |
|---|---:|---:|
| 24 challenge cases in cases.tsv | 14/24 | 21/24 |
| Original examples | 7/7 | 7/7 |

The challenge set has six cases per verdict. I wrote it before coding the tree
with the intended patterns in mind. This is a development benchmark, not an
independent estimate of performance on new policies. It measures verdicts only.

The same token F1 retrieval feeds both versions. semantic_tree.py extracts
payer and recipient roles for simple payment clauses before normalization.
It also represents selected restrictions as nested fields, including product
state, premium membership, receipt validity and deadline anchors. Recursive
comparison reports missing paths. The gains include new vocabulary and grammar
rules, so the benchmark cannot isolate the benefit of the tree structure alone.

Seven cases improved and none regressed. Both versions missed a deadline in a
separate sentence (case 11) and failed to infer prohibitions from exceptions
or exclusive eligibility (23 and 24). The latter two returned UNSUPPORTED.
Outside the recognized role patterns the checker still relies on unordered terms.
