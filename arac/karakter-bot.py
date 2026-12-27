# -*- coding: utf-8 -*-
"""
karakter-bot — herhangi bir Stardoll adresindeki karakteri açıklamalı XML'e çevirir.

Kullanım:
    python arac/karakter-bot.py <girdi> [-o cikti.xml] [--onbellek KLASOR] [--sessiz]

<girdi> şunlardan biri olabilir:
    https://www.stardoll.com/tr/dolls/1642/Kate_Middleton.html   tek karakter
    https://www.stardoll.com/tr/dolls-games/category.php?name=royals   sayfadaki herkes
    1642                                                          doğrudan numara
    "Kate Middleton"                                              katalogdan ada göre

Çıktı: her kodun ne anlama geldiğini yanında yazan bir XML + konsolda Türkçe rapor.
"""
import os, re, sys, json, time, html, argparse, urllib.request, urllib.error, datetime

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import swfdoll, sozluk

KOK      = os.path.dirname(BURASI)
UA       = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
SWF_URL  = "https://ssl.sdcdn.com/cms/dolls/{}.swf"
AVA_URL  = "https://ssl.sdcdn.com/cms/doll_avatars/76/{}.png"

# ---------------------------------------------------------------- kod sözlükleri
# SWF etiket kodları: sayı -> (resmî ad, Türkçe karşılık)
ETIKET = {
  0:  ("End",                  "Dosya sonu işareti"),
  1:  ("ShowFrame",            "Bir kareyi ekrana bas"),
  2:  ("DefineShape",          "Vektör şekil tanımı (en eski sürüm)"),
  4:  ("PlaceObject",          "Sahneye nesne koy (eski biçim)"),
  9:  ("SetBackgroundColor",   "Sahne arka plan rengi"),
  11: ("DefineText",           "Metin tanımı — burada telif yazısı"),
  20: ("DefineBitsLossless",   "Kayıpsız bitmap (bu dosyalarda yok)"),
  21: ("DefineBitsJPEG2",      "JPEG bitmap (bu dosyalarda yok)"),
  22: ("DefineShape2",         "Vektör şekil tanımı, 2. sürüm"),
  24: ("Protect",              "Düzenlemeye karşı koruma bayrağı"),
  26: ("PlaceObject2",         "Sahneye nesne koy — ad, derinlik, konum burada"),
  32: ("DefineShape3",         "Vektör şekil tanımı, saydamlık destekli"),
  36: ("DefineBitsLossless2",  "Kayıpsız bitmap, saydamlıklı (yok)"),
  39: ("DefineSprite",         "Sembol (hareketli parça) tanımı — kıyafetler bunlar"),
  43: ("FrameLabel",           "Kare etiketi"),
  56: ("ExportAssets",         "Dışa aktarılan sembol adları"),
  69: ("FileAttributes",       "Dosya özellikleri (ActionScript sürümü vb.)"),
  70: ("PlaceObject3",         "Sahneye nesne koy, 3. sürüm"),
  73: ("DefineFontAlignZones", "Yazı tipi hizalama bölgeleri"),
  74: ("CSMTextSettings",      "Metin yumuşatma ayarı"),
  75: ("DefineFont3",          "Yazı tipi tanımı"),
  76: ("SymbolClass",          "Sembol ↔ ActionScript sınıfı eşlemesi"),
  82: ("DoABC",                "ActionScript 3 kodu"),
  83: ("DefineShape4",         "Vektör şekil tanımı, en yeni sürüm"),
  86: ("DefineSceneAndFrameLabelData", "Sahne ve kare etiketi verisi"),
  88: ("DefineFontName",       "Yazı tipinin okunur adı"),
}

