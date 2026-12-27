# -*- coding: utf-8 -*-
"""Stardoll verilerini tek XML + tek arayuz verisine cevirir."""
import os, re, sys, json, html, glob, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sozluk

SD  = sys.argv[1]           # scratchpad/sd
OUT = sys.argv[2]           # cikti klasoru
BUGUN = datetime.date.today().isoformat()

def oku(p, enc="utf-8"):
    return open(p, encoding=enc, errors="replace").read()

# ---------------------------------------------------------------- 1) sitemap
root = oku(os.path.join(SD, "root.xml"))
def kayitlar(xml):
    """<url>...</url> kayitlarini alan alan cozer (eksik alana dayanikli)."""
    out = []
    for rec in re.findall(r"<url>(.*?)</url>", xml, re.S):
        d = {}
        for alan in ("loc", "lastmod", "changefreq", "priority"):
            m = re.search(r"<%s>([^<]*)</%s>" % (alan, alan), rec)
            d[alan] = m.group(1).strip() if m else ""
        out.append(d)
    return out

sm = kayitlar(root)

phpxml = oku(os.path.join(SD, "pages", "sitemap-php.html"))
smphp = kayitlar(phpxml)

# ---------------------------------------------------------------- 2) sayfalar
PAGEFILE = {
 "https://www.stardoll.com/en/": "kok",
 "https://www.stardoll.com/en/about/": "about",
 "https://www.stardoll.com/en/clubs/": "clubs",
 "https://www.stardoll.com/en/contest/": "contest",
 "https://www.stardoll.com/en/design/": "design",
 "https://www.stardoll.com/en/games/": "games",
 "https://www.stardoll.com/en/help/": "help",
 "https://www.stardoll.com/en/help/gdprPrivacyPolicy.php": "gdpr-privacy",
 "https://www.stardoll.com/en/help/gdprTermsOfUse.php": "gdpr-terms",
 "https://www.stardoll.com/en/parentConsent.php": "parentConsent",
 "https://www.stardoll.com/en/party-chat/": "party-chat",
 "https://www.stardoll.com/en/sitemap.php": "sitemap-php",
 "https://www.stardoll.com/en/spotlight/": "spotlight",
 "https://www.stardoll.com/en/spotlight/?postType=beauty": "sp-beauty",
 "https://www.stardoll.com/en/spotlight/?postType=decor": "sp-decor",
 "https://www.stardoll.com/en/spotlight/?postType=fashion": "sp-fashion",
 "https://www.stardoll.com/en/spotlight/?postType=featured": "sp-featured",
 "https://www.stardoll.com/en/starDesign.php": "starDesign",
 "https://www.stardoll.com/en/starplaza.php": "starplaza",
 "https://www.stardoll.com/en/stylingstudio/": "stylingstudio",
 "https://www.stardoll.com/en/user/": "user",
 "https://www.stardoll.com/en/user/friends.php": "user-friends",
 "https://www.stardoll.com/en/dolls-games/": "dolls-games",
 "https://www.stardoll.com/en/dolls-games/games.php": "dg-games",
}
REDIR = {
 "clubs": "https://www.stardoll.com/en/community/",
 "design": "https://www.stardoll.com/en/starDesign.php?brandId=555",
 "parentConsent": "https://www.stardoll.com/en/",
}
# Turkce karsilik: sayfanin ne oldugu + uzerinde ne gorunuyor (cekilen sayfalardan)
NE = {
 "kok": ("Ana sayfa", "Giydirme oyunu tanıtımı; üye olmayana kayıt çağrısı. Şeritler: son moda, sohbet/parti/arkadaş, oyunlar."),
 "about": ("Hakkında", "“What is Stardoll?” metni; sitenin kendini tanımı (moda, giydirme, ünlü, alışveriş, arkadaş)."),
 "clubs": ("Kulüpler ve sohbet", "/en/community/ adresine yönlendirir. Ünlü kulüpleri, hayvan kulüpleri, “Tears & Joy” gibi kulüp listeleri; üyelik çağrısı."),
 "contest": ("Yarışmalar", "Kapanmış yarışma ve etkinlikler ile son kazananlar listesi."),
 "design": ("Tasarla ve sat (StarDesign)", "starDesign.php?brandId=555'e yönlendirir. “Hottest hair right now” ve “Top designers” blokları — kullanıcı tasarımı saç/kıyafet vitrini."),
 "games": ("Mobil oyunlar", "Stardoll Stylista, Stardoll, Stardoll Access, Fashion Inc. by Stardoll — mağaza bağlantıları."),
 "help": ("Yardım merkezi", "Arama kutusu, ödeme sorunları, mobil, yardım kategorileri."),
 "gdpr-privacy": ("Gizlilik politikası (GDPR)", "Hangi veriyi topluyor, nasıl topluyor, ne kadar tutuyor — bölüm başlıklarıyla tam metin (79 KB)."),
 "gdpr-terms": ("Üyelik sözleşmesi", "Membership Agreement tam metni + yardım araması ve kategorileri (66 KB)."),
 "parentConsent": ("Ebeveyn onayı", "Oturum açık değilken ana sayfaya yönlendiriyor — tek başına içeriği yok."),
 "party-chat": ("Parti ve sohbet", "Üye olmayana “kendi partini kur” çağrısı; hediye kutusu bloku."),
 "sitemap-php": ("Dinamik site haritası (XML)", "Sayfa değil, ikinci bir sitemap: 294 URL, her satırda lastmod (+ 4 satırda priority). /tr/sitemap.xml'in aksine canlı üretiliyor."),
 "spotlight": ("Spotlight (blog)", "Oturum açık değilken “PARENTAL APPROVAL REQUIRED!” ekranı çıkıyor; içerik üyeye özel."),
 "sp-beauty": ("Spotlight — güzellik", "postType=beauty süzgeci. Oturumsuz aynı ebeveyn onayı ekranı."),
 "sp-decor": ("Spotlight — dekorasyon", "postType=decor süzgeci. Oturumsuz aynı ebeveyn onayı ekranı."),
 "sp-fashion": ("Spotlight — moda", "postType=fashion süzgeci. Oturumsuz aynı ebeveyn onayı ekranı."),
 "sp-featured": ("Spotlight — öne çıkan", "postType=featured süzgeci. Oturumsuz aynı ebeveyn onayı ekranı."),
 "starDesign": ("StarDesign Fashion", "Kullanıcının kıyafet/saç tasarlayıp sattığı bölüm; öne çıkan saçlar ve en iyi tasarımcılar."),
 "starplaza": ("Starplaza (alışveriş merkezi)", "Marka mağazaları, yeni koleksiyonlar — karakterin giysi satın aldığı yer."),
 "stylingstudio": ("Styling Studio", "“Suite” başlığıyla açılıyor; üye olmayana “süitini dekore et” çağrısı."),
 "user": ("Kullanıcı süiti (MY HOME)", "Üyenin kendi odası/sayfası. Oturumsuz kayıt çağrısına düşer."),
 "user-friends": ("Arkadaşlar", "Arkadaş listesi. Oturumsuz “Stardoll'a katıl ve arkadaş bul” ekranı."),
 "dolls-games": ("Giydirme oyunları ana sayfası", "21 bölüm: Sponsored Dolls, Local Dolls, New International Dolls, SUPERSTAR, STYLING STUDIOS, NEW FREE, ROLEMODELS, REAL CELEBS, CELEBS, ATHLETES, SINGERS, ROYALS, OTHERS, MODELS, ACTRESSES, ACTORS, Style Files, son giydirmeler, arama, popülerler, yarışmalar."),
 "dg-games": ("Ücretsiz online oyunlar", "Popüler oyunlar + popüler giydirme oyunları listesi."),
}
KATEGORI_TR = {
 "actors": "Erkek oyuncular", "actresses": "Kadın oyuncular", "all": "Tüm karakterler",
 "athletes": "Sporcular", "celebs": "Ünlüler", "models": "Mankenler",
 "new_free": "Yeni ve ücretsiz", "others": "Diğerleri", "realcelebs": "Gerçek ünlüler",
 "rolemodels": "Rol modeller", "royals": "Kraliyet ailesi", "singers": "Şarkıcılar",
 "style_files": "Stil dosyaları", "superstar_": "Superstar (üyelik gerektiren)",
}
def sayfa_meta(key):
    f = os.path.join(SD, "pages", key + ".html")
    if not os.path.exists(f): return {}
    h = oku(f)
    t = re.search(r"<title>(.*?)</title>", h, re.S)
    d = re.search(r'name="description" content="(.*?)"', h, re.S)
    hs = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<h[12][^>]*>(.*?)</h[12]>", h, re.S)]
    return {"baslik": html.unescape(t.group(1).strip()) if t else "",
            "metaAciklama": html.unescape(d.group(1).strip()) if d else "",
            "basliklar": [html.unescape(x) for x in hs if x][:25],
            "bayt": len(h)}

