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
def sor(m):
    c=e.create_conversation(system_message=Y,sampler_config=L.SamplerConfig(top_k=1,top_p=0.95,temperature=0.1,seed=1)); t=time.time(); ilk=None; y=''
    for p in c.send_message_async("«"+m+"»"):
        if ilk is None: ilk=time.time()-t
        for k in (p.get('content') or []) if isinstance(p,dict) else []: y+=k.get('text','')
    print('%s\t%s\t%.1f\t%.1f'%(m,y.strip().replace('\n',' | '),ilk or 0,time.time()-t),flush=True)
for m in ["Hepsiburada'da şey ara iyisi mi sen bana Hepsiburada'da en ucuz su ısıtıcısını ara","Trendyol'dan şu ara neler moda onlara bi bak","ya şey yarın sabah sekiz gibi sütçü gelecek ya onu bi unutturma bana","abi evde un kalmamış şeker de bitmiş bi yere yaz bunları alalım","iki saat sonra fırındaki tepsiye bakmam lazım aklımda kalsın","orhan ustayı bi arasana","benzine altı yüz elli lira verdim yaz bi kenara","yarın hava nasıl olacak ankarada","altı buçukta kalkmam lazım yarın beni kaldır","selime de ki yarın gelemiyorum","cuma günü kira yatacak öğlen gibi hatırlatıver","şu bizim depodaki anahtar mavi çekmecede bunu bi not et","çay demlendi mi acaba on dakikaya haber ver","youtube da şu kek yapan kadın vardı ya onun videosunu aç limonlu kek","amazondan şey bakıver bi yok amazon değil n11 den duvar saati bak ucuz olsun","spotifydan bi neşet ertaş patlat","yarın sekizde yok dokuzda dişçim var hatırlat","bana bi pil bul kalem pil Trendyol'da en uygununu","haritadan en yakın nöbetçi eczaneyi bulsana","orhana mesaj at kapıdayım de",
"pazartesi sabah ondan önce bankaya uğramam lazım bana bi söyle","şey neydi o Trendyol'dan çocuk botu bakacaktım otuz numara","marangoza üç bin beş yüz verdim onu da yaz","internetten bi bak bakayım hamur neden ekşir","annemi arayıver bi zahmet","otogara nasıl gidiyoduk","çarşamba akşam yedide halı saha var unutmayayım","peynir zeytin bi de yumurta al listeye at","telefonun ışığını yaksana","bugün çok yoruldum ya","sence yarın nereye gidelim","ekmeğin kilosu ne kadara gelir hesapla","Hepsiburada'da en çok ne satılıyo elektronikte","yarım saate kalmadan seni uyar diyorum yani yarım saat sonra uyar ocağı kapatayım","orhana borcum bin iki yüz lira not al","youtube aç oradan haberleri izleyeyim","bi alarm kur sabah altıya","elektrik faturası dokuz yüz seksen geldi masrafa işle","en ucuz lastik nerde bak bakalım 205 55 16","WhatsApp'tan selime yaz de ki malzeme hazır"]: sor(m)