# Sahnedeki yerleşim adları: Flash'taki ad -> Türkçe
YERLESIM = {
  "doll":      "Karakterin kendisi — çizilmiş gövde, giydirilen taban",
  "item":      "Giyilebilir parça — rafta duran bir kıyafet",
  "hanger":    "Askı grafiği — kıyafetin asılı durduğu çengel",
  "flapItem":  "Baskı kanadı — kâğıt bebek çıktısında kesilip katlanan tırnak",
  "copy_mc":   "Telif yazısı",
  "__id0_":    "Flash'ın otomatik verdiği ad — anlamı yok",
}

ALAN_NE = [
 ("karakter/@id",        "Karakter numarası; hem avatar hem SWF dosyasının adı bu"),
 ("karakter/@ad",        "Karakterin görünen adı"),
 ("kaynak/sayfa",        "Botun okuduğu Stardoll sayfası"),
 ("kaynak/swf",          "Dizayn dosyası — gövde, kıyafet ve askıların tamamı burada"),
 ("kaynak/avatar",       "76 px önizleme PNG'si (tek yayınlanan boyut)"),
 ("sahne/@genislikPx",   "SWF sahnesinin piksel genişliği"),
 ("sahne/@yukseklikPx",  "SWF sahnesinin piksel yüksekliği"),
 ("sahne/@fps",          "Kare hızı (kare/saniye)"),
 ("sahne/@swfSurum",     "SWF biçim sürümü"),
 ("sahne/@bayt",         "İndirilen sıkıştırılmış dosya boyutu"),
 ("sahne/@acilmisBayt",  "Zlib açıldıktan sonraki boyut"),
 ("etiket/@kod",         "SWF etiket numarası — dosyanın içindeki ham kod"),
 ("etiket/@ad",          "O numaranın resmî adı"),
 ("etiket/@adet",        "Dosyada kaç kez geçtiği"),
 ("etiket/@ne",          "O kodun ne işe yaradığı"),
 ("nesne/@derinlik",     "Katman sırası; büyük sayı üstte çizilir"),
 ("nesne/@sembolId",     "Hangi sembolün yerleştirildiği (DefineSprite numarası)"),
 ("nesne/@xPx",          "Sahnedeki yatay konum, piksel (SWF içinde twip; 1 px = 20 twip)"),
 ("nesne/@yPx",          "Sahnedeki dikey konum, piksel"),
 ("govde/@parcaSayisi",  "Gövde sembolünün doğrudan alt parçası (baş, saç, kol gibi katmanlar)"),
 ("kiyafet/@altParca",   "O kıyafetin kaç alt sembolden kurulduğu — kabaca karmaşıklık"),
 ("parca/@ad",           "Tasarımcının Flash'ta verdiği ad; çoğu İsveççe"),
 ("parca/@turkce",       "Adın Türkçeye çevrilmiş hâli"),
 ("parca/@otomatik",     "evet ise adı insan vermedi, Flash üretti (Symbol 12 gibi)"),
]

OTOMATIK = re.compile(
  r"^(symbol|new|mc|instance|tween|element|layer|form|kopia|unnamed|"
  r"\u65b0\u7b26\u53f7|\u65b0\u5efa\u7b26\u53f7)[0-9]*$", re.I)

# ---------------------------------------------------------------- ağ
def indir(url, ua=UA, bayt=False):
    r = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Language": "tr,en;q=0.8"})
    with urllib.request.urlopen(r, timeout=60) as y:
        ham = y.read()
    return ham if bayt else ham.decode("utf-8", "replace")

# ---------------------------------------------------------------- girdi çözümü
def katalog_yukle():
    p = os.path.join(KOK, "veri", "veri.js")
    if not os.path.exists(p):
        return []
    t = open(p, encoding="utf-8").read()
    t = t[t.index("=") + 1:].rstrip().rstrip(";")
    return json.loads(t).get("katalog", [])

