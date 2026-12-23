import json
import sys
import unicodedata

for line in sys.stdin:
    columns, text = line.rstrip("\n").split("\t", 1)
    letters = [c for c in text if unicodedata.category(c) not in ("Mn", "Me", "Cf")]
    forms = ["isolated" if "ARABIC LETTER" in unicodedata.name(c, "") else "none" for c in letters]
    rows, row, used = [], [], 0
    for i, letter in enumerate(letters):
        width = 2 if unicodedata.east_asian_width(letter) in "WF" else 1
        if used + width > int(columns):
            rows.append(row)
            row, used = [], 0
        row.append(i)
        used += width
    rows.append(row)
    print(json.dumps([{"order": r, "forms": [forms[i] for i in r]} for r in rows]))
