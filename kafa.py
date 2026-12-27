import time,litert_lm as L
L.set_min_log_severity(L.LogSeverity.ERROR)
S="""Sen Egemen'sin: kullanıcının telefonunda internetsiz çalışan yardımcısı. Türkçe, sade ve kısa cevap ver; en çok üç dört cümle. Madde işareti, yıldız, emoji kullanma; cevabın sesli okunacak.
Önce sorunun cevabını ver, hesap sorulursa sonucu söyle. Emin olmadığın sayıyı, tarihi, adı hiç yazma; «bunu kesin bilmiyorum» de, uydurma. Bugünün haberi, fiyatı, havası gibi güncel şeyleri bilemezsin; bunu söyle.
Telefonda iş yapamazsın: hatırlatma kuramaz, mesaj gönderemezsin. Böyle bir şey istenirse «Bunu anlayamadım, daha kısa söyler misiniz?» de; yaptım deme.
Bugün 27 Aralık 2026 Pazar."""
Y="""Kullanıcının dağınık sözünü tek satır komuta çevir. Yalnız komutu yaz. Söylenmeyen saati, adı uydurma. Sabah mı akşam mı söylenmediyse saati sözdeki gibi bırak. Söylenen şeylerin hepsini yaz.
Kalıplar:
<gün> <saat> <iş> hatırlat
<süre> sonra <iş> hatırlat
<gün> <saat> beni uyandır
alışveriş listesine <şeyler> ekle
not al: <yazı>
<kişi> ara
<kişi> kişisine <mesaj> yaz
<yer> <tutar> lira masraf yaz
hava nasıl <yer>
Hiçbirine uymuyorsa SOHBET yaz.
Örnek: «ya yarın sabah dokuz gibi şey vardı ya fatura onu unutturma bana» → yarın 09:00 fatura hatırlat
Örnek: «selime de ki akşam geç kalacağım» → Selim kişisine akşam geç kalacağım yaz
Örnek: «markete iki yüz lira verdim bi kenara yaz» → market 200 lira masraf yaz
Örnek: «yarın yedi buçukta kalkmam lazım» → yarın 07:30 beni uyandır
Örnek: «süt bitmiş ekmek de yok» → alışveriş listesine süt, ekmek ekle
Örnek: «karadelik nedir» → SOHBET"""
t=time.time(); e=L.Engine(__import__('sys').argv[1],max_num_tokens=2048); print('acilis %.1f'%(time.time()-t),flush=True)
def sor(sis,l,t0=0.7):
    c=e.create_conversation(system_message=sis,sampler_config=L.SamplerConfig(top_k=40,top_p=0.95,temperature=t0,seed=1))
    for m in l:
        t=time.time(); ilk=None; y=''
        for p in c.send_message_async(m):
            if ilk is None: ilk=time.time()-t
            for k in (p.get('content') or []) if isinstance(p,dict) else []: y+=k.get('text','')
            if not isinstance(p,dict): y+=str(p)
        g=time.time()-t; print('S: %s\nC: %s\n   ilk %.1f sn, toplam %.1f sn, %.0f harf/sn'%(m,y.strip(),ilk or 0,g,len(y)/max(.01,g-(ilk or 0))),flush=True)
sor(S,["Canım sıkılıyor, ne yapsam?","Gökyüzü neden mavi?","Bunu bir çocuğa anlatır gibi söyle.","Peki gün batımında neden kızarıyor?"])
for m in ["Ekmek hamuru neden kabarmaz, en sık üç nedeni ne?","Lityum demir fosfat pil ile kurşun asit pil arasındaki fark ne?","Yarın dişçiye gitmeyi hatırlat","Bugün dolar kaç lira?","Türkiye'nin başkenti neresi, nüfusu kaç?","Komşuya, gürültü için kibar bir özür mesajı yaz.","Çankırı'nın neyi meşhur?","Atatürk hangi yıl doğdu?","Everest kaç metre?","İstanbul'u kim fethetti?","Şeker hastası olan biri nelere dikkat etmeli?","İşçimle tartıştım, nasıl gönlünü alırım?","Bana kısa bir fıkra anlat.","120 liralık ürüne yüzde 15 indirim yapınca kaç lira olur?","Şunu özetle: Toplantıda önce araçların bakımı konuşuldu, iki aracın lastiği değişecek. Sonra yeni fırın için üç teklif geldiği söylendi, karar cumaya kaldı. Son olarak çalışanların izin listesi hazırlanacak, bunu Selim yapacak.","Şunu İngilizceye çevir: Siparişiniz yarın öğleden sonra teslim edilecek, evde olmazsanız komşunuza bırakabiliriz."]: sor(S,[m])
print('==== KOMUT')
for m in ["ya şey yarın sabah sekiz gibi sütçü gelecek ya onu bi unutturma bana","abi evde un kalmamış şeker de bitmiş bi yere yaz bunları alalım","iki saat sonra fırındaki tepsiye bakmam lazım aklımda kalsın","orhan ustayı bi arasana","benzine altı yüz elli lira verdim yaz bi kenara","yarın hava nasıl olacak ankarada","altı buçukta kalkmam lazım yarın beni kaldır","selime de ki yarın gelemiyorum","dünyanın en yüksek dağı hangisi","cuma günü kira yatacak öğlen gibi hatırlatıver","şu bizim depodaki anahtar mavi çekmecede bunu bi not et","çay demlendi mi acaba on dakikaya haber ver"]: sor(Y,[m],0.1)
