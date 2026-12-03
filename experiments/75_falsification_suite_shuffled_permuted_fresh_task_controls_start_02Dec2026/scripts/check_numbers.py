"""Every decimal number in a hand-written results.md header must match a value in the result JSON(s) or the rendered tables.
Signed numbers (+x / -x) must match with their sign; unsigned numbers may match |value|. Any rounding to 1-4 decimals (and x100 for percents) counts."""
import json, re, sys
md, tables, *js = sys.argv[1:]
signed, unsigned = set(), set()
def walk(x):
    if isinstance(x, dict): [walk(v) for v in x.values()]
    elif isinstance(x, list): [walk(v) for v in x]
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        for d in (1, 2, 3, 4):
            for v in (x, x * 100):
                signed.add(f"{v:+.{d}f}"); unsigned.add(f"{abs(v):.{d}f}")
for j in js: walk(json.load(open(j)))
tab = open(tables).read()
for m in re.finditer(r"(?<![\w.])([-+]?)(\d+\.\d+)", tab):
    unsigned.add(m.group(2)); signed.add(("-" if m.group(1) == "-" else "+") + m.group(2))
miss = []
for m in re.finditer(r"(?<![\w.\d])([-+\u2212]?)(\d+\.\d+)", open(md).read()):
    sg, n = m.group(1).replace("\u2212", "-"), m.group(2)
    ok = (sg + n) in signed if sg else n in unsigned
    if not ok:
        miss.append(sg + n)
print(md, "unmatched:", sorted(set(miss)))
sys.exit(1 if miss else 0)