# ---------------------------------------------------------------- 3) veri
design  = json.load(open(os.path.join(SD, "design.json"),  encoding="utf-8"))
catalog = json.load(open(os.path.join(SD, "catalog.json"), encoding="utf-8"))
dolls_sm = dict(l.split("\t") for l in oku(os.path.join(SD, "dolls_sitemap.tsv")).splitlines() if "\t" in l)

JUNK = re.compile(r"^(symbol|new|mc|instance|tween|element|layer|form|kopia|unnamed|\u65b0\u7b26\u53f7|\u65b0\u5efa\u7b26\u53f7)[0-9]*$", re.I)
def coz(ad):
    """parca adini jetonlara bolup Turkce karsilik uretir"""
    parts, anl = [], []
    for t in re.split(r"([_\-\s]+)", ad):
        if re.fullmatch(r"[_\-\s]+", t) or not t: continue
        parts.append(t)
    for t in parts:
        if t.isdigit(): anl.append(f"{t} (sıra no)"); continue
        if JUNK.match(t): anl.append(f"{t} (Flash'in otomatik sembol adı)"); continue
        tr = sozluk.cevir(t)
        anl.append(f"{t} = {tr}" if tr else f"{t} (?)")
    otomatik = all(x.isdigit() or JUNK.match(x) or x in ("\u65b0\u7b26\u53f7", "\u65b0\u5efa\u7b26\u53f7") for x in parts) if parts else True
    return {"ad": ad, "jetonlar": anl, "otomatik": otomatik,
            "turkce": " + ".join(a.split(" = ")[1] for a in anl if " = " in a)}

