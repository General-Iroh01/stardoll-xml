# -*- coding: utf-8 -*-
import json, re, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(sys.argv[1], encoding="utf-8"))
names = sorted({n for v in d.values() for n in v.get("partNames", [])})
junk = re.compile(r"^(symbol|new|mc|instance|tween|element|layer|form|copy|kopia|unnamed|新符号|新建符号)[0-9]*$", re.I)
toks = Counter()
for n in names:
    for t in re.split(r"[_\-\s0-9]+", n):
        t = t.strip().lower()
        if not t or junk.match(t):
            continue
        toks[t] += 1
print("farkli parca adi:", len(names), "| anlamli jeton:", len(toks))
print(", ".join(f"{k}({c})" for k, c in toks.most_common(220)))
