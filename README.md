# Claim grounding checker

Check an AI answer against a support policy. Each claim gets a verdict, a reason and the relevant policy sentence when available.

## Quick start

Requires Python 3.10 or newer. Runs offline with the standard library.

```bash
git clone https://github.com/ArBMz/claim-grounding-checker.git
cd claim-grounding-checker
python cli.py
```

The demo runs seven examples. To check your own answer, save the policy and answer as UTF-8 text files and run the following command. Add `--json` for structured output.

```bash
python cli.py --reference policy.txt --answer answer.txt
```

## Example

Given the policy "Returns are accepted within 5 days of delivery."

| Claim | Verdict | Reason |
|---|---|---|
| Returns are permitted within five days of delivery. | SUPPORTED | The rule and deadline match. |
| Returns are accepted. | PARTIALLY_SUPPORTED | The deadline is missing. |
| Returns are allowed within 10 days of delivery. | CONTRADICTED | The claim exceeds the five-day limit. |
| Customers receive free pickup. | UNSUPPORTED | The policy provides no evidence for pickup. |

## How it works

The checker splits the answer into claims, normalizes common phrases and ranks policy sentences by token overlap (F1). It then compares actions, roles, negation and restrictions. This second step catches a missing deadline even when every word in the claim appears in the policy.

## Tests and limitations

Run `python -m unittest -v` for the tests. The optional `python benchmark.py` compares this version with the original checker using Git history and 24 hand-labeled cases.

The rules work best with one policy per sentence. They can miss unfamiliar paraphrases, exceptions and restrictions stated separately. My next improvement would link follow-up conditions to the rule they qualify.