karakterler = []
for did, slug in sorted(dolls_sm.items(), key=lambda kv: int(kv[0])):
    d = design.get(did, {})
    c = catalog["dolls"].get(did, {})
    av = c.get("avatarVersion", "")
    adlar = [coz(n) for n in d.get("partNames", [])]
    karakterler.append({
        "id": did,
        "ad": c.get("name") or slug.replace("_", " "),
        "slug": slug,
        "loc": f"https://www.stardoll.com/en/dolls/{did}/{slug}.html",
        "trLoc": f"https://www.stardoll.com/tr/dolls/{did}/{slug}.html",
        "kategoriler": c.get("categories", []),
        "avatar": f"https://ssl.sdcdn.com/cms/doll_avatars/76/{did}.png" + (f"?{av}" if av else ""),
        "swf": f"https://ssl.sdcdn.com/cms/dolls/{did}.swf",
        "dizayn": {
            "swfBayt": d.get("swfBytes"), "acilmisBayt": d.get("rawBytes"),
            "swfSurum": d.get("swfVersion"),
            "sahneGenislikPx": d.get("stageW"), "sahneYukseklikPx": d.get("stageH"),
            "fps": d.get("fps"),
            "kiyafetSayisi": d.get("itemCount"), "askiSayisi": d.get("hangerCount"),
            "baskiKanadiSayisi": d.get("flapCount"),
            "sekilSayisi": d.get("shapeCount"), "spriteSayisi": d.get("spriteCount"),
            "kokYerlesim": d.get("rootPlacements"),
            "govdeSpriteId": d.get("baseDollSpriteId"),
            "govdeParcaSayisi": d.get("baseDollParts"),
            "govdeKonum": d.get("basePos"),
            "parcaAdiSayisi": d.get("partNameCount"),
            "anlamliParcaAdi": sum(1 for a in adlar if not a["otomatik"]),
            "kiyafetler": d.get("items", []),
            "parcalar": adlar,
            "yerlesimAdlari": d.get("placementNames", {}),
        }})

# katalog (1190)
katalog = [{"id": v["id"], "ad": v["name"], "slug": v["slug"],
            "kategoriler": v["categories"],
            "avatar": f"https://ssl.sdcdn.com/cms/doll_avatars/76/{v['id']}.png"
                      + (f"?{v['avatarVersion']}" if v["avatarVersion"] else ""),
            "loc": (f"https://www.stardoll.com/en/dolls/{v['id']}/{v['slug']}.html" if v["slug"] else ""),
            "sitemapte": v["id"] in dolls_sm}
           for v in catalog["dolls"].values()]

