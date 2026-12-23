import ctypes
import csv
import glob
import json
import re
import unicodedata
from pathlib import Path

HERE = Path(__file__).parent
JOINING_TYPE = 0x1007
NONE, CAUSING, DUAL, LEFT, RIGHT, SKIPPED = range(6)
AUTO = 0xFE


class Icu:
    def __init__(self):
        paths = glob.glob("/usr/lib/**/libicuuc.so.*", recursive=True)
        if not paths:
            raise SystemExit("ICU was not found")
        path = sorted(paths, key=len)[0]
        self.version = re.search(r"so\.(\d+)", path).group(1)
        self.lib = ctypes.CDLL(path)
        self.call("ubidi_open").restype = ctypes.c_void_p

    def call(self, name):
        return getattr(self.lib, f"{name}_{self.version}")

    def joining(self, char):
        return self.call("u_getIntPropertyValue")(ord(char), JOINING_TYPE)

    def lines(self, text, cuts, direction=AUTO):
        units = text.encode("utf-16-le")
        size = len(units) // 2
        buffer = (ctypes.c_uint16 * size).from_buffer_copy(units)
        whole, part = ctypes.c_void_p(self.call("ubidi_open")()), ctypes.c_void_p(self.call("ubidi_open")())
        error = ctypes.c_int(0)
        self.call("ubidi_setPara")(whole, buffer, size, ctypes.c_uint8(direction), None, ctypes.byref(error))
        rtl = bool(self.call("ubidi_getParaLevel")(whole) & 1)
        result = []
        for start, end in cuts:
            self.call("ubidi_setLine")(whole, start, end, part, ctypes.byref(error))
            places = (ctypes.c_int32 * (end - start))()
            self.call("ubidi_getLogicalMap")(part, places, ctypes.byref(error))
            result.append(list(places))
        if error.value > 0:
            raise RuntimeError(f"ICU error {error.value}")
        self.call("ubidi_close")(part)
        self.call("ubidi_close")(whole)
        return rtl, result


def clusters(text):
    out = []
    for char in text:
        if out and (unicodedata.combining(char) or unicodedata.category(char) in ("Mn", "Me", "Cf")):
            out[-1] += char
        else:
            out.append(char)
    return out


def width(cluster):
    return 2 if unicodedata.east_asian_width(cluster[0]) in "WF" else 1


def forms(icu, text):
    joins = [icu.joining(c) for c in text]
    found = {}
    for i, kind in enumerate(joins):
        if kind not in (DUAL, LEFT, RIGHT):
            continue
        before = next((k for k in reversed(joins[:i]) if k != SKIPPED), NONE)
        after = next((k for k in joins[i + 1:] if k != SKIPPED), NONE)
        back = kind in (DUAL, RIGHT) and before in (DUAL, LEFT, CAUSING)
        on = kind in (DUAL, LEFT) and after in (DUAL, RIGHT, CAUSING)
        found[i] = "medial" if back and on else "final" if back else "initial" if on else "isolated"
    return found


def units(text):
    return len(text.encode("utf-16-le")) // 2


def solve(icu, text, columns):
    parts = clusters(text)
    rows, used = [[]], 0
    for i, part in enumerate(parts):
        if used + width(part) > columns:
            rows.append([])
            used = 0
        rows[-1].append(i)
        used += width(part)
    starts = [units("".join(parts[:i])) for i in range(len(parts) + 1)]
    chars = [len("".join(parts[:i])) for i in range(len(parts))]
    rtl, places = icu.lines(text, [(starts[r[0]], starts[r[-1] + 1]) for r in rows])
    shapes = forms(icu, text)
    return {
        "direction": "rtl" if rtl else "ltr",
        "rows": [
            {
                "order": sorted(row, key=lambda i: place[starts[i] - starts[row[0]]]),
                "forms": [shapes.get(chars[i], "none") for i in row],
            }
            for row, place in zip(rows, places)
        ],
    }


def columns_apart(icu, text, columns):
    pieces = [text] if re.fullmatch(r"\S+", text) and re.search("[a-z]", text) else re.split(r"(\s*[│|]\s*|\s{3,})", text)
    order, shapes, done = [], [], 0
    for piece in filter(None, pieces):
        if len(pieces) == 1:
            _, places = icu.lines(piece, [(0, units(piece))], 0)
            local = sorted(range(len(piece)), key=lambda i: places[0][i])
        elif re.fullmatch(r"[\s│|]+", piece):
            local = range(len(piece))
        else:
            local = solve(icu, piece, columns)["rows"][0]["order"]
        found = forms(icu, piece)
        order += [done + i for i in local]
        shapes += [found.get(i, "none") for i in range(len(piece))]
        done += len(piece)
    return {"rows": [{"order": order, "forms": shapes}]}


def main():
    icu = Icu()
    cases = []
    with open(HERE / "inputs.tsv", encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t", quoting=csv.QUOTE_NONE):
            answer = (solve if row["level"] == "standard" else columns_apart)(icu, row["text"], int(row["columns"]))
            cases.append({"id": row["id"], "level": row["level"], "about": row["about"], "columns": int(row["columns"]),
                          "text": row["text"], "letters": clusters(row["text"]), **answer})
    lines = ",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cases)
    (HERE / "cases.json").write_text(f"[\n{lines}\n]\n", encoding="utf-8")
    print(f"{len(cases)} cases written with ICU {icu.version}")


if __name__ == "__main__":
    main()
