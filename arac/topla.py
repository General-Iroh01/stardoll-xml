# -*- coding: utf-8 -*-
import sys, os, json, glob
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from swfdoll import analyse

SWF = sys.argv[1]; OUT = sys.argv[2]
res = {}
for f in sorted(glob.glob(os.path.join(SWF, "*.swf")), key=lambda p: int(os.path.basename(p)[:-4])):
    did = os.path.basename(f)[:-4]
    try:
        d = analyse(f, did)
    except Exception as e:
        res[did] = {"dollId": did, "error": f"{type(e).__name__}: {e}"}; continue
    names = Counter(p.get("name", "(isimsiz)") for p in d["rootPlacements"])
    spr = {s["spriteId"]: s for s in d["sprites"]}
    base = [p for p in d["rootPlacements"] if p.get("name") == "doll"]
    baseid = base[0]["characterId"] if base else None
    parts = sorted({n for s in d["sprites"] for n in s["childNames"]})
    items = [p for p in d["rootPlacements"] if p.get("name") == "item"]
    res[did] = {
        "dollId": did,
        "swfBytes": d["bytesCompressed"], "rawBytes": d["bytesRaw"],
        "swfVersion": d["swfVersion"],
        "stageW": d["stagePx"]["width"], "stageH": d["stagePx"]["height"],
        "fps": d["frameRate"],
        "shapeCount": d["shapeCount"], "spriteCount": d["spriteCount"],
        "rootPlacements": d["rootPlacementCount"],
        "placementNames": dict(names),
        "itemCount": names.get("item", 0),
        "hangerCount": names.get("hanger", 0),
        "flapCount": names.get("flapItem", 0),
        "baseDollSpriteId": baseid,
        "baseDollParts": len(spr.get(baseid, {}).get("childIds", [])) if baseid else 0,
        "basePos": {"x": base[0]["xPx"], "y": base[0]["yPx"]} if base else None,
        "partNames": parts,
        "partNameCount": len(parts),
        "items": [{"cid": p["characterId"], "x": p["xPx"], "y": p["yPx"],
                   "sub": len(spr.get(p["characterId"], {}).get("childIds", []))} for p in items],
    }
open(OUT, "w", encoding="utf-8", newline="").write(json.dumps(res, ensure_ascii=False, indent=1))
tot = Counter()
for v in res.values():
    for n in v.get("partNames", []):
        for tok in n.replace("-", "_").split("_"):
            if tok: tot[tok.lower()] += 1
print("doll:", len(res), "hatali:", sum(1 for v in res.values() if "error" in v))
print("farkli parca adi:", len({n for v in res.values() for n in v.get('partNames',[])}))
print("en sik 120 jeton:")
sys.stdout.reconfigure(encoding="utf-8")
print(", ".join(f"{k}:{c}" for k, c in tot.most_common(120)))