def girdiyi_coz(girdi, ua, hepsi=False):
    """-> (kaynak_aciklamasi, [(id, ad_veya_None), ...])"""
    g = girdi.strip()
    if re.fullmatch(r"\d+", g):
        return ("doğrudan numara", [(g, None)])

    if g.startswith("http://") or g.startswith("https://"):
        if "stardoll.com" not in g.split("/")[2]:
            raise SystemExit("Bu bot yalnız stardoll.com adresleriyle çalışır: " + g)
        sayfa = indir(g, ua)
        # sayfadaki her karakter bağlantısı: numara -> ad
        baglar = {}
        for m in re.finditer(r'/[a-z]{2}/dolls/(\d+)/([^"\'<>]+?)\.html', sayfa):
            baglar.setdefault(m.group(1), m.group(2).replace("_", " "))
        # sayfanın KENDİ giydirme uygulamasının yüklediği SWF — bu, sayfanın karakteri
        kendi = [m.group(1) for m in
                 re.finditer(r"cms(?:%5C%2F|\\?/)dolls(?:%5C%2F|\\?/)(\d+)\.swf", sayfa)]
        if kendi and not hepsi:
            # giydirme sayfası: yandaki öneri listesini karakter sayma
            gor, sonuc = set(), []
            for i in kendi:
                if i in gor: continue
                gor.add(i); sonuc.append((i, baglar.get(i)))
            if len(baglar) > len(sonuc):
                print("  not: sayfada %d karakter bağlantısı daha var (yan liste); "
                      "hepsini istersen --hepsi ekle." % (len(baglar) - len(sonuc)))
            return ("sayfa: " + g, sonuc)
        sonuc = [(i, ad) for i, ad in baglar.items()]
        if not sonuc:
            baslik = re.search(r"<title>(.*?)</title>", sayfa, re.S)
            raise SystemExit(
                "Bu sayfada karakter bulunamadı.\n"
                "  adres  : " + g + "\n"
                "  başlık : " + (html.unescape(baslik.group(1).strip()) if baslik else "—") + "\n"
                "  Karakter sayfaları /dolls/<numara>/<ad>.html biçiminde; "
                "kategori sayfaları da olur.")
        return ("sayfa: " + g, sonuc)

    # ada göre katalogdan
    ara = sozluk.sade(g).lower()
    esles = [c for c in katalog_yukle() if ara in sozluk.sade(c["ad"]).lower()]
    if not esles:
        raise SystemExit("Katalogda '%s' adıyla karakter yok. Numara ya da adres de verebilirsin." % g)
    if len(esles) > 12:
        raise SystemExit("'%s' çok genel — %d karakter eşleşti. Daha belirgin yaz." % (g, len(esles)))
    return ("katalog adı: " + g, [(c["id"], c["ad"]) for c in esles])

# ---------------------------------------------------------------- çözümleme
def parca_coz(ad):
    jet, oto = [], True
    for t in re.split(r"[_\-\s]+", ad):
        if not t: continue
        if t.isdigit():
            jet.append("%s (sıra no)" % t); continue
        if OTOMATIK.match(t):
            jet.append("%s (Flash'ın otomatik adı)" % t); continue
        oto = False
        tr = sozluk.cevir(t)
        jet.append("%s = %s" % (t, tr) if tr else "%s (?)" % t)
    return {"ad": ad, "otomatik": oto, "jetonlar": jet,
            "turkce": " + ".join(x.split(" = ")[1] for x in jet if " = " in x)}

