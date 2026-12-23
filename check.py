import json
import subprocess
import sys
from pathlib import Path

CASES = json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))


def drawn(letters, rows):
    first, out = 0, []
    for row in rows:
        shown = {first + i: f for i, f in enumerate(row["forms"])}
        out.append(" ".join(f"{letters[i]}:{shown.get(i, '?')}" if shown.get(i) != "none" else letters[i] for i in row["order"]))
        first += len(row["forms"])
    return out


def sound(case, rows):
    letters = sorted(i for row in rows for i in row["order"])
    return letters == list(range(len(case["letters"]))) and all(len(r["order"]) == len(r["forms"]) for r in rows)


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python3 check.py PROGRAM [ARGUMENTS]")
    asked = "".join(f"{c['columns']}\t{c['text']}\n" for c in CASES)
    ran = subprocess.run(sys.argv[1:], input=asked, capture_output=True, text=True, encoding="utf-8")
    answers = ran.stdout.splitlines()
    if ran.returncode or len(answers) != len(CASES):
        raise SystemExit(f"the program gave {len(answers)} answers to {len(CASES)} cases\n{ran.stderr}")
    right = {"standard": 0, "choice": 0}
    for case, answer in zip(CASES, answers):
        got = json.loads(answer)
        if got == case["rows"]:
            right[case["level"]] += 1
            continue
        print(f"{case['id']} ({case['level']}): {case['about']}\n  text {case['text']}")
        if not sound(case, got):
            print(f"  the answer must place each of the {len(case['letters'])} letters once, marks not counted")
            continue
        for want, have in zip(drawn(case["letters"], case["rows"]), drawn(case["letters"], got)):
            print(f"  want {want}\n  got  {have}")
    for level, count in right.items():
        print(f"{level}: {count} of {sum(c['level'] == level for c in CASES)}")
    sys.exit(right["standard"] != sum(c["level"] == "standard" for c in CASES))


if __name__ == "__main__":
    main()
