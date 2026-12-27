# -*- coding: utf-8 -*-
import re, json, sys, os, glob, html
SD = sys.argv[1]
ANCHOR = re.compile(r'<a\s[^>]*href="/en/dolls/(\d+)/([^"]*?)\.html"(.*?)</a>', re.S)
TITLE  = re.compile(r'title="([^"]*)"')
CAP    = re.compile(r'imageCaption">(.*?)</span>', re.S)
AVER   = re.compile(r'doll_avatars/(\d+)/(\d+)\.png\?(\d+)')

cats, names, av, avsizes = {}, {}, {}, set()
catinfo = {}
for f in sorted(glob.glob(os.path.join(SD, "cats", "*.html"))):
    cname = os.path.basename(f)[:-5]
    h = open(f, encoding="utf-8", errors="replace").read()
    found = {}
    for i, slug, rest in ANCHOR.findall(h):
        nm = ""
        m = TITLE.search(rest)
        if m: nm = m.group(1)
        else:
            m = CAP.search(rest)
            if m: nm = re.sub(r'<[^>]+>', '', m.group(1))
        nm = html.unescape(nm).strip()
        found[i] = nm
        cats.setdefault(i, set()).add(cname)
        if nm and (i not in names or len(nm) > len(names[i].get("title", ""))):
            names[i] = {"slug": slug, "title": nm}
        elif i not in names:
            names[i] = {"slug": slug, "title": nm}
    for sz, i, v in AVER.findall(h):
        av[i] = v; avsizes.add(sz)
    t = re.search(r'<title>(.*?)</title>', h, re.S)
    catinfo[cname] = {"dolls": len(found), "pageTitle": (t.group(1).strip() if t else "")}

ds = open(os.path.join(SD, "dollsearchdata.js"), encoding="utf-8", errors="replace").read()
search = {i: nm.replace('\\"', '"') for nm, i in re.findall(r'name:"((?:[^"\\]|\\.)*)",id:"(\d+)"', ds)}

allids = sorted(set(list(cats) + list(search)), key=int)
out = {"categories": catinfo,
       "avatarSizes": sorted(avsizes, key=int),
       "dolls": {i: {"id": i,
                     "name": search.get(i) or names.get(i, {}).get("title", ""),
                     "nameOnPage": names.get(i, {}).get("title", ""),
                     "slug": names.get(i, {}).get("slug", ""),
                     "categories": sorted(cats.get(i, [])),
                     "avatarVersion": av.get(i, "")} for i in allids}}
open(os.path.join(SD, "catalog.json"), "w", encoding="utf-8", newline="").write(
    json.dumps(out, ensure_ascii=False, indent=1))
sys.stdout.reconfigure(encoding="utf-8")
print("kategori:", {k: v["dolls"] for k, v in catinfo.items()})
print("doll kaydi:", len(out["dolls"]),
      "| kategorisiz:", sum(1 for v in out["dolls"].values() if not v["categories"]),
      "| adsiz:", sum(1 for v in out["dolls"].values() if not v["name"]),
      "| avatar boyutlari:", sorted(avsizes, key=int))