def karakteri_coz(did, ad, ua, onbellek, sessiz):
    os.makedirs(onbellek, exist_ok=True)
    yol = os.path.join(onbellek, "%s.swf" % did)
    if not os.path.exists(yol):
        if not sessiz: print("  indiriliyor: %s" % SWF_URL.format(did))
        try:
            open(yol, "wb").write(indir(SWF_URL.format(did), ua, bayt=True))
        except urllib.error.HTTPError as e:
            if os.path.exists(yol): os.remove(yol)
            return {"id": did, "ad": ad, "hata": "SWF indirilemedi: HTTP %s" % e.code}
        time.sleep(0.4)                      # siteyi yormayalım
    elif not sessiz:
        print("  önbellekten: %s.swf" % did)

    try:
        d = swfdoll.analyse(yol, did)
    except Exception as e:
        return {"id": did, "ad": ad, "hata": "SWF çözülemedi: %s: %s" % (type(e).__name__, e)}

    ters = {v: k for k, v in swfdoll.TAGN.items()}
    etiketler = []
    for isim, adet in d["tagCounts"].items():
        kod = ters.get(isim)
        if kod is None:
            m = re.fullmatch(r"Tag(\d+)", isim)
            kod = int(m.group(1)) if m else -1
        resmi, ne = ETIKET.get(kod, (isim, "Bilinmeyen etiket"))
        etiketler.append({"kod": kod, "ad": resmi, "adet": adet, "ne": ne})
    etiketler.sort(key=lambda x: -x["adet"])

    spr = {s["spriteId"]: s for s in d["sprites"]}
    yer = []
    for p in d["rootPlacements"]:
        nm = p.get("name") or ""
        yer.append({"ad": nm or "(adsız)",
                    "ne": YERLESIM.get(nm, "Adsız yerleşim — çoğu arka plan/çerçeve parçası"),
                    "derinlik": p["depth"], "sembolId": p.get("characterId"),
                    "xPx": p.get("xPx"), "yPx": p.get("yPx")})
    govde = next((p for p in d["rootPlacements"] if p.get("name") == "doll"), None)
    gid = govde["characterId"] if govde else None
    kiyafet = [p for p in d["rootPlacements"] if p.get("name") == "item"]
    adlar = sorted({n for sp in d["sprites"] for n in sp.get("childNames", [])})
    parcalar = [parca_coz(n) for n in adlar]
    return {
      "id": did, "ad": ad, "hata": None,
      "sahne": {"genislikPx": d["stagePx"]["width"], "yukseklikPx": d["stagePx"]["height"],
                "fps": d["frameRate"], "swfSurum": d["swfVersion"],
                "bayt": d["bytesCompressed"], "acilmisBayt": d["bytesRaw"],
                "sikistirma": d["compression"]},
      "etiketler": etiketler, "yerlesim": yer,
      "govde": {"sembolId": gid,
                "parcaSayisi": len(spr.get(gid, {}).get("childIds", [])) if gid else 0,
                "xPx": govde["xPx"] if govde else None,
                "yPx": govde["yPx"] if govde else None},
      "sayim": {"kiyafet": len(kiyafet),
                "aski": sum(1 for p in d["rootPlacements"] if p.get("name") == "hanger"),
                "baskiKanadi": sum(1 for p in d["rootPlacements"] if p.get("name") == "flapItem"),
                "vektorSekil": d["shapeCount"], "sembol": d["spriteCount"],
                "kokYerlesim": d["rootPlacementCount"]},
      "kiyafetler": [{"sembolId": p["characterId"], "xPx": p["xPx"], "yPx": p["yPx"],
                      "altParca": len(spr.get(p["characterId"], {}).get("childIds", []))}
                     for p in kiyafet],
      "parcalar": parcalar,
    }

# ---------------------------------------------------------------- XML
def ek(x): return html.escape("" if x is None else str(x), quote=True)