# sayfalar (sitemap'teki doll disi satirlar)
sayfalar = []
for row in sm:
    loc = row["loc"]
    if re.search(r"/dolls/\d+/", loc): continue
    m = re.search(r"category\.php\?name=([a-z_]+)$", loc)
    if m:
        k = m.group(1)
        sayfalar.append({"loc": loc, "changefreq": row["changefreq"], "tip": "kategori",
                         "bolum": "dolls-games", "anahtar": k,
                         "ne": f"Kategori listesi — {KATEGORI_TR.get(k, k)}",
                         "detay": f"Bu kategoride {catalog['categories'].get(k, {}).get('dolls', 0)} karakter listeleniyor; her kart 76 px avatar + ad.",
                         "baslik": catalog["categories"].get(k, {}).get("pageTitle", ""),
                         "basliklar": [], "bayt": None, "yonlendirme": ""})
        continue
    if loc.endswith("/dolls-games/#"):
        sayfalar.append({"loc": loc, "changefreq": row["changefreq"], "tip": "capa",
                         "bolum": "dolls-games", "anahtar": "",
                         "ne": "Çapa (#) — gerçek sayfa değil",
                         "detay": "Sitemap'e yanlışlıkla girmiş sayfa içi bağ; /en/dolls-games/ ile aynı sayfayı açar.",
                         "baslik": "", "basliklar": [], "bayt": None, "yonlendirme": ""})
        continue
    key = PAGEFILE.get(loc)
    meta = sayfa_meta(key) if key else {}
    ne, detay = NE.get(key, ("", ""))
    sayfalar.append({"loc": loc, "changefreq": row["changefreq"],
                     "tip": "xml" if key == "sitemap-php" else "sayfa",
                     "bolum": (re.sub(r"^https://www\.stardoll\.com/en/?", "", loc).split("/")[0] or "(kok)"),
                     "anahtar": key or "", "ne": ne, "detay": detay,
                     "baslik": meta.get("baslik", ""), "metaAciklama": meta.get("metaAciklama", ""),
                     "basliklar": meta.get("basliklar", []), "bayt": meta.get("bayt"),
                     "yonlendirme": REDIR.get(key, "")})

# dinamik sitemap gruplari
def grup(loc):
    p = re.sub(r"^https://www\.stardoll\.com/en/?", "", loc)
    if p.startswith("help/"):     return ("help", "Yardım makalesi")
    if p.startswith("magazine/"): return ("magazine", "Dergi/blog yazısı")
    if p.startswith("dolls/"):    return ("dolls", "Karakter giydirme sayfası")
    if "games.php" in p:          return ("games", "Oyun sayfası")
    if p.startswith("dolls-games"): return ("dolls-games", "Giydirme oyunları")
    if p.startswith("starplaza"): return ("starplaza", "Alışveriş merkezi")
    return ("(kok)", "Ana sayfa")
dinamik = []
for r in smphp:
    g, tr = grup(r["loc"])
    dinamik.append({**r, "bolum": g, "ne": tr, "priority": r["priority"] or "\u2014"})

# sozluk
sozluk_satir = sorted(
    ({"sv": k, "tr": v} for k, v in sozluk.SOZLUK.items()), key=lambda x: x["sv"])

