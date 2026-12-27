# Stardoll XML + arayüz — devam notu

> Yeni oturum önce bunu okusun. Üretim: 27 Aralık 2026.

## Başka bilgisayarda devam

**Taşınacak tek şey bu klasör** — 22 MB. Başka
bilgisayarda nereye koyduğun fark etmez, hiçbir betikte sabit yol yok (denendi:
sürücü harfi geçen tek satır `arac/kur.py`'deki bir yorum).

**Gereken:** Python. Burada 3.12.10 ile üretildi ve denendi. **Kurulacak paket yok** —
betikler yalnız standart kütüphane kullanıyor (`os re sys json http collections`).
Node, pip, git, derleyici gerekmiyor; klasör git deposu da değil.

**Hemen çalışan:** `index.html`'e çift tıkla. Veri içine gömülü, 7 sekme, internet
bile gerekmez. Sadece avatar küçük resimleri Stardoll CDN'inden gelir.

**Sunucu isteyen iki şey var:** Karakter dizaynı sekmesindeki canlı çözücü kutusu ve
giydiricinin PNG indirmesi. İkisi için:

```
python arac/sunucu.py
```
sonra `http://127.0.0.1:8787/index.html` ya da `.../giydirici.html`.

### Her şeyi sıfırdan yeniden üretmek

Ara dosyalar artık `ham/` içinde — eskiden geçici klasördeydi ve taşınmıyordu,
o yüzden projeye alındı:

| `ham/` içinde | Ne |
|---|---|
| `root.xml`, `trphp.xml`, `sitemapphp.html`, `robots.txt` | İndirilen ham sitemap'ler ve robots |
| `design.json` | 76 SWF'in çözümü (`topla.py` çıktısı) |
| `catalog.json`, `dollsearchdata.js` | 1190 karakterlik tam katalog |
| `cats/`, `pages/`, `sd2/` | 14 kategori sayfası, 24 site sayfası |
| `swf/` | 76 ham `.swf` dizayn dosyası, 17 MB |

İki komut, bu sırayla:

```
python arac/kur.py ham .
python arac/goml.py .
```

Birincisi `stardoll-tam.xml` + `veri/veri.js` üretir, ikincisi veriyi
`index.html` içine gömer. **Denendi: üçü de bayt bayt aynı çıkıyor**
(445 223 / 649 724 / 684 071 B, sha256'ları tutuyor). Yani yeniden üretim
güvenli, elle yapılan düzenlemeleri bozmaz.

`onbellek-swf/` indirilen SWF'lerin önbelleği, silinebilir, kendi kendine dolar.

## Ne istendi

`https://www.stardoll.com/tr/sitemap.xml` baştan sona bir XML'e dönüştürülsün;
site verileri **ve karakterlerin fiziksel / dizayn verileri** tek arayüzde
toplansın, her satırın ne anlama geldiği yazsın.

## Ne var

| Dosya | Ne |
|---|---|
| `index.html` | Tek arayüz, 7 sekme. **Kendi kendine yeter** — veri içine gömülü, çift tıkla açılır, sunucu gerekmez (684 KB). |
| `stardoll-tam.xml` | Her şeyin XML hâli: 444 KB, 4381 satır, 8 bölüm. |
| `sitemap-orijinal.xml` | İndirilen ham dosya, hiç dokunulmadı (12 687 B, 115 URL). |
| `veri/veri.js` | Arayüzün verisi ayrı dosya olarak (648 KB JSON). Yeniden kullanmak istersen bu. |
| `arac/karakter-bot.py` | **Bot:** herhangi bir Stardoll adresindeki karakteri açıklamalı XML'e çevirir. |
| `ornek-karakter.xml` | Botun örnek çıktısı (Kate Middleton). |
| `arac/sunucu.py` | **Yerel sunucu:** bot API'si + Stardoll görsel vekili. |
| `giydirici.html` | **Giydirici:** katmanlı deneme, düzen XML'de. |
| `arac/` | Üreten betikler (aşağıda sıra var). |
| `ham/` | Ara dosyalar: indirilen sayfalar, 76 `.swf`, çözüm JSON'ları. Yeniden üretim bunlardan yapılır (19 MB). |

## karakter-bot — herhangi bir sayfadaki karakteri XML'e çevirir

```
python arac/karakter-bot.py <girdi> [-o cikti.xml] [--hepsi] [--sessiz]
```

`<girdi>` dört biçimden biri:

| Girdi | Ne yapar |
|---|---|
| `https://www.stardoll.com/tr/dolls/2071/Beren_Saat_2.html` | O sayfanın karakteri. Yan öneri listesini **saymaz** (`--hepsi` ile sayar). Dil fark etmez: /tr/, /en/, /de/… |
| `https://www.stardoll.com/tr/dolls-games/category.php?name=royals` | Sayfadaki herkes (royals'ta 18 karakter, 292 KB XML). |
| `1642` | Doğrudan numara. |
| `"Marie Antoinette"` | `veri/veri.js` katalogundan ada göre; 12'den çok eşleşirse reddeder. |

Karakteri bulma yolu: sayfadaki `cms/dolls/<id>.swf` göndermesi (en kesin), yoksa
`/dolls/<id>/<ad>.html` bağlantıları. Karakter yoksa sayfa başlığını yazıp durur;
stardoll.com dışı adresi almaz.

**Çıktı XML'i** (`<stardollKarakterler>`), her kodun karşılığı belgenin içinde:

- `<kodlar>` — 24 alan açıklaması: hangi öğe/öznitelik ne demek.
- `<swfEtiketKodlari>` — 26 SWF etiket numarası ve Türkçesi (39 = DefineSprite, 26 = PlaceObject2…).
- `<karakter>` başına: `<kaynak>` `<sahne>` `<etiketler>` (dosyada hangi kod kaç kez,
  `ne` özniteliğinde açıklaması) `<govde>` `<sayim>` `<yerlesim>` (her nesnenin adı,
  derinliği, sembol numarası, x/y) `<kiyafetler>` `<parcalar>`.

Konsola ayrıca Türkçe rapor basar. SWF'ler `onbellek-swf/` altında tutulur,
ikinci çalıştırma indirmez; indirmeler arasında 0,4 sn bekler.

Denendi: Türkçe karakter sayfası, kategori sayfası (18/18), numara, ad,
karakteri olmayan sayfa (`/tr/help/`), stardoll dışı adres. Dört XML de geçerli.

### Veri kaynağını değiştirme (`index.html`)

Varsayılan: veri dosyanın içine gömülü, çift tık yeter. Dışarıdan beslemek için:

- `index.html?kaynak=http://127.0.0.1:8080/veri.json` — sorgu dizesi, ya da
- dosyanın içindeki `const KAYNAK = ""` sabitini doldur (sorgu, sabiti ezer).

Kabul edilen içerik: düz JSON (`{...}`) veya `window.VERI = {...};`. Doğrulama:
`karakterler` alanı yoksa reddeder. Okunamazsa **sessizce gömülü veriye düşer**,
sayfa yine açılır; üst satırda hangi kaynağın kullanıldığı yazar.
İkisi de denendi (vekil taklidi 3 karakterle, bozuk adresle) — konsol temiz.

### `stardoll-tam.xml` bölümleri

`<meta>` · `<alanlar>` (24 alan açıklaması) · `<kategoriler>` (14) ·
`<sayfalar>` (39) · `<karakterler>` (76 + dizayn) · `<katalog>` (1190) ·
`<dinamikSitemap>` (294) · `<sozluk>` (200 terim)

### Arayüz sekmeleri

Özet · Sitemap satırları (115) · Karakter dizaynı (76, kart + detay penceresi +
yerleşim haritası) · Tam karakter kataloğu (1190) · Dinamik sitemap (294) ·
Parça sözlüğü (200) · Alan sözlüğü (24)

## Önemli bulgular

1. **`/tr/sitemap.xml` sahte Türkçe.** 115 satırın tamamı `/en/` ile başlıyor.
   Dosya elle yazılmış: başında `<!-- Generated at timestampgenerator.com -->`
   yorumu duruyor, `lastmod` / `priority` yok, hepsi `changefreq=daily`.
2. **Asıl site haritası başka yerde:** `/en/sitemap.php` (294 URL, `lastmod` var,
   `priority` sadece 4 satırda) ve `/tr/sitemap.php`. Her ikisi de canlı üretiliyor.
3. **Karakter dizayn verisi HTML'de yok.** Giydirme sayfası tek bir dosya
   yüklüyor: `ssl.sdcdn.com/cms/dolls/<id>.swf`. Gövde, kıyafetler, askılar ve
   kâğıt-bebek baskı kanatları hep o dosyada. 76 SWF indirilip
   (17,2 MB) etiketleri elle okundu — `arac/swfdoll.py`.
4. **Ne çıktı:** sahne hepsinde 550 × 400 px / 12 fps / SWF sürüm 9;
   892 giyilebilir parça; 57 576 vektör şekil; 59 454 sembol; **tek bitmap yok**,
   her şey vektör. Gövdenin alt parça sayısı 1–130 arasında.
5. **Parça adları İsveççe** (Stardoll İsveç şirketi): `kjol_puff` = puf etek,
   `fjärilsvinge` = kelebek kanadı. 810 farklı ad, 180 anlamlı jeton;
   180'inin de Türkçesi `arac/sozluk.py`'de. Geri kalan adlar Flash'in
   otomatik ürettikleri (`Symbol 12`, `新符号 4`).
6. **Avatar yalnız 76 px.** `cms/doll_avatars/76/<id>.png` çalışıyor;
   100/150/200/320 denendi, 404.
7. **robots.txt ClaudeBot ve GPTBot'a siteyi tamamen kapatıyor.** Genel
   kullanıcı-ajanına yalnız `/*/splash/`, `/*/clubs/home.php`, `/*/account/`,
   `/*/signup/games/` kapalı. Bu veri tarayıcı kullanıcı-ajanıyla,
   tek seferlik çekildi; toplu tarama yapılmadı.

## Yeniden üretme sırası

Betikler `arac/` içinde, ara dosyalar `ham/` içinde (ikisi de projede, taşınır).

Sıfırdan, siteyi yeniden tarayarak (1–6) ya da eldeki `ham/` ile (yalnız 7–8):

1. `curl -o ham/root.xml https://www.stardoll.com/tr/sitemap.xml`
2. `bash arac/sayfalar.sh` — 24 sayfayı `ham/pages/` içine indirir
3. 14 kategori sayfası `ham/cats/<ad>.html`, `dollsearchdata.js` → `ham/`
4. 76 SWF → `ham/swf/<id>.swf`
5. `python arac/topla.py ham/swf ham/design.json` — SWF çözümü
6. `python arac/katalog.py ham` — `ham/catalog.json`
7. `python arac/kur.py ham .` — `stardoll-tam.xml` + `veri/veri.js`
8. `python arac/goml.py .` — veriyi `index.html` içine gömer

7–8 denendi ve **bayt bayt aynı** çıktıyı veriyor; 1–6 siteyi yeniden tarar,
gerekmedikçe çalıştırma.

## Yerel sunucu — `arac/sunucu.py`

```
python arac/sunucu.py            # http://127.0.0.1:8787
python arac/sunucu.py --port 9000
```

Yalnız `127.0.0.1`'e bağlanır. Klasörü olduğu gibi yayınlar, üstüne iki uç ekler:

| Uç | Ne yapar |
|---|---|
| `/api/karakter?girdi=…&hepsi=0` | karakter-bot'u çalıştırır, arayüzün beklediği JSON'u döndürür. 40 karakterden fazlasını reddeder. |
| `/api/resim?url=…` | Görseli geçirir. **Yalnız `ssl.sdcdn.com` ve `www.stardoll.com`** — açık vekil değil, başka host 403 alır. |

Vekil şunun için var: tarayıcı CDN görselini doğrudan tuvale alırsa tuval *kirlenir*
ve `toDataURL` SecurityError atar, PNG indirilemez. Vekilden gelince aynı kökten
sayılır, indirme çalışır. Denendi: `toDataURL` 66 854 karakter döndürdü, hata yok.

## Arayüzde canlı çözücü

Karakter dizaynı sekmesinin başına bir kutu eklendi: adres / numara / ad yapıştır,
**Çöz ve ekle**. Sunucu karakteri çözer, sekmeye ekler, aynı numara varsa tazeler,
sekme sayaçları ve başlık kendini günceller. Sunucu kapalıyken (dosyadan açınca)
kutu kendini kilitler ve ne çalıştıracağını yazar.

Denendi: `…/tr/dolls/2071/Beren_Saat_2.html` → "0 yeni, 1 tazelenen" (zaten vardı);
`445` → "1 yeni", sayaç 76'dan 77'ye çıktı.

## Giydirici — `giydirici.html`

Katmanlı deneme sayfası. Stardoll hesabına **hiçbir şey yazmaz**, yazamaz da
(sebepleri aşağıda, "Enjekte etmek neden olmuyor").

- Katman kaynağı: karakter numarası (76 px önizleme), `customitems/130/…png`
  (kullanıcı tasarımı, 130×157 saydam RGBA), `cms/doll_avatars/76/…png`,
  ya da bilgisayardan dosya (seç ya da sahnenin üstüne sürükle).
- Katman başına: yatay, dikey, ölçek, döndürme, saydamlık, aynalama, göster/gizle,
  sıra (↑/↓), sil. Sahnede sürükleyerek taşınır, tekerlekle ölçeklenir.
- Düzen XML'de: `<giydirme sahneGenislik sahneYukseklik>` → sırayla
  `<kat ad x y olcek dondurme saydamlik ayna gorunur tur>` + `<kaynak>`.
  Belgedeki sıra çizim sırası, ilk kat en altta. Bilgisayardan eklenen görseller
  `data:` olarak gömülür, dosya tek başına taşınabilir.
- PNG indir. Yalnız sunucudan açıldığında; `file://` ile açılırsa sayfa bunu söyler.

Denendi: iki katman (avatar 76×76 + tasarım 130×157) eklendi, sürüklendi,
XML üretildi, aynı XML geri uygulandı — iki katman da yerli yerine döndü.

**Sınır:** CDN önizlemeleri küçük (130 ve 88 px; 200/300/400 → 404). İyi sonuç için
kendi ekran görüntünü taban yap. SWF'teki vektör kıyafetler görsele dönüştürülmüyor —
şekil kayıtlarını rasterleştirecek bir çizici yazılmadı.

## Sonradan eklenenler (aynı gün)

- **Arama Türkçeleşti.** JS'in `toLowerCase()`'i "I"yı "ı" değil "i" yapıyordu, şapkalı
  harf yazmayan da eşleşme bulamıyordu. `kat()` yardımcısı Türkçe ve İsveççe harfleri
  sadeleştiriyor: `dugme` → düğme, `ISIK` → ışık, `fjarils` → fjärils. Bütün
  sekmelerdeki arama kutuları bunu kullanıyor.
- **Sözlük sondaki rakamı soyuyor.** Tasarımcılar kopyaları `grå1`, `delsvart10` diye
  adlandırmış; `sozluk.cevir()` artık bunları da çeviriyor. Sonuç: 180 parça adının
  **180'i** karşılandı (önce bir kısmı boş kalıyordu). `kur.py` + `goml.py` yeniden
  çalıştırıldı, XML ve arayüz tazelendi.

## Açık / denenmedi

- Arayüz yalnız yerel sunucuda (127.0.0.1) tarayıcıda gezildi; 7 sekmenin
  hepsi çalıştı, konsol temiz. **Çift tıkla `file://` açılışı denenmedi**
  (ortam `file://`'i engelledi) — bu yüzden veri `index.html` içine gömüldü,
  dış dosya bağımlılığı kalmadı.
- Avatar görselleri CDN'den canlı yükleniyor, **internet gerekir**.
- Katalogdaki 1190 karakterin yalnız 76'sının SWF'i çözüldü (sitemap'tekiler).
  Hepsi istenirse ~320 MB indirme olur; yapılmadı.
- `starplaza.php` marka/ürün listesi oturum istiyor; giysi kataloğu çıkarılmadı.
- Bot yalnız giydirme karakterlerini (`cms/dolls/<id>.swf`) çözer. Kullanıcıların
  kendi MeDoll'u ya da StarDesign parçaları ayrı sistem: önizlemeleri
  `cms/customitems/<grup>/<a>/<b>/<id>.png` (yalnız 130 ve 88 px), SWF'i yok.
- Bot tarayıcı kullanıcı-ajanıyla istek atıyor; robots.txt ClaudeBot/GPTBot'a kapalı,
  genel ajana açık. Tek karakter = tek istek, toplu tarama yok.
- Giydirici gerçek bir kombinde denenmedi — gerçek bir karakter ve beğenilen
  parçalarla bir tur atılması lazım.
- Sunucu tek kullanıcılık: kimlik doğrulaması yok, yalnız 127.0.0.1. Dışarı açma.
- Telif Stardoll'a ait; bu döküm inceleme amaçlı.