def xml_yaz(kaynak, kayitlar, girdi):
    L = []; A = L.append
    bugun = datetime.date.today().isoformat()
    A('<?xml version="1.0" encoding="UTF-8"?>')
    A('<!-- karakter-bot · %s · girdi: %s -->' % (bugun, ek(girdi)))
    A('<stardollKarakterler girdi="%s" kaynak="%s" cekilis="%s" sayi="%d">'
      % (ek(girdi), ek(kaynak), bugun, len(kayitlar)))
    A('  <kodlar aciklama="Bu belgedeki her öğe ve özniteliğin ne anlama geldiği">')
    for a, n in ALAN_NE:
        A('    <alan yol="%s">%s</alan>' % (ek(a), ek(n)))
    A('  </kodlar>')
    A('  <swfEtiketKodlari aciklama="SWF dosyasının içindeki ham etiket numaraları ve karşılıkları">')
    for kod in sorted(ETIKET):
        resmi, ne = ETIKET[kod]
        A('    <kod sayi="%d" ad="%s">%s</kod>' % (kod, ek(resmi), ek(ne)))
    A('  </swfEtiketKodlari>')

    for k in kayitlar:
        if k.get("hata"):
            A('  <karakter id="%s" ad="%s" durum="hata">' % (ek(k["id"]), ek(k["ad"])))
            A('    <hata>%s</hata>' % ek(k["hata"]))
            A('  </karakter>'); continue
        A('  <karakter id="%s" ad="%s" durum="tamam">' % (ek(k["id"]), ek(k["ad"] or "")))
        A('    <kaynak>')
        A('      <swf>%s</swf>' % ek(SWF_URL.format(k["id"])))
        A('      <avatar>%s</avatar>' % ek(AVA_URL.format(k["id"])))
        A('    </kaynak>')
        s = k["sahne"]
        A('    <sahne genislikPx="%s" yukseklikPx="%s" fps="%s" swfSurum="%s" bayt="%s" '
          'acilmisBayt="%s" sikistirma="%s"/>'
          % (s["genislikPx"], s["yukseklikPx"], s["fps"], s["swfSurum"], s["bayt"],
             s["acilmisBayt"], ek(s["sikistirma"])))
        A('    <etiketler aciklama="dosyada geçen SWF etiketleri, çoktan aza">')
        for e in k["etiketler"]:
            A('      <etiket kod="%s" ad="%s" adet="%s" ne="%s"/>'
              % (e["kod"], ek(e["ad"]), e["adet"], ek(e["ne"])))
        A('    </etiketler>')
        g = k["govde"]
        A('    <govde sembolId="%s" parcaSayisi="%s" xPx="%s" yPx="%s" '
          'ne="Çizilmiş karakterin kendisi"/>' % (g["sembolId"], g["parcaSayisi"], g["xPx"], g["yPx"]))
        y = k["sayim"]
        A('    <sayim kiyafet="%s" aski="%s" baskiKanadi="%s" vektorSekil="%s" sembol="%s" '
          'kokYerlesim="%s"/>' % (y["kiyafet"], y["aski"], y["baskiKanadi"],
                                  y["vektorSekil"], y["sembol"], y["kokYerlesim"]))
        A('    <yerlesim aciklama="sahneye konan her nesne; derinlik = katman sırası">')
        for o in k["yerlesim"]:
            A('      <nesne ad="%s" derinlik="%s" sembolId="%s" xPx="%s" yPx="%s" ne="%s"/>'
              % (ek(o["ad"]), o["derinlik"], o["sembolId"], o["xPx"], o["yPx"], ek(o["ne"])))
        A('    </yerlesim>')
        if k["kiyafetler"]:
            A('    <kiyafetler sayi="%d">' % len(k["kiyafetler"]))
            for it in k["kiyafetler"]:
                A('      <kiyafet sembolId="%s" xPx="%s" yPx="%s" altParca="%s"/>'
                  % (it["sembolId"], it["xPx"], it["yPx"], it["altParca"]))
            A('    </kiyafetler>')
        anl = [p for p in k["parcalar"] if not p["otomatik"]]
        A('    <parcalar toplam="%d" anlamli="%d" dil="sv">' % (len(k["parcalar"]), len(anl)))
        for p in k["parcalar"]:
            A('      <parca ad="%s" turkce="%s" otomatik="%s">%s</parca>'
              % (ek(p["ad"]), ek(p["turkce"]), "evet" if p["otomatik"] else "hayir",
                 ek(" | ".join(p["jetonlar"]))))
        A('    </parcalar>')
        A('  </karakter>')
    A('</stardollKarakterler>')
    return "\n".join(L)