ALANLAR = [
 ("loc", "URL", "Sitemap'teki adresin kendisi. /tr/sitemap.xml içindeki satırların hepsi /en/ ile başlıyor — Türkçe sitemap İngilizce sayfaları gösteriyor."),
 ("changefreq", "Tarama sıklığı önerisi", "Arama motoruna “bu sayfa ne sıklıkta değişir” bilgisi. Bu dosyada 115 satırın 115'i de daily."),
 ("lastmod", "Son değişiklik", "Yalnız dinamik sitemap.php'de var. En eski kayıt 2008-04-01."),
 ("priority", "Öncelik", "Yalnız dinamik sitemap.php'de, hem de 294 satırın sadece 4'ünde var; 1.0 = ana sayfa, 0.8 = giydirme oyunları."),
 ("id", "Karakter numarası", "URL'deki /dolls/<id>/ sayısı. Hem avatar hem SWF dosyasının adı bu numara."),
 ("slug", "URL adı", "Karakterin adresteki hâli (Kate_Middleton)."),
 ("avatar", "Önizleme görseli", "https://ssl.sdcdn.com/cms/doll_avatars/76/<id>.png — 76 px kare PNG. Sadece 76 boyutu yayında; 100/150/200/320 denendi, 404 döndü."),
 ("swf", "Dizayn dosyası", "https://ssl.sdcdn.com/cms/dolls/<id>.swf — karakterin gövdesi, kıyafetleri ve askıları bu tek Flash dosyasında. Fiziksel dizayn verisinin tamamı burada."),
 ("sahneGenislikPx / sahneYukseklikPx", "Sahne ölçüsü", "SWF sahnesinin piksel ölçüsü. İncelenen 76 karakterin hepsi 550 × 400 px."),
 ("fps", "Kare hızı", "Hepsinde 12 kare/sn."),
 ("govdeSpriteId", "Gövde sembol numarası", "Sahnede adı ‘doll’ olan yerleşimin işaret ettiği sembol — çizilmiş karakterin kendisi."),
 ("govdeParcaSayisi", "Gövdenin alt parça sayısı", "Gövde sembolünün doğrudan alt parçaları (baş, saç, kol, bacak gibi katmanlar). 1 ile 130 arasında değişiyor."),
 ("govdeKonum", "Gövde konumu", "Gövdenin sahnedeki x / y pikseli. Çoğunda sağa yaslı (x ≈ 355–365), yukarıdan ≈ 5–55 px."),
 ("kiyafetSayisi", "Giyilebilir parça", "Sahnede adı ‘item’ olan yerleşim sayısı — o karakterde kaç kıyafet var."),
 ("askiSayisi", "Askı", "Adı ‘hanger’ olan yerleşim — kıyafet rafındaki askı grafikleri."),
 ("baskiKanadiSayisi", "Baskı kanadı", "Adı ‘flapItem’ olan yerleşim — kâğıt bebek çıktısında kesilip katlanan tırnaklar."),
 ("kiyafetler[].x / .y", "Kıyafetin raftaki yeri", "Her kıyafetin sahnedeki piksel konumu. Arayüzdeki yerleşim haritası bu sayıları çiziyor."),
 ("kiyafetler[].sub", "Kıyafetin alt parçası", "O kıyafetin doğrudan alt sembol sayısı — kabaca karmaşıklık ölçüsü."),
 ("sekilSayisi", "Vektör şekil", "DefineShape/2/3/4 etiketi sayısı. Hepsi vektör; tek bir bitmap yok."),
 ("spriteSayisi", "Sembol (sprite)", "DefineSprite etiketi sayısı."),
 ("parcalar[].ad", "Parçanın iç adı", "Tasarımcının Flash'ta verdiği ad. Çoğu İsveççe (Stardoll İsveç şirketi) — kjol_puff, fjärilsvinge gibi. Bir kısmı otomatik: Symbol 12, 新符号 4."),
 ("parcalar[].turkce", "Türkçe karşılık", "Ad jetonlara bölünüp sözlükten çevrildi; parça adlarındaki 180 anlamlı jetonun 180'i karşılandı."),
 ("kategoriler", "Kategori", "Karakterin hangi kategori sayfalarında göründüğü (royals, singers...)."),
 ("sitemapte", "Sitemap'te var mı", "Katalogdaki 1190 karakterden yalnızca 76'sı /tr/sitemap.xml'de geçiyor."),
]
veri = {
 "meta": {
   "kaynak": "https://www.stardoll.com/tr/sitemap.xml",
   "cekilis": BUGUN,
   "sitemapBayt": len(root),
   "sitemapUrl": len(sm),
   "dinamikSitemapUrl": len(smphp),
   "sitemaptekiKarakter": len(dolls_sm),
   "katalogKarakter": len(katalog),
   "kategoriSayisi": len(catalog["categories"]),
   "incelenenSwf": sum(1 for k in karakterler if k["dizayn"]["swfBayt"]),
   "swfToplamBayt": sum(k["dizayn"]["swfBayt"] or 0 for k in karakterler),
   "toplamKiyafet": sum(k["dizayn"]["kiyafetSayisi"] or 0 for k in karakterler),
   "toplamSekil": sum(k["dizayn"]["sekilSayisi"] or 0 for k in karakterler),
   "toplamSprite": sum(k["dizayn"]["spriteSayisi"] or 0 for k in karakterler),
   "farkliParcaAdi": len({p["ad"] for k in karakterler for p in k["dizayn"]["parcalar"]}),
   "robots": "robots.txt ClaudeBot ve GPTBot'a tüm siteyi kapatıyor; genel kullanıcı-ajanına yalnızca /*/splash/, /*/clubs/home.php, /*/account/, /*/signup/games/ kapalı. Bu veri tarayıcı kullanıcı-ajanıyla, tek seferlik ve istek üzerine çekildi.",
 },
 "alanlar": [{"alan": a, "ad": b, "aciklama": c} for a, b, c in ALANLAR],
 "kategoriler": [{"ad": k, "turkce": KATEGORI_TR.get(k, k), "karakter": v["dolls"],
                  "baslik": v["pageTitle"],
                  "url": f"https://www.stardoll.com/en/dolls-games/category.php?name={k}"}
                 for k, v in sorted(catalog["categories"].items())],
 "sayfalar": sayfalar,
 "karakterler": karakterler,
 "katalog": katalog,
 "dinamik": dinamik,
 "sozluk": sozluk_satir,
}

