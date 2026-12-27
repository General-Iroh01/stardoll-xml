# -*- coding: utf-8 -*-
"""veri/veri.js'i index.html icine gomer; dosya cift tikla acilsin diye."""
import sys, os, re
OUT = sys.argv[1]
h = open(os.path.join(OUT, "index.html"), encoding="utf-8").read()
v = open(os.path.join(OUT, "veri", "veri.js"), encoding="utf-8").read()
v = v.replace("</", "<\\/")                      # </script> kaza riski
disli = '<script src="veri/veri.js"></script>'
gomulu = "<script>\n" + v + "</script>"
if disli in h:
    h = h.replace(disli, gomulu)
else:
    # yeniden gomme: eski gomulu blogu degistir
    h = re.sub(r"<script>\nwindow\.VERI = .*?</script>", gomulu, h, count=1, flags=re.S)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="").write(h)
print("index.html:", os.path.getsize(os.path.join(OUT, "index.html")), "bayt (veri gomuldu)")
