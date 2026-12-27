import time,sys,litert_lm as L
L.set_min_log_severity(L.LogSeverity.ERROR)
Y="""Kullanıcının dağınık sözünü tek satır açık komuta çevir. Yalnız komutu yaz, başka bir şey yazma. Dolgu sözleri at. Kendini düzelttiyse son söylediğini al. Söylenmeyen saati, sayıyı, adı ekleme; söylenen şeylerin hepsini yaz.
Kalıplar:
<uygulama>'da <aranan> ara
<mağaza>'da en ucuz <ürün> ara
<mağaza>'da çok satan <ürün> ara
<uygulama>'da <şarkı ya da sanatçı> çal
en yakın <yer> nerede
<yer> yol tarifi
<uygulama> aç
<gün> <saat> <iş> hatırlat
<süre> sonra <iş> hatırlat
<gün> <saat> beni uyandır
alışveriş listesine <şeyler> ekle
not al: <yazı>
<kişi> ara
<kişi> kişisine <mesaj> yaz
<yer> <tutar> lira masraf yaz
<yer> <gün> hava nasıl
Hiçbirine uymuyorsa, soru ya da sohbetse yalnız SOHBET yaz.
Örnekler:
«n11 de şey ara dur en iyisi sen n11 de en ucuz matkabı bul bana» → n11'de en ucuz matkap ara
«amazona gir bak neler çok satılıyor» → Amazon'da çok satan ürünler ara
«spotifydan bi müslüm gürses koy» → Spotify'da Müslüm Gürses çal
«ya yarın sabah dokuz gibi şey vardı ya fatura onu unutturma bana» → yarın 09:00 fatura hatırlat
«cuma beşte yok altıda servise gideceğim aklında olsun» → cuma 18:00 servise git hatırlat
«yirmi dakikaya makarnaya bak de» → 20 dakika sonra makarnaya bak hatırlat
«ayşeye de ki akşam geç kalacağım» → Ayşe kişisine akşam geç kalacağım yaz
«markete iki yüz lira verdim bi kenara yaz» → market 200 lira masraf yaz
«yarın yedi buçukta kalkmam lazım» → yarın 07:30 beni uyandır
«süt bitmiş ekmek de yok» → alışveriş listesine süt, ekmek ekle
«izmirde yarın yağmur var mı» → İzmir yarın hava nasıl
«kombinin garantisi marta kadarmış bi kenara yaz» → not al: kombinin garantisi marta kadar
«karadelik nedir» → SOHBET
«sence hangisi daha iyi» → SOHBET"""
t=time.time(); e=L.Engine(sys.argv[1],max_num_tokens=4096); print('acilis %.1f'%(time.time()-t),flush=True)
K=r"""SOHBET|[^\n]{1,60} (?:ara|çal|aç|nerede|yol tarifi|hatırlat|beni uyandır|hava nasıl)|alışveriş listesine [^\n]{2,120} ekle|not al: [^\n]{2,200}|[^\n]{2,30} kişisine [^\n]{2,200} yaz|[^\n]{2,40} [0-9][0-9.,]{0,9} lira masraf yaz"""
def sor(m,kal):
    c=e.create_conversation(system_message=Y,sampler_config=L.SamplerConfig(top_k=1,top_p=0.95,temperature=0.1,seed=1),**({'constrained_decoding_config':CD} if kal else {})); t=time.time(); y=''
    for p in c.send_message_async("«"+m+"»",**({'response_format':L.ResponseFormat.regex(K)} if kal else {})):
        for k in (p.get('content') or []) if isinstance(p,dict) else []: y+=k.get('text','')
    return y.strip().replace('\n',' | '),time.time()-t
YENI=["ya şu n11 mi ne oradan bi laptop çantası baksana en hesaplısından","dur dur şey Trendyol'da bebek arabası ara yani puset","bu aralar Hepsiburada'da millet ne alıyo bi göster","yarın öğlen on ikide değil birde berbere gidecem hatırlat","kırk dakikaya kadar çayın altını kapat de bana","sabah altıya çeyrek kala kaldır beni yarın","listeye domates salatalık bi de iki kilo patates yazıver","tamirciye bin iki yüz lira bayıldık onu bi işle masrafa","selime söyle toplantı ertelendi","orhan abiye bi alo diyelim","şey notlarıma yaz şu kombi kodu yedi sekiz dört dokuz","en yakın lastikçi nereymiş","havalimanına nasıl giderim ya","youtubedan barış manço aç da dinleyelim","bursada hafta sonu hava nası olcak","canım çok sıkkın bugün","uzayda ses duyulur mu","diş macunu bitti alınacak","perşembe akşamı yedi buçukta nişan var aklımdan çıkmasın","amazonda çadır bak ama en ucuzu olsun","spotify aç","bir saat on dakika sonra fırını kontrol etmem gerek","kapıcıya yüz elli lira verdim yaz bakalım","anneme yaz ilaçlarını aldım akşam getiriyorum","trendyoldan şey otuz sekiz numara bot ara siyah olsun","ay sonunda sigorta bitiyor bunu bi yere not düş","eczane var mı buralarda açık","Tarkan'dan bi şey çal","yarın erken kalkacam beşte uyandır","sen kaç yaşındasın","makas nereye koymuştum onu not et çekmecede","pazar günü saat üçte maç var haber ver","çok satan kulaklıklar hangisi Amazon'da","halının ölçüsü iki yüze üç yüz yaz bi kenara","evin faturası üç yüz kırk beş lira geldi ödedim masrafa ekle","bana bi fıkra anlat","ankaraya yol kaç saat harita aç","sütçüyü ara","su iç diye iki saat sonra dürt beni","telefonum niye yavaş"]
import json
for kal in (False,True):
    if kal:
        import litert_lm.interfaces as I, litert_lm.conversation as C
        CD=I.ConstrainedDecodingConfig(enable=True,provider=C.LiteRtLmConstraintProviderType.LL_GUIDANCE)
    for m in YENI:
        try: y,s=sor(m,kal)
        except Exception as x: y,s='HATA '+str(x)[:200],0
        print('%s\t%s\t%s\t%.1f'%('KALIP' if kal else 'DUZ',m,y,s),flush=True)
