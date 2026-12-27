# -*- coding: utf-8 -*-
"""Stardoll SWF parça adlarındaki İsveççe morfemler -> Türkçe."""
SOZLUK = {
 # --- renk ---
 "svart":"siyah","vit":"beyaz","vitmonstersymbol":"beyaz desen sembolü","rosa":"pembe","lila":"mor",
 "gra":"gri","bla":"mavi","gron":"yeşil","rod":"kırmızı","brun":"kahverengi","beige":"bej",
 "guld":"altın","silver":"gümüş","svartbrun":"siyah-kahve","mork":"koyu","morker":"karanlık",
 "ljus":"açık renk / ışık","ljusare":"daha açık","morkrod":"koyu kırmızı","svartaktig":"siyahımsı",
 "jeansbla":"kot mavisi","purple":"mor","yellow":"sarı","farg":"renk","delsvart":"parçası siyah",
 "beiget":"bej olan",
 # --- vücut ---
 "arm":"kol","huvud":"baş","head":"baş","body":"gövde","kropp":"gövde","bringa":"göğüs / ön",
 "axel":"omuz","axelband":"omuz askısı","axelnit":"omuz zımbası","shoulderpad":"omuz vatkası",
 # --- konum / yapı ---
 "sida":"yan","sidan":"yan","sido":"yan","front":"ön","over":"üst","ovre":"üst","overdel":"üst parça",
 "under":"alt","undre":"alt","halv":"yarım","halva":"yarım","del":"parça","delar":"parçalar",
 "detaljer":"detaylar","bit":"parça","mellan":"orta / ara","mindre":"daha küçük","enklare":"daha sade",
 "rad":"sıra","rot":"kök","fran":"-den","mjuk":"yumuşak","rak":"düz","vagrat":"yatay",
 # --- giysi ---
 "kjol":"etek","klanning":"elbise","byxor":"pantolon","jeans":"kot","blazer":"blazer ceket",
 "blazerdel":"blazer parçası","skinnjacka":"deri ceket","ljusskinnjackav":"açık renk deri ceket",
 "bustier":"büstiyer","vaska":"çanta","balte":"kemer","nitbalte":"zımbalı kemer",
 "balteshal":"kemer deliği","halla":"kemer köprüsü","jeansblahalla":"kot mavisi kemer köprüsü",
 "ficka":"cep","volang":"fırfır","volangdel":"fırfır parçası","puff":"puf / kabarık",
 "palspuff":"kürk puf","spets":"dantel","spetsblad":"dantel yaprağı","spetsarm":"dantel kol",
 "beigespetsarm":"bej dantel kol","spetskrumelur":"dantel kıvrımı",
 "rundpaljettspets":"yuvarlak payetli dantel","flor":"tül","florbit":"tül parçası",
 "svartflordel":"siyah tül parçası","flygchiffon":"uçuşan şifon","stickat":"örgü","textur":"doku",
 "texturfalt":"doku alanı","djurtextur":"hayvan dokusu","djurmonster":"hayvan deseni",
 "monster":"desen","monsterdel":"desen parçası","broderi":"nakış","stygn":"dikiş",
 "snorning":"bağcık","snorningsdel":"bağcık parçası","slitning":"yıpratma / eskitme",
 "dragkedje":"fermuar","dragkedjedel":"fermuar parçası","knapp":"düğme","silverknapp":"gümüş düğme",
 "lader":"deri","laderarm":"deri kol","krino":"kabarık jüpon (krinolin)","kvagdel":"(çözülemedi)",
 # --- süsleme ---
 "nit":"zımba / perçin","guldnit":"altın zımba","studded":"zımbalı","paljett":"payet",
 "guldpaljett":"altın payet","pearl":"inci","parldetalj":"inci detayı","parlradda":"inci sırası",
 "bead":"boncuk","kula":"top / boncuk","bling":"parıltı","blank":"parlama","glitter":"sim",
 "shine":"parlaklık","brilliant":"pırlanta","metall":"metal","metallring":"metal halka","ring":"halka",
 "krok":"kanca","handtag":"sap / kulp","plupp":"düğmecik / nokta","prick":"nokta",
 "ljuspunkt":"ışık noktası","gradient":"geçiş","gradientskugga":"geçişli gölge",
 "beigesidogradientskugga":"bej yan geçişli gölge","skugga":"gölge",
 "morkskuggcirkel":"koyu gölge dairesi","morksilverhalva":"koyu gümüş yarım","cirkel":"daire",
 "triangel":"üçgen","kryss":"çapraz","skara":"hilal","tarform":"damla biçimi",
 "bananform":"muz biçimi","snirkel":"kıvrım","krumelur":"kıvrım","flare":"parlama","sheer":"şeffaf",
 "rosett":"fiyonk","guldrosett":"altın fiyonk","svartrosettdel":"siyah fiyonk parçası",
 "svartrosettdelknut":"siyah fiyonk düğüm parçası","knut":"düğüm","bow":"fiyonk","ros":"gül",
 "rose":"gül","sidoros":"yan gül","blomma":"çiçek","plastblomma":"plastik çiçek","flower":"çiçek",
 "gras":"çim","star":"yıldız","fjaril":"kelebek","fjarilskropp":"kelebek gövdesi",
 "fjarilsvinge":"kelebek kanadı","krono":"taç","krona":"taç","glasogon":"gözlük",
 "glasogonlila":"mor gözlük","necklace":"kolye","necklacered":"kırmızı kolye","halsband":"kolye",
 "dutt":"topuz (saç)","band":"bant / şerit","girlie":"kız tarzı","ny":"yeni","deleted":"silinmiş",
 # --- yapısal / araç izleri ---
 "item":"kıyafet (giyilebilir parça)","doll":"karakterin kendisi",
 "flapitem":"baskı kanadı (kâğıt bebek)","hanger":"askı","copy":"telif yazısı","btn":"düğme",
 "link":"bağ","system":"sistem","symbols":"semboller","illustrator":"Adobe Illustrator izi",
 "flash":"Adobe Flash izi","ai":".ai (Illustrator) izi","v":"sürüm",
 "teese":"Dita von Teese (karakter adı)","mcqueen":"Alexander McQueen (marka adı)",
 "hou":"(çözülemedi)","co":"(çözülemedi)","dekor":"süs / dekor",
 "b":"(tek harfli etiket)","e":"(tek harfli etiket)","f":"(tek harfli etiket)","l":"(tek harfli etiket)",
}
TR = str.maketrans({"å":"a","ä":"a","ö":"o","é":"e","ü":"u","Å":"a","Ä":"a","Ö":"o"})
def sade(t): return t.lower().translate(TR)
def cevir(tok):
    """Jetonu çevirir. Tasarımcılar aynı parçanın kopyalarını sonuna sayı ekleyerek
    adlandırmış (grå1, delsvart10), o yüzden sondaki rakamlar soyulup tekrar bakılır."""
    t = sade(tok)
    if t in SOZLUK: return SOZLUK[t]
    govde = t.rstrip("0123456789")
    if govde and govde != t and govde in SOZLUK: return SOZLUK[govde]
    return None
