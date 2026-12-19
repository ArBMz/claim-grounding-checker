"""Run identical fixtures in isolated Python processes against two source trees."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
BASE = "f39fe42aca38da9a516d05ccd18fc013c77e13a9"


def evaluate(folder, cases):
    script = """
import json, sys
from checker import check_grounding
print(json.dumps([[r['verdict'] for r in check_grounding(c['reference'], c['answer'])]
                  for c in json.load(sys.stdin)]))
"""
    return json.loads(subprocess.check_output(
        [sys.executable, "-c", script], input=json.dumps(cases), text=True, cwd=folder))


def main():
    with (ROOT / "cases.tsv").open(encoding="utf8") as file:
        cases = list(csv.DictReader(file, delimiter="\t"))
    for case in cases:
        case["expected"] = [case["expected"]]
    split = len(cases)
    cases.extend(json.loads((ROOT / "examples.json").read_text(encoding="utf8")))
    with tempfile.TemporaryDirectory() as folder:
        for name in ("checker.py", "concepts.py", "retrieval.py", "verification.py"):
            Path(folder, name).write_bytes(subprocess.check_output(
                ["git", "show", f"{BASE}:{name}"], cwd=ROOT))
        old = evaluate(folder, cases)
    new = evaluate(ROOT, cases)
    gold = [c["expected"] for c in cases]
    for name, predictions in (("baseline", old), ("tree", new)):
        correct = [a == b for a, b in zip(predictions, gold, strict=True)]
        print(name, "challenge", sum(correct[:split]), "/", split,
              "examples", sum(correct[split:]), "/", len(cases)-split)
    for i, (a, b, expected) in enumerate(zip(old, new, gold), 1):
        if a != expected or b != expected:
            print(i, "expected", *expected, "baseline", *a, "tree", *b)


if __name__ == "__main__":
    main()
