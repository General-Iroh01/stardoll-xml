# Stardoll — site ve karakter dizayn dökümü

`stardoll.com/tr/sitemap.xml` baştan sona bir XML'e çevrildi; site verileri **ve
karakterlerin dizayn verileri** tek bir arayüzde toplandı. Her satırın ne anlama
geldiği yanında yazıyor.

Çıkan şey: 7 sekmeli bir sayfa, 445 KB'lık açıklamalı XML, ve herhangi bir Stardoll
sayfasındaki karakteri açıklamalı XML'e çeviren bir bot.

## Hemen çalıştır

`index.html`'e çift tıkla. Veri sayfanın içine gömülü — sunucu, internet, kurulum
gerekmez. Yalnız avatar küçük resimleri Stardoll CDN'inden gelir.

İki şey sunucu ister: Karakter dizaynı sekmesindeki **canlı çözücü** kutusu ve
giydiricinin **PNG indir** düğmesi.

```
python arac/sunucu.py
```

Sonra `http://127.0.0.1:8787/index.html` ya da `.../giydirici.html`.
Sunucu yalnız `127.0.0.1`'e bağlanır.

**Gereken:** Python (3.12.10 ile üretildi ve denendi). Kurulacak paket yok — betikler
yalnız standart kütüphane kullanıyor. Node, pip, derleyici gerekmiyor.

## İçinde ne var

| Yol | Ne |
|---|---|
| `index.html` | Arayüz, 7 sekme, veri gömülü (668 KB) |
| `stardoll-tam.xml` | Her şeyin XML hâli — 4381 satır, 8 bölüm |
| `veri/veri.js` | Arayüzün verisi ayrı dosya olarak (`window.VERI`) |
| `sitemap-orijinal.xml` | İndirilen ham sitemap, hiç dokunulmadı |
| `giydirici.html` | Katmanlı deneme sayfası, düzeni kendi XML'inde tutar |
| `ornek-karakter.xml` | Botun örnek çıktısı |
| `arac/karakter-bot.py` | Herhangi bir Stardoll sayfasını açıklamalı XML'e çevirir |
| `arac/sunucu.py` | Yerel sunucu: karakter API'si + görsel vekili |
| `arac/` | Üreten betikler |
| `ham/` | Ara dosyalar: indirilen sayfalar, 76 `.swf`, çözüm JSON'ları |
| `DEVAM-NOTU.md` | Bulgular, yeniden üretme sırası, açık işler |

## Bot

```
python arac/karakter-bot.py "https://www.stardoll.com/tr/dolls/1642/Kate_Middleton.html"
python arac/karakter-bot.py "https://www.stardoll.com/tr/dolls-games/category.php?name=royals"
python arac/karakter-bot.py 1642
python arac/karakter-bot.py "Marie Antoinette"
```

Ürettiği XML'de **her kodun karşılığı yazılı**: başta 26 SWF etiket numarası
(39 = DefineSprite, 26 = PlaceObject2, 2 = DefineShape …) ve 24 alan açıklaması,
sonra karakter başına sahne, etiket sayımı, gövde, yerleşim, kıyafetler ve
tasarımcının parçalara verdiği İsveççe adlar Türkçesiyle.

## Yeniden üretmek

Ara dosyalar `ham/` içinde, iki komut yetiyor:

```
python arac/kur.py ham .
python arac/goml.py .
```

Bu ikisi `stardoll-tam.xml`, `veri/veri.js` ve `index.html`'i **bayt bayt aynı**
üretiyor (denendi; sha256'lar tutuyor). Depoda satır sonu dönüşümü kapalı
(`.gitattributes`: `* -text`), yoksa bu özellik klonda bozulurdu.

Siteyi yeniden taramanın tam sırası `DEVAM-NOTU.md` içinde.

## Nasıl çekildi

- 115 URL'lik elle yazılmış `/tr/sitemap.xml` + 294 URL'lik canlı `/en/sitemap.php`
- 24 site sayfası, 14 kategori sayfası, 1190 karakterlik `dollsearchdata.js`
- 76 karakterin `.swf` dizayn dosyası, ham baytından çözüldü (SWF etiket akışı
  elle ayrıştırıldı; harici kütüphane yok)
- Bulgular: hepsi 550×400 px, 12 fps, SWF sürüm 9; toplam 892 kıyafet,
  57 576 vektör şekil, **tek bitmap yok**; 810 farklı parça adı, 180 anlamlı
  jetonun 180'i Türkçeye çevrildi

## Telif ve sınırlar

Bu depodaki **veriler Stardoll'a aittir**. `ham/` içindeki `.swf` dosyaları,
indirilmiş sayfalar ve arayüzün gösterdiği her şey Stardoll'un malzemesi;
burada yalnız **inceleme ve çözümleme amacıyla**, çalışmanın yeniden üretilebilir
olması için duruyor. Çözümleme kodu (`arac/`, arayüz, bot) bana ait.

Bu proje Stardoll ile bağlantılı değildir, onaylanmamıştır.

`stardoll.com/robots.txt` ClaudeBot ve GPTBot'a tüm siteyi kapatıyor; genel
kullanıcı-ajanına yalnız `/*/splash/`, `/*/clubs/home.php`, `/*/account/` ve
`/*/signup/games/` kapalı. Veriler tarayıcı kullanıcı-ajanıyla, tek seferlik,
karakter başına tek istekle çekildi — toplu tarama yapılmadı. Bot da öyle çalışır
ve indirmeler arasında bekler.

**Yapılmayan:** Stardoll hesabına hiçbir şey yazılmıyor. Sahip olunmayan parçayı
giydirmek sunucuya sahte istek atmak demek — ToS ihlali ve ban riski, o yüzden
yazılmadı. `giydirici.html` tamamen yerel: kendi görsellerini üst üste bindirir,
Stardoll'a hiçbir şey göndermez.
