"""Run bundled examples or check two UTF-8 files."""
import argparse
import json
from pathlib import Path
from checker import check_grounding


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--answer", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if bool(args.reference) != bool(args.answer):
        parser.error("Supply both --reference and --answer.")
    try:
        if args.reference:
            cases = [dict(name="Custom answer", reference=args.reference.read_text(encoding="utf-8-sig"),
                          answer=args.answer.read_text(encoding="utf-8-sig"))]
        else:
            cases = json.loads(Path(__file__).with_name("examples.json").read_text(encoding="utf-8"))
        reports = [{"name": case["name"], "claims": check_grounding(case["reference"], case["answer"])}
                   for case in cases]
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(reports, indent=2))
        return
    for report in reports:
        print("\n" + report["name"])
        for row in report["claims"]:
            print(f"  [{row['verdict']}] {row['claim']}")
            print("    " + row["reason"])
            if row["evidence"]:
                print("    Evidence:", row["evidence"])


if __name__ == "__main__":
    main()
