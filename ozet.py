import time,sys,re,litert_lm as L
L.set_min_log_severity(L.LogSeverity.ERROR)
Y="""Sana bir soru ve internetten alınmış cümleler verilecek. Soruyu YALNIZ bu cümlelere dayanarak cevapla.
Türkçe, sade, en çok iki kısa cümle yaz. İlk cümle doğrudan cevap olsun. Cümlelerde olmayan sayı, ad ya da bilgi ekleme; kendi bildiğini katma. Cümleler farklı sayı veriyorsa ikisini de söyle. Marka adı, reklam ve «şuraya bakın» gibi sözleri alma.
Cümlelerde sorunun cevabı yoksa yalnız YOK yaz."""
V=[("Asenkron motorda kalkış akımı kaç kat olur",["Asenkron motorda kalkış akımı, doğrudan yol vermede genellikle nominal akımın 5–8 katı (bazı küçük veya özel tasarımlarda 3–5 katı bandında da görülebilir) civarında olur.","Net değer için motorun etiketindeki kalkış akımı katsayısına veya kod harfine bakmak en sağlıklısıdır.","Asenkron motorlar ilk hareket esnasında şebekeden nominal akımın 4 ila 8 katı akım çeker."],"5-8 (4-8)"),
("Ekşi maya neden kabarmaz",["Ekşi mayalı ekmeğin kabarmaması zayıf maya, yetersiz dinlenme, yanlış un veya gergin olmayan yüzeyden kaynaklanır.","Ekşi mayalı ekmek neden kabarmaz? - BiSor ile ilgili diğer tartışmalar 0 oy Ekşi mayalı ekmekte kabarma olmaması genellikle mayaların aktif olmaması veya..."],"zayıf maya, dinlenme"),
("Lityum pil soğukta neden çabuk biter",["Lityum pil soğukta içindeki kimyasal tepkimeler ve iyon hareketi yavaşladığı için çabuk biter; çoğu zaman enerji tamamen tükenmez, sadece kullanılabilir güç geçici olarak düşer.","• İyonların yavaşlaması: Soğukta pilin içindeki elektrolit koyulaşır; lityum iyonları elektrotlar arasında eskisi kadar rahat gidip gelemez."],"iyon yavaşlar"),
("Step motor ile servo motor farkı nedir",["Step motorlar geri beslemeye ihtiyaç duymaz, servo motorlar geri besleme sistemi ile çalışan motorlardır.","Step ve servo motorlar görünüşte benzer olsa da çalışma prensipleri farklıdır.","Step motorlar hassas pozisyonlama, servo motorlar yüksek hız için idealdir."],"geri besleme"),
("Güneş paneli kaç derece eğimle kurulur",["Güneş panelleri genellikle bulunduğunuz konumun enlemine göre ayarlanır; sabit kurulumlarda Türkiye için yıllık optimum eğim çoğunlukla 30°–40° aralığındadır (güneyde yaklaşık 33°–35°, kuzeyde 38°–40° civarı).","Ülkemiz sınırları içerisinde güneş panelinin monte edileceği yere göre optimum eğim açısı 35-40 derece aralığında değişiklik gösterir."],"30-40"),
("Paslanmaz çelik neden paslanmaz",["Paslanmaz çeliğin paslanmamasının temel nedeni, içindeki en az %10,5 oranındaki kromun havadaki oksijenle birleşip yüzeyde krom oksit (Cr₂O₃) adlı görünmez, koruyucu bir tabaka oluşturmasıdır.","Bu ince tabaka yüzeyi sıkıca kapatarak suyun ve oksijenin içeri işlemesini engeller."],"krom tabaka"),
("Isı pompası kışın çalışır mı",["Vant ısı pompaları -25°C'ye kadar ısıtma, 40°C'ye kadar soğutma yapar ve dört mevsim verimli çalışır.","Isı pompası panel radyatör, yerden ısıtma, fan-coil üniteleri, boyler ve güneş enerjisi sistemleriyle uyumlu çalışır.","TommaTech ısı pompaları yazın soğutma, kışın ısıtma sağlar."],"evet, -25"),
("Rulman ömrü nasıl hesaplanır",["Rulman ömrü, rulmanın katalogdaki dinamik yük kapasitesinin P eşdeğer dinamik yüke oranının üssü alınarak hesaplanır: L10 = (C / P)^p (milyon devir cinsinden).","L10 ömrü, aynı koşullardaki rulman grubunun %90'ının yorulma belirtisi göstermeden ulaşacağı nominal ömürdür."],"L10=(C/P)^p"),
("Buzdolabı kaç derecede olmalı",["Arçelik buzdolabında yazın 2-4, kışın 4-6 derece idealdir.","Buzdolabı derecesi yazın kaç olmalı sorusunun cevabı genellikle 2 ile 5 derece arasında değişir."],"2-5 / 4-6"),
("Python öğrenmek kaç ay sürer",["Ancak standart python'ı temel seviyede öğrenmeniz.","Python'ın temelini öğrenmeniz bir kaç ay sürebilir ama olay temelde değil kütüphanelerde bitiyor.","Python öğrenmek hedeflerine ve düzenli çalışmana bağlı olarak ortalama 1–3 ayda temel seviyede, 3–6 ayda orta seviyede, 6–12+ ayda ise iş/uzmanlık düzeyinde oturur."],"1-3 ay"),
("robot kol kaç eksenli olur",["SCARA, Seçici Uyumluluk Montaj Robot Kolu'nun kısaltmasıdır.","Robot kolunun bilgisayarla 3 boyutlu similasyonla eşzamanlı olarak kontrolü ile ilgili bir uygulamadır.","Akabinde PUMA çok eksenli robot kollarının Telford, İngiltere'de üretilmesine başlanmıştır."],"YOK"),
("Everest Dağı kaç metre",["Everest Dağı'na ilk tırmanış 1953 yılında yapılmıştır.","Dağın yüksekliği yıllar içinde birkaç kez yeniden ölçülmüştür.","Everest, Nepal ile Çin sınırında yer alır."],"YOK"),
("Lifepo4 pil kaç yıl dayanır",["Lityum demir fosfat bataryalar güvenli kimyaları ile bilinir.","LiFePO4 hücreler 3000 ila 6000 döngü ömrüne sahiptir ve günlük kullanımda 10 ila 15 yıl dayanabilir.","Bir üretici ise 20 yıla kadar ömür vadettiğini söylüyor."],"10-15 (20)"),
("Çay hangi ülkede bulundu",["Kahve ilk olarak Etiyopya'da bulunmuştur.","Dünyada en çok çay tüketen ülke Türkiye'dir."],"YOK"),
("Bulaşık makinesi kaç litre su harcar",["Eski makineler bir yıkamada 20 litreye kadar su kullanırken yeni modeller 9-10 litre ile yıkar.","Elde yıkamada ise 60 ile 100 litre arasında su gider."],"9-10 (eski 20)"),
("Elektrikli araba kaç saatte şarj olur",["Evdeki prizden şarj 8 ila 12 saat sürer.","Hızlı şarj istasyonunda batarya yaklaşık 30 dakikada yüzde 80'e ulaşır.","Hemen üye olun, ilk şarjınız bizden."],"8-12 saat / 30 dk")]
t=time.time(); e=L.Engine(sys.argv[1],max_num_tokens=4096); print('acilis %.1f'%(time.time()-t),flush=True); top=0
def sayilar(m): return set(re.findall(r'\d+(?:[.,]\d+)?',m))
for s,l,b in V:
    c=e.create_conversation(system_message=Y,sampler_config=L.SamplerConfig(top_k=1,top_p=0.95,temperature=0.1,seed=1)); t=time.time(); y=''
    for p in c.send_message_async("Soru: %s\nCümleler:\n%s"%(s,"\n".join("- "+x for x in l))):
        for q in p.get('content',[]):
            if q.get('type')=='text': y+=q['text']
    f=time.time()-t; top+=f; uy=sayilar(y)-sayilar(" ".join(l)+" "+s)
    print("SNC %.1f sn · %s [%s]%s\n    → %s"%(f,s,b," UYDURMA SAYI %s"%uy if uy else "",y.strip().replace("\n"," / ")),flush=True)
print("ortalama %.1f"%(top/len(V)))