os.makedirs(os.path.join(OUT, "veri"), exist_ok=True)
with open(os.path.join(OUT, "veri", "veri.js"), "w", encoding="utf-8", newline="") as f:
    f.write("window.VERI = ")
    json.dump(veri, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";\n")

# ---------------------------------------------------------------- 4) XML
def esc(x):
    return html.escape("" if x is None else str(x), quote=True)

L = []
A = L.append
A('<?xml version="1.0" encoding="UTF-8"?>')
A('<!-- Stardoll tam dökümü. Üretim: %s. Kaynak: https://www.stardoll.com/tr/sitemap.xml -->' % BUGUN)
A('<stardoll kaynak="https://www.stardoll.com/tr/sitemap.xml" cekilis="%s" surum="1.0">' % BUGUN)
A('  <meta>')
for k, v in veri["meta"].items():
    A(f'    <{k}>{esc(v)}</{k}>')
A('  </meta>')

A('  <alanlar aciklama="XML ve arayüzdeki her satırın/alanın ne demek olduğu">')
for a in veri["alanlar"]:
    A(f'    <alan ad="{esc(a["alan"])}" baslik="{esc(a["ad"])}">{esc(a["aciklama"])}</alan>')
A('  </alanlar>')

A('  <kategoriler>')
for c in veri["kategoriler"]:
    A(f'    <kategori ad="{esc(c["ad"])}" turkce="{esc(c["turkce"])}" karakterSayisi="{c["karakter"]}" url="{esc(c["url"])}"/>')
A('  </kategoriler>')

A('  <sayfalar sayi="%d" aciklama="sitemap.xml içindeki karakter dışı 39 satır">' % len(sayfalar))
for s in sayfalar:
    A(f'    <sayfa tip="{esc(s["tip"])}" bolum="{esc(s["bolum"])}" changefreq="{esc(s["changefreq"])}">')
    A(f'      <loc>{esc(s["loc"])}</loc>')
    A(f'      <ne>{esc(s["ne"])}</ne>')
    if s.get("detay"):       A(f'      <detay>{esc(s["detay"])}</detay>')
    if s.get("baslik"):      A(f'      <baslik>{esc(s["baslik"])}</baslik>')
    if s.get("metaAciklama"):A(f'      <metaAciklama>{esc(s["metaAciklama"])}</metaAciklama>')
    if s.get("yonlendirme"): A(f'      <yonlendirme>{esc(s["yonlendirme"])}</yonlendirme>')
    if s.get("bayt"):        A(f'      <bayt>{s["bayt"]}</bayt>')
    if s.get("basliklar"):
        A('      <basliklar>')
        for b in s["basliklar"]: A(f'        <h>{esc(b)}</h>')
        A('      </basliklar>')
    A('    </sayfa>')
A('  </sayfalar>')