# ---------------------------------------------------------------- rapor
def rapor(k):
    if k.get("hata"):
        print("  ! %s (%s): %s" % (k["ad"] or "?", k["id"], k["hata"])); return
    s, y, g = k["sahne"], k["sayim"], k["govde"]
    print("\n── %s  (id %s)" % (k["ad"] or "adı sayfada yok", k["id"]))
    print("   sahne    : %g × %g px, %g kare/sn, SWF sürüm %s, %s → %s bayt"
          % (s["genislikPx"], s["yukseklikPx"], s["fps"], s["swfSurum"], s["bayt"], s["acilmisBayt"]))
    print("   gövde    : sembol #%s, %d alt parça, konum x %s / y %s"
          % (g["sembolId"], g["parcaSayisi"], g["xPx"], g["yPx"]))
    print("   sayım    : %d kıyafet · %d askı · %d baskı kanadı · %d vektör şekil · %d sembol"
          % (y["kiyafet"], y["aski"], y["baskiKanadi"], y["vektorSekil"], y["sembol"]))
    print("   en çok geçen kodlar:")
    for e in k["etiketler"][:5]:
        print("      %-4s %-16s ×%-5s %s" % (e["kod"], e["ad"], e["adet"], e["ne"]))
    anl = [p for p in k["parcalar"] if not p["otomatik"]]
    print("   parça adı: %d tanesi insan eliyle adlandırılmış, %d tanesi otomatik"
          % (len(anl), len(k["parcalar"]) - len(anl)))
    for p in anl[:6]:
        print("      %-26s %s" % (p["ad"], p["turkce"] or "—"))
    if len(anl) > 6:
        print("      … %d tane daha (XML'de hepsi var)" % (len(anl) - 6))

# ---------------------------------------------------------------- ana
def main():
    ap = argparse.ArgumentParser(add_help=True, description="Stardoll karakterini açıklamalı XML'e çevirir.")
    ap.add_argument("girdi", help="Stardoll adresi, karakter numarası ya da adı")
    ap.add_argument("-o", "--cikti", help="XML dosyası (varsayılan: karakter-<girdi>.xml)")
    ap.add_argument("--onbellek", default=os.path.join(KOK, "onbellek-swf"), help="SWF önbellek klasörü")
    ap.add_argument("--ua", default=UA, help="kullanıcı-ajanı")
    ap.add_argument("--hepsi", action="store_true",
                    help="giydirme sayfasında yan listedeki karakterleri de çöz")
    ap.add_argument("--sessiz", action="store_true", help="yalnız dosyayı yaz, rapor basma")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    kaynak, hedefler = girdiyi_coz(a.girdi, a.ua, a.hepsi)
    if not a.sessiz:
        print("girdi çözüldü → %s\n%d karakter bulundu: %s"
              % (kaynak, len(hedefler), ", ".join(i for i, _ in hedefler)))

    kayitlar = [karakteri_coz(i, ad, a.ua, a.onbellek, a.sessiz) for i, ad in hedefler]
    if not a.sessiz:
        for k in kayitlar: rapor(k)

    cikti = a.cikti or os.path.join(
        KOK, "karakter-%s.xml" % re.sub(r"[^A-Za-z0-9_-]+", "-", a.girdi).strip("-")[:40])
    open(cikti, "w", encoding="utf-8", newline="\n").write(xml_yaz(kaynak, kayitlar, a.girdi))
    iyi = sum(1 for k in kayitlar if not k.get("hata"))
    print("\nyazıldı: %s  (%d/%d karakter, %d bayt)"
          % (cikti, iyi, len(kayitlar), os.path.getsize(cikti)))

if __name__ == "__main__":
    main()
