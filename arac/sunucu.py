# -*- coding: utf-8 -*-
"""
Yerel sunucu — iki iş yapar:

  1. /api/karakter?girdi=<adres|numara|ad>
     karakter-bot'u çalıştırır, sonucu arayüzün beklediği JSON biçiminde döndürür.
  2. /api/resim?url=<stardoll görseli>
     Yalnız Stardoll adreslerini geçirir. Tarayıcı CDN görselini doğrudan tuvale
     alırsa tuval "kirlenir" ve PNG dışa aktarılamaz; vekilden gelince aktarılır.

Kullanım:
    python arac/sunucu.py            # http://127.0.0.1:8787
    python arac/sunucu.py --port 9000

Yalnız 127.0.0.1'e bağlanır, dışarı açılmaz. Vekil yalnız ssl.sdcdn.com ve
www.stardoll.com adreslerine izin verir — açık vekil değildir.
"""
import os, re, sys, json, argparse, importlib.util, urllib.parse, urllib.request, urllib.error
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BURASI = os.path.dirname(os.path.abspath(__file__))
KOK    = os.path.dirname(BURASI)
sys.path.insert(0, BURASI)

_spec = importlib.util.spec_from_file_location("karakterbot", os.path.join(BURASI, "karakter-bot.py"))
bot = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(bot)

IZINLI_HOST = {"ssl.sdcdn.com", "www.stardoll.com"}
ONBELLEK    = os.path.join(KOK, "onbellek-swf")

def arayuz_bicimi(k):
    """karakter-bot kaydını index.html'in beklediği biçime çevirir."""
    if k.get("hata"):
        return {"id": k["id"], "ad": k.get("ad") or k["id"], "hata": k["hata"]}
    s, g, y = k["sahne"], k["govde"], k["sayim"]
    anl = [p for p in k["parcalar"] if not p["otomatik"]]
    yerad = {}
    for o in k["yerlesim"]:
        yerad[o["ad"]] = yerad.get(o["ad"], 0) + 1
    return {
      "id": k["id"], "ad": k.get("ad") or ("Karakter " + k["id"]), "slug": "",
      "loc": "https://www.stardoll.com/tr/dolls/%s/" % k["id"],
      "trLoc": "https://www.stardoll.com/tr/dolls/%s/" % k["id"],
      "kategoriler": k.get("kategoriler", []),
      "avatar": bot.AVA_URL.format(k["id"]),
      "swf": bot.SWF_URL.format(k["id"]),
      "dizayn": {
        "swfBayt": s["bayt"], "acilmisBayt": s["acilmisBayt"], "swfSurum": s["swfSurum"],
        "sahneGenislikPx": s["genislikPx"], "sahneYukseklikPx": s["yukseklikPx"], "fps": s["fps"],
        "kiyafetSayisi": y["kiyafet"], "askiSayisi": y["aski"], "baskiKanadiSayisi": y["baskiKanadi"],
        "sekilSayisi": y["vektorSekil"], "spriteSayisi": y["sembol"], "kokYerlesim": y["kokYerlesim"],
        "govdeSpriteId": g["sembolId"], "govdeParcaSayisi": g["parcaSayisi"],
        "govdeKonum": {"x": g["xPx"], "y": g["yPx"]},
        "parcaAdiSayisi": len(k["parcalar"]), "anlamliParcaAdi": len(anl),
        "kiyafetler": [{"cid": it["sembolId"], "x": it["xPx"], "y": it["yPx"], "sub": it["altParca"]}
                       for it in k["kiyafetler"]],
        "parcalar": k["parcalar"],
        "yerlesimAdlari": yerad,
      }}

class Eller(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=KOK, **kw)

    def log_message(self, bicim, *arg):
        if self.path.startswith("/api/"):
            sys.stderr.write("  %s\n" % (bicim % arg))

    def _json(self, nesne, kod=200):
        g = json.dumps(nesne, ensure_ascii=False).encode("utf-8")
        self.send_response(kod)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(g)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(g)

    def do_GET(self):
        p = urllib.parse.urlparse(self.path)
        if p.path == "/api/karakter":  return self.api_karakter(p)
        if p.path == "/api/resim":     return self.api_resim(p)
        return super().do_GET()

    # ---------------------------------------------------------- karakter
    def api_karakter(self, p):
        q = urllib.parse.parse_qs(p.query)
        girdi = (q.get("girdi") or [""])[0].strip()
        hepsi = (q.get("hepsi") or ["0"])[0] in ("1", "true", "evet")
        if not girdi:
            return self._json({"ok": False, "hata": "girdi boş"}, 400)
        try:
            kaynak, hedefler = bot.girdiyi_coz(girdi, bot.UA, hepsi)
        except SystemExit as e:
            return self._json({"ok": False, "hata": str(e)}, 400)
        except Exception as e:
            return self._json({"ok": False, "hata": "%s: %s" % (type(e).__name__, e)}, 502)
        if len(hedefler) > 40:
            return self._json({"ok": False, "hata":
                "Bu sayfada %d karakter var; tek seferde en çok 40 çözülüyor. "
                "Daha dar bir sayfa ver ya da komut satırından karakter-bot.py kullan."
                % len(hedefler)}, 400)
        kayit = [bot.karakteri_coz(i, ad, bot.UA, ONBELLEK, True) for i, ad in hedefler]
        return self._json({"ok": True, "kaynak": kaynak,
                           "karakterler": [arayuz_bicimi(k) for k in kayit]})

    # ---------------------------------------------------------- resim vekili
    def api_resim(self, p):
        q = urllib.parse.parse_qs(p.query)
        url = (q.get("url") or [""])[0]
        try:
            u = urllib.parse.urlparse(url)
        except Exception:
            return self._json({"ok": False, "hata": "adres okunamadı"}, 400)
        if u.scheme != "https" or u.hostname not in IZINLI_HOST:
            return self._json({"ok": False,
                "hata": "Yalnız https://ssl.sdcdn.com ve https://www.stardoll.com geçer. "
                        "Kendi dosyaların için sayfaya sürükle-bırak yap."}, 403)
        try:
            istek = urllib.request.Request(url, headers={"User-Agent": bot.UA})
            with urllib.request.urlopen(istek, timeout=45) as y:
                tur = y.headers.get("Content-Type", "application/octet-stream")
                ham = y.read()
        except urllib.error.HTTPError as e:
            return self._json({"ok": False, "hata": "kaynak HTTP %s" % e.code}, e.code)
        except Exception as e:
            return self._json({"ok": False, "hata": "%s: %s" % (type(e).__name__, e)}, 502)
        if not tur.startswith("image/"):
            return self._json({"ok": False, "hata": "görsel değil: " + tur}, 415)
        self.send_response(200)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(ham)))
        self.send_header("Cache-Control", "max-age=3600")
        self.end_headers()
        self.wfile.write(ham)

def main():
    ap = argparse.ArgumentParser(description="Stardoll dökümü için yerel sunucu.")
    ap.add_argument("--port", type=int, default=8787)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(ONBELLEK, exist_ok=True)
    s = ThreadingHTTPServer(("127.0.0.1", a.port), Eller)
    print("Sunucu açık — yalnız bu bilgisayardan erişilir.\n")
    print("  döküm      : http://127.0.0.1:%d/index.html" % a.port)
    print("  giydirici  : http://127.0.0.1:%d/giydirici.html" % a.port)
    print("  karakter   : http://127.0.0.1:%d/api/karakter?girdi=1642" % a.port)
    print("\nDurdurmak için Ctrl+C.\n")
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        print("\nkapatıldı.")

if __name__ == "__main__":
    main()