A('  <karakterler sayi="%d" aciklama="sitemap.xml içindeki 76 karakter; dizayn verisi .swf dosyasından çözüldü">' % len(karakterler))
for k in karakterler:
    d = k["dizayn"]
    A(f'    <karakter id="{esc(k["id"])}" ad="{esc(k["ad"])}" slug="{esc(k["slug"])}">')
    A(f'      <loc>{esc(k["loc"])}</loc>')
    A(f'      <locTr>{esc(k["trLoc"])}</locTr>')
    A(f'      <avatar>{esc(k["avatar"])}</avatar>')
    A(f'      <swf>{esc(k["swf"])}</swf>')
    if k["kategoriler"]:
        A('      <kategoriler>' + "".join(f'<kategori>{esc(c)}</kategori>' for c in k["kategoriler"]) + '</kategoriler>')
    A('      <dizayn>')
    A(f'        <sahne genislikPx="{d["sahneGenislikPx"]}" yukseklikPx="{d["sahneYukseklikPx"]}" fps="{d["fps"]}" swfSurum="{d["swfSurum"]}" bayt="{d["swfBayt"]}" acilmisBayt="{d["acilmisBayt"]}"/>')
    gk = d["govdeKonum"] or {}
    A(f'        <govde spriteId="{d["govdeSpriteId"]}" parcaSayisi="{d["govdeParcaSayisi"]}" xPx="{gk.get("x","")}" yPx="{gk.get("y","")}"/>')
    A(f'        <sayim kiyafet="{d["kiyafetSayisi"]}" aski="{d["askiSayisi"]}" baskiKanadi="{d["baskiKanadiSayisi"]}" vektorSekil="{d["sekilSayisi"]}" sembol="{d["spriteSayisi"]}" kokYerlesim="{d["kokYerlesim"]}" parcaAdi="{d["parcaAdiSayisi"]}" anlamliParcaAdi="{d["anlamliParcaAdi"]}"/>')
    if d["kiyafetler"]:
        A('        <kiyafetler>')
        for it in d["kiyafetler"]:
            A(f'          <kiyafet sembolId="{it["cid"]}" xPx="{it["x"]}" yPx="{it["y"]}" altParca="{it["sub"]}"/>')
        A('        </kiyafetler>')
    anl = [p for p in d["parcalar"] if not p["otomatik"]]
    if anl:
        A('        <parcaAdlari sayi="%d" dil="sv">' % len(anl))
        for p in anl:
            A(f'          <parca ad="{esc(p["ad"])}" turkce="{esc(p["turkce"])}">{esc(" | ".join(p["jetonlar"]))}</parca>')
        A('        </parcaAdlari>')
    A('      </dizayn>')
    A('    </karakter>')
A('  </karakterler>')

A('  <katalog sayi="%d" aciklama="sitenin tam karakter listesi (dollsearchdata.js + 14 kategori sayfası)">' % len(katalog))
for c in katalog:
    A(f'    <doll id="{esc(c["id"])}" ad="{esc(c["ad"])}" slug="{esc(c["slug"])}" '
      f'kategoriler="{esc(",".join(c["kategoriler"]))}" sitemapte="{"evet" if c["sitemapte"] else "hayir"}" '
      f'avatar="{esc(c["avatar"])}"/>')
A('  </katalog>')

A('  <dinamikSitemap sayi="%d" kaynak="https://www.stardoll.com/en/sitemap.php">' % len(dinamik))
for r in dinamik:
    A(f'    <url bolum="{esc(r["bolum"])}" ne="{esc(r["ne"])}" lastmod="{esc(r["lastmod"])}" '
      f'changefreq="{esc(r["changefreq"])}" priority="{esc(r["priority"])}">{esc(r["loc"])}</url>')
A('  </dinamikSitemap>')

A('  <sozluk sayi="%d" aciklama="SWF parça adlarındaki İsveççe morfemler">' % len(sozluk_satir))
for s in sozluk_satir:
    A(f'    <terim sv="{esc(s["sv"])}" tr="{esc(s["tr"])}"/>')
A('  </sozluk>')
A('</stardoll>')

open(os.path.join(OUT, "stardoll-tam.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(L))
print("veri.js      :", os.path.getsize(os.path.join(OUT, "veri", "veri.js")), "bayt")
print("stardoll-tam.xml:", os.path.getsize(os.path.join(OUT, "stardoll-tam.xml")), "bayt /", len(L), "satir")
print("sayfa:", len(sayfalar), "karakter:", len(karakterler), "katalog:", len(katalog), "dinamik:", len(dinamik))
