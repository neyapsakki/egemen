import com.bilgin.soz.*
import com.bilgin.egemen.ekran.Komut
import org.junit.Assert.*
import org.junit.Test

/** 1.0.53: insanın konuştuğu gibi, sebebiyle birlikte söylenen işler. Sol: söylenen · sağ: telefonun bildiği yalın söz. Sözler uydurmadır. */
class RahatTest {
    private val s = An(An.gunNo(2026, 12, 27), 20 * 60 + 50); private val u = listOf("WhatsApp", "Spotify", "YouTube", "Claude", "Ayarlar", "Kamera", "Haritalar", "Trendyol", "Gmail", "Instagram").map { it to it }
    private fun y(m: String): String { val x = Dolgu.at(Rahat.coz(m)); return Rahat.sec(x, s) { a -> Komut.varMi(a, u) } ?: x }
    private fun bak(l: String) = assertEquals("", l.trim().lines().mapNotNull { x -> val (a, b) = x.split(" ⇒ ").let { it[0] to it.getOrElse(1) { _ -> it[0] } }; y(a).takeIf { it != b }?.let { "$a → $it (beklenen: $b)" } }.joinToString("\n"))
    @Test fun `rahat soz 1`() = bak("""
Ya kardeşim yarın sabah yedide beni bir uyandır, bak unutma ha ⇒ yarın sabah yedide beni bir uyandır
Şimdi sen bana yarın saat onda bankaya gideceğimi hatırlat tamam mı ⇒ bana yarın saat onda bankaya gideceğimi hatırlat
Hani ben sana dün demiştim ya, işte onu yarın dokuzda hatırlat ⇒ ben sana dün demiştim ya, işte onu yarın dokuzda hatırlat
Yarın sabah şey yapalım, dokuzda toplantı var onu bir hatırlat bana ⇒ Yarın sabah dokuzda toplantı var onu bir hatırlat bana
Beni akşam altı gibi bir dürt, eve gideceğim ⇒ akşam altıda eve gideceğim diye hatırlat
Akşam altıda çıkmam lazım, hatırlatırsın ⇒ Akşam altıda çıkmam lazım diye hatırlat
On dakikaya kadar bana haber ver, ocakta yemek var ⇒ On dakika sonra ocakta yemek var diye hatırlat
Bana şunu not al, un fiyatı dokuz yüz lira olmuş ⇒ Not al: un fiyatı dokuz yüz lira olmuş
Şunu bir yere yaz, plaka otuz dört abc yüz yirmi üç ⇒ Not al: plaka otuz dört abc yüz yirmi üç
Not et bakalım, yarın gelecek mal elli koli ⇒ Not al: yarın gelecek mal elli koli
Ya şunu bir kenara yaz, anahtar komşuda kaldı ⇒ Not al: anahtar komşuda kaldı
Aklımda kalmaz bu, not al, klima filtresi değişecek ⇒ Not al: klima filtresi değişecek
Bunu unutmayayım, sigorta poliçesi mart ayında bitiyor ⇒ sigorta poliçesi mart ayında bitiyor, unutmayayım
Listeye bir de deterjan ekle, sonra ekmek de ekle ⇒ Listeye deterjan, ekmek ekle
Alınacaklara süt yaz, yumurta yaz, bir de peynir ⇒ Alınacaklara süt, yumurta, peynir ekle
Süt bitmiş, listeye ekle ⇒ Listeye süt ekle
Evde yumurta kalmamış, alışveriş listesine yaz ⇒ alışveriş listesine yumurta ekle
Market listesinde ne vardı bir okusana ⇒ Market listesini oku
Listedekileri bana oku bakayım ⇒ Listeyi oku
Bugün ne yapacaktım ben ⇒ Bugün ne işim var
Sabahki alarmı kapat, tatil yarın ⇒ Sabahki alarmı kapat
Yarınki alarmı iptal et, gitmeyeceğim ⇒ Yarınki alarmı iptal et
Beş dakika daha uyuyayım ⇒ Beş dakika sonra beni uyandır
Üç gün sonra sigorta yenilenecek, sabah hatırlat ⇒ Üç gün sonra sabah dokuzda sigorta yenilenecek diye hatırlat
Haftaya salı dişçim var, öğleden sonra üçte, bir gün önceden hatırlat ⇒ Haftaya salı öğleden sonra üçte dişçim var, bir gün önceden hatırlat
Ali'ye de ki yarın gelmesin ⇒ Ali'ye yarın gelmesin yaz
Ali'yi ara da konuşalım ⇒ Ali'yi ara
Annemi ara hoparlörü de aç ⇒ Annemi ara
YouTube'dan bana bir şey aç, ilahi olsun ⇒ YouTube çal
Müziği biraz kıs ya ⇒ Sesi biraz kıs
Telefonun sesini kapat, uyuyacağım ⇒ Telefonun sesini kapat
Feneri yak, karanlık burası ⇒ Feneri yak
Işığı kapat artık ⇒ Işığı kapat
Altının gramı ne kadar şu an ⇒ Gram altın ne kadar
Bana son haberleri aç ⇒ son haberleri aç
Bizi eve götür, yol tarifi aç ⇒ eve yol tarifi
Buradan otogara ne kadar sürer ⇒ otogara yol tarifi
Bin iki yüzü altı kişiye böl ⇒ Bin iki yüz bölü altı
Bugün mazota beş yüz lira verdim, yaz ⇒ Masrafa bugün beş yüz lira mazot ekle
Masrafa yaz, iki yüz lira yemek ⇒ Masrafa iki yüz lira yemek ekle
Un alımına elli çuval ekle, sekiz yüz elliden ⇒ Un alımı tablosuna elli çuval sekiz yüz elliden ekle
Ekranda ne yazıyor, bir oku bana ⇒ Bu sayfayı oku
Bluetooth'u aç da kulaklığa bağlan ⇒ Bluetooth'u aç
Kamerayı aç, fotoğraf çekeceğim ⇒ Kamerayı aç
Bir önceki ekrana dön ⇒ Geri dön
Google'a şunu yaz, ikinci el fırın ⇒ Google'da ikinci el fırın ara
İkinci el hamur makinesi ara bana ⇒ İkinci el hamur makinesi ara
Geri al onu, yanlış oldu ⇒ Geri al
Dün yazdığım notu bul bana ⇒ Dün yazdığım notu göster
Yarın sabah erken kalkacağım, altıda uyandır beni ⇒ Yarın sabah altıda beni uyandır
Yarın öğlen on ikide Selim gelecek, aklımda olsun ⇒ Yarın öğlen on ikide Selim gelecek diye hatırlat
Saat dokuzda ilacımı içeceğim, bana söyle ⇒ Saat dokuzda ilacımı içeceğim diye hatırlat
Bir saat sonra beni ara de Ali'ye ⇒ Ali'ye Bir saat sonra beni ara yaz
Hamur mayalansın, kırk dakika sonra haber ver ⇒ kırk dakika sonra Hamur mayalansın diye hatırlat
Çay koydum ocağa, on beş dakikaya bana seslen ⇒ on beş dakika sonra Çay koydum ocağa diye hatırlat
Fırını yaktım, yarım saate haber et ⇒ yarım saat sonra Fırını yaktım diye hatırlat
Kapıyı kilitledim mi bilmiyorum, on dakika sonra hatırlat ⇒ on dakika sonra Kapıyı kilitledim mi bilmiyorum diye hatırlat
Her akşam dokuzda çöpü çıkar diye hatırlat, unutuyorum ⇒ Her akşam dokuzda çöpü çıkar diye hatırlat
Bugün yapacaklarımı söyle bana ⇒ Bugün ne işim var
Yarın sabah için alarm kur, altı buçuk olsun ⇒ Yarın sabah altı buçuğa alarm kur
Alarm kur, sabah yedi ⇒ sabah yediye alarm kur
Sabah için kurduğum alarmı sil ⇒ Sabahki alarmı sil
Alarmların hepsini kapat, tatildeyim ⇒ Alarmların hepsini kapat
O hatırlatmayı iptal et, gerek kalmadı ⇒ O hatırlatmayı iptal et
Bir not yazacağım, dolabın ölçüsü yüz seksen santim ⇒ Not al: dolabın ölçüsü yüz seksen santim
Not alsana, tesisatçının numarası beş yüz otuz iki ⇒ Not al: tesisatçının numarası beş yüz otuz iki
Şunu yazar mısın bir yere, yarın gelen mal eksik ⇒ Not al: yarın gelen mal eksik
Unutmadan söyleyeyim, not al, araba bakımı on bin kilometrede ⇒ Not al: araba bakımı on bin kilometrede
Un çuvalı elli kilo, bunu not et ⇒ Not al: Un çuvalı elli kilo
Kapı kolu on dört santim, yaz bir kenara ⇒ Not al: Kapı kolu on dört santim
O notu sil, lazım değil ⇒ Son notu sil
Notlarda klima diye bir şey vardı, onu aç ⇒ klima notunu aç
Dün aldığım notları göster bana ⇒ Dün aldığım notları göster
Alışveriş listesinden sütü çıkar, aldım ⇒ Alışveriş listesinden sütü çıkar
Listeyi temizle, hepsini aldım ⇒ Listeyi temizle
Bir kilo kıyma, iki ekmek, bir de ayran yaz listeye ⇒ Listeye Bir kilo kıyma, iki ekmek, ayran ekle
Peynir de lazım, onu da yaz listeye ⇒ Listeye Peynir ekle
Selim'e yaz da gelsin ⇒ Selim'e gelsin yaz
Selim'e sor bakalım, un geldi mi ⇒ Selim'e yaz: un geldi mi
Beni kim aradı ⇒ Son arayan kim
Demin arayan numarayı geri ara ⇒ Beni arayanı geri ara
Sesi biraz aç, duymuyorum ⇒ Sesi biraz aç
Ses çok yüksek, kıs biraz ⇒ Sesi kıs
Müziği kapat, namaza gireceğim ⇒ Müziği kapat
Telefonu sessize al, toplantıya giriyorum ⇒ Telefonu sessize al
Bir saatliğine sessize al, uyuyacağım ⇒ Bir saatliğine sessize al
Parlaklığı kıs, gözüm ağrıdı ⇒ Parlaklığı kıs
Ekran çok karanlık, parlaklığı aç ⇒ parlaklığı aç
Şarjım bitiyor, pil tasarrufunu aç ⇒ pil tasarrufunu aç
İnternet gitti galiba, wifi'yi aç ⇒ wifi'yi aç
""")
    @Test fun `rahat soz 2`() = bak("""
Arapça bir ilahi aç YouTube'dan ⇒ YouTube'da Arapça bir ilahi çal
Bana Müslüm Gürses'ten bir şarkı aç ⇒ Müslüm Gürses'ten bir şarkı aç
Müzik aç, sakin bir şey olsun ⇒ bir şey müzik çal
Şarkıyı değiştir, bunu sevmedim ⇒ Şarkıyı değiştir
Video çok uzun, beş dakika ileri sar ⇒ beş dakika ileri sar
Hava soğuk mu dışarıda ⇒ hava nasıl
Yarın Ankara'da hava nasıl olacak, oraya gideceğim ⇒ Yarın Ankara'da hava nasıl olacak
Yüz dolar kaç lira yapıyor şimdi ⇒ Yüz dolar kaç lira
Euro düştü mü ⇒ Euro kaç lira
Üç yüz elliyi on ikiyle çarp ⇒ Üç yüz elli çarpı on iki
Bu ay mazota ne kadar gitmiş ⇒ Bu ay mazota ne kadar harcadım
Bugün üç yüz lira harcadım yemeğe ⇒ Bugün yemeğe üç yüz lira verdim
Ahmet'e beş yüz lira borç verdim, yaz bunu ⇒ Not al: Ahmet'e beş yüz lira borç verdim
En yakın benzinlik nerede, mazot bitiyor ⇒ En yakın benzinlik nerede
Bana buradan bir lokanta bul ⇒ En yakın lokanta nerede
Eve kaç dakikada giderim ⇒ Eve yol tarifi
Haritayı aç, sanayiye gideceğim ⇒ Haritayı aç
İkinci el fırın bak bana Sahibinden'de ⇒ Sahibinden'da İkinci el fırın ara
Bosch matkap kaç para, bir baksana ⇒ Bosch matkap kaç para
Trendyol'u aç, siparişime bakacağım ⇒ Trendyol'u aç
Bu sayfayı kaydet, sonra okuyacağım ⇒ Bu sayfayı kaydet
Yukarı çık en başa ⇒ En üste çık
Aşağı in biraz ⇒ Aşağı kaydır
Geri gel ⇒ Geri dön
Tamam yeter, sağ ol ⇒ yeter, sağ ol
Ya yarın sabah altı buçukta kalkmam lazım benim, uyandırır mısın ⇒ yarın sabah altı buçukta kalkmam lazım benim, uyandır
Bana yarın akşam üstü beş gibi çocukları almam gerektiğini hatırlat ⇒ Bana yarın akşam beşte çocukları almam gerektiğini hatırlat
İki saat sonra fırından ekmeği çıkaracağım, unutursam yanar, haber ver ⇒ İki saat sonra fırından ekmeği çıkaracağım, haber ver
Cuma günü muhasebeciye evrak götüreceğim sabah on gibi, hatırlat olur mu ⇒ Cuma günü muhasebeciye evrak götüreceğim sabah onda, hatırlat
Şu ilacı günde iki kere içmem lazım, sabah akşam hatırlat ⇒ Her gün sabah akşam Şu ilacı içmem lazım hatırlat
Ayın sonunda sigortayı yatırmam gerekiyor, unutturma bana ⇒ ay sonunda sigortayı yatırmam gerekiyor, unutturma bana
Otuz dakika uyuyacağım, kaldır beni ⇒ Otuz dakika sonra beni uyandır
Yarın alarm çalmasın, izinliyim ⇒ Yarınki alarmı iptal et
Saat on birdeki randevuyu iptal ettiler, sil onu ⇒ Saat on birdeki randevuyu sil
Bu akşam yapacak bir şeyim var mıydı benim ⇒ Bugün ne işim var
Kafamda kalmasın, şunu yaz, gömlek bedeni kırk iki ⇒ Not al: gömlek bedeni kırk iki
Bir not al bakayım, kapının şifresi değişecek ⇒ Not al: kapının şifresi değişecek
Elektrikçi üç yüz lira istedi, not al bunu ⇒ Not al: Elektrikçi üç yüz lira istedi
Az önceki nota ekle, bir de conta alınacak ⇒ Son notuma şunu ekle, conta alınacak
Şu lastik ölçüsünü not etmiştim, neydi o ⇒ lastik ölçüsü neydi
Evde tuz bitmek üzere, listeye at ⇒ Listeye tuz ekle
Markete gidince alınacaklar, süt, ekmek, zeytin, yaz bunları ⇒ Alınacaklara süt, ekmek, zeytin ekle
Listeye çöp poşeti ekler misin, bitti ⇒ Listeye çöp poşeti ekle
Ne alacaktım ben marketten ⇒ Listeyi oku
Listeden ekmeği sil, almışlar ⇒ Listeden ekmeği sil
Orhan'a de, parayı yatırdım ⇒ Orhan'a yaz: parayı yatırdım
Orhan'a mesaj at da haberi olsun, yola çıktım ⇒ Orhan'a yaz: yola çıktım
Orhan'ı ara, bir şey soracağım ⇒ Orhan'ı ara
Orhan'ı görüntülü ara, bir göreyim ⇒ Orhan'ı görüntülü ara
Kim aradı beni demin ⇒ Son arayan kim
Ses az geliyor, biraz aç ⇒ Sesi aç
Müziği aç da kafam dağılsın ⇒ Müziği aç
Şu müziği bir durdur, telefon çalıyor ⇒ müziği durdur
Bana bir türkü çal, Neşet Ertaş olsun ⇒ Neşet Ertaş türkü çal
Neşet Ertaş aç bana, gönül dağı ⇒ Neşet Ertaş gönül dağı çal
Ortalık karanlık, ışığı yak ⇒ ışığı yak
Lamba açık kalmış, kapat onu ⇒ Işığı kapat
Telefon sessizde kalmış, sesi aç ⇒ sesi aç
Uçak modunu aç, uyuyacağım ⇒ Uçak modunu aç
Hafta sonu yağmur yağar mı, araba yıkatacağım ⇒ Hafta sonu yağmur yağar mı
Bir euro kaç lira oldu, arabaya parça alacağım ⇒ Bir euro kaç lira oldu
Üç kişi yedik, hesap dokuz yüz lira, kişi başı ne düşer ⇒ dokuz yüz lira bölü Üç
Bugün dört yüz lira markete gitti, yaz ⇒ Bugün markete dört yüz lira verdim
Dün benzin aldım, sekiz yüz lira ⇒ Dün benzine sekiz yüz lira verdim
Eczane lazım bana, yakında nerede var ⇒ En yakın Eczane nerede
Sanayiye nasıl gidilir buradan ⇒ Sanayiye yol tarifi
Pide tarifi bul bana, akşama yapacağım ⇒ Pide tarifi ara
Hamur makinesi fiyatlarına bakmak istiyorum ⇒ Hamur makinesi fiyatları ara
Gmail'i aç, posta gelmiş mi bakacağım ⇒ Gmail'i aç
Şu yazıyı oku bana, gözlüğüm yok ⇒ Bu sayfayı oku
Pilim az kaldı, tasarrufu aç ⇒ pil tasarrufu aç
Bana bir fıkra anlat, canım sıkkın ⇒ Bana bir fıkra anlat
Sabah namazı kaçta, ona göre yatacağım ⇒ Sabah namazı kaçta
Bana haftaya perşembe için bir hatırlatma koy, araba muayenesi var ⇒ haftaya perşembe araba muayenesi var diye hatırlat
Cumaya kadar kirayı yatırmam lazım, bana söylersin ⇒ Cuma kirayı yatırmam lazım, bana söylersin
Yarın sabahki hatırlatmayı öbür güne at ⇒ Yarın sabahki hatırlatmayı öbür güne al
Yazıver şunu bir kenara, dolap tekeri elli milim ⇒ Not al: dolap tekeri elli milim
Aklıma bir şey geldi, not al, kapıya ikinci kilit takılacak ⇒ Not al: kapıya ikinci kilit takılacak
Motorun devri bin dört yüz elli, kaydet bunu ⇒ Not al: Motorun devri bin dört yüz elli
Geçen gün kayış ölçüsü yazmıştım, bulsana ⇒ kayış ölçüsü neydi
Notlarımdan kira ile ilgili olanı oku ⇒ kira notunu aç
Listeye pil yaz, kalem pil olacak ⇒ Listeye pil, kalem pil olacak ekle
Deterjan kalmadı evde, not düş listeye ⇒ Listeye Deterjan ekle
Listede ekmek var mı bir bak ⇒ Listeyi oku
Çayı listeden çıkar, gerek yok ⇒ Listeden Çayı çıkar
Mustafa'ya konumumu at, bulamıyor ⇒ Mustafa'ya konumumu at
Mustafa'ya yaz da yarın erken gelsin ⇒ Mustafa'ya yarın erken gelsin yaz
Mustafa'yı geri ara, cevap veremedim ⇒ Mustafa'yı geri ara
Şarkı çok yüksek çalıyor, biraz kıs ⇒ biraz kıs
Telefon çalmıyor, sesi aç şunun ⇒ şunun sesi aç
""")
    @Test fun `rahat soz 3`() = bak("""
Bir sonraki şarkıya geç, bu sıktı ⇒ sonraki şarkıya geç
Kuran aç, Yasin suresi olsun ⇒ Yasin suresi çal
Fener lazım bana, aç ⇒ Işığı aç
Titreşimi kapat, rahatsız ediyor ⇒ Titreşimi kapat
Yarın hava güzel mi, pikniğe gideceğiz ⇒ Yarın hava nasıl
Kar yağacakmış diyorlar, doğru mu ⇒ Kar yağacak mı
Gram altın ne oldu bugün, bozduracağım ⇒ Gram altın ne oldu bugün
On beş dolar ne yapar lirayla ⇒ On beş dolar kaç lira
Bin liradan üç yüz yirmi çıkar, ne kalır ⇒ Bin eksi üç yüz yirmi
Bakkala yüz elli lira verdim, not et masrafa ⇒ Masrafa yüz elli lira Bakkal ekle
Bugün toplam ne harcadım, bir söyle ⇒ Bugün ne kadar harcadım
Tamirciye bin lira verdim dün, unutmayayım ⇒ dün Tamirciye bin lira verdim
Yakında açık eczane var mı, ilaç alacağım ⇒ En yakın eczane nerede
Benzinlik göster bana, yolda kaldım ⇒ En yakın Benzinlik nerede
Kastamonu'ya kaç kilometre var buradan ⇒ Kastamonu'ya yol tarifi
Kuru fasulye nasıl yapılır, bir anlat ⇒ Kuru fasulye nasıl yapılır
Hepsiburada'dan matkap bak, ucuz olsun ⇒ Hepsiburada'dan matkap bak
Facebook'a gir bakayım, ne var ne yok ⇒ Facebook'u aç
Şu videoyu biraz ileri al, reklam var ⇒ videoyu biraz ileri al
Sayfayı aşağı kaydır, devamını okuyacağım ⇒ Aşağı kaydır
Ekranı kilitle, cebime koyacağım ⇒ Ekranı kilitle
Saat kaç, geç mi kaldım ⇒ Saat kaç
Bugün ayın kaçıydı, çek yazacağım ⇒ Bugün ayın kaçı
Bir şaka yap da gülelim ⇒ Bir şaka yap
Yarın beni erkenden uyandır, altı olsun ⇒ Yarın altıda beni uyandır
Bana bu gece onda ocağı kontrol etmemi söyle ⇒ bu gece onda ocağı kontrol etmemi hatırlat
Yarınki toplantı saat ikiye alındı, düzelt onu ⇒ Yarınki toplantı saat ikiye al
Kurduğum hatırlatmaların hepsini sil gitsin ⇒ Kurduğum hatırlatmaların hepsini sil
Bir şey diyeceğim, bunu yaz bir kenara, kombinin basıncı iki olacak ⇒ Not al: kombinin basıncı iki olacak
Dün ne not almıştım ben ⇒ Dün aldığım notlar
Alışverişe çıkacağım, listeyi oku bana ⇒ listeyi oku bana
Listeye bakar mısın, süt yazmış mıyım ⇒ Listeyi oku
Yumurtayı aldım, onu çiz listeden ⇒ Listeden Yumurtayı çıkar
Makarna da ekle listeye, iki paket ⇒ Listeye iki paket Makarna da ekle
Hakan'a geç kalacağımı yaz ⇒ Hakan'a geç kalacağım yaz
Hakan'a mesaj, bugün gelemiyorum ⇒ Hakan'a bugün gelemiyorum yaz
Babama söyle de beni arasın ⇒ Babama beni arasın yaz
Hakan'ı arayıver, sesini duyayım ⇒ Hakan'ı ara
Kapıda kaldım, Hakan'ı ara çabuk ⇒ Hakan'ı ara
Telefonun sesi çok kısık, yükselt ⇒ Sesi yükselt
Müzik çok bağırıyor, kapat şunu ⇒ Müziği kapat
Aç bakalım bir oyun havası ⇒ oyun havası Aç
İbrahim Tatlıses'ten bir şeyler çal ⇒ İbrahim Tatlıses çal
Durdur şu müziği artık ⇒ müziği Durdur
El feneri lazım, yakar mısın ⇒ yak
Karanlıkta kaldım, feneri aç ⇒ feneri aç
Hava durumuna bak, yarın yola çıkacağım ⇒ Hava durumuna bak
Bu akşam hava soğuyacak mı ⇒ Bugün hava nasıl
Dolar yükseldi mi, kaç oldu ⇒ Dolar kaç lira
Yüz euro bozdursam kaç lira eder ⇒ Yüz euro kaç lira
Kırk sekiz bölü altı ne yapıyordu ⇒ Kırk sekiz bölü altı kaç eder
Yirmi beş kilodan otuz çuval kaç kilo eder ⇒ Yirmi beş çarpı otuz
Yüzde yirmi indirimle bin beş yüz lira kaça gelir ⇒ bin beş yüz liraya yüzde yirmi indirim
En yakın hastaneyi göster, acil ⇒ En yakın hastane nerede
Beni sanayiye götürsene ⇒ sanayiye yol tarifi
Yolda trafik var mı, işe gideceğim ⇒ Yolda trafik var mı
Mercimek çorbası tarifi lazım bana ⇒ Mercimek çorbası tarifi ara
Rulman nedir, bir anlatsana ⇒ Rulman nedir
YouTube'dan bir belgesel aç, izleyelim ⇒ YouTube'dan bir belgesel aç
WhatsApp'ı aç da mesajlara bakayım ⇒ WhatsApp'ı aç
Ayarları aç, yazı boyunu büyüteceğim ⇒ Ayarları aç
Geri dön, yanlış yere girdim ⇒ Geri dön
Şu an saat kaç, bir söyleyiver ⇒ Şu an saat kaç
Bugün hangi gündeyiz, karıştırdım ⇒ Bugün hangi gündeyiz
Ramazana kaç gün kaldı, merak ettim ⇒ Ramazana kaç gün kaldı
Bayram ne zaman bu sene ⇒ Bayram ne zaman
Yarım saat sonra telefonu sessize al, namaza gireceğim ⇒ Yarım saat sonra telefonu sessize al
Beni bir saat kimse rahatsız etmesin ⇒ bir saat sessize al
Sayfayı aşağı kaydır ⇒ Aşağı kaydır
Yarın sabah beni kaldırmayı unutma, sekizde ⇒ Yarın sabah sekizde beni uyandır
Yarın öğlene kadar uyuyacağım, on ikide kaldır ⇒ Yarın on ikide beni uyandır
Cuma akşamı misafir gelecek, perşembeden haber ver bana ⇒ Cuma akşamı misafir gelecek, perşembe günü haber ver bana
Üç saat sonra hamura bakacağım, aman unutmayayım ⇒ Üç saat sonra hamura bakacağım, unutmayayım
Çarşamba sabahı on buçukta diş hekimindeyim, bir saat kala uyar ⇒ Çarşamba sabahı on buçukta diş hekimindeyim, bir saat önceden uyar
Bana her ayın ilk günü faturaları ödememi hatırlat ⇒ her ayın birinde faturaları ödememi hatırlat
Yarın için kurduğum alarmı dokuza al, tatil çünkü ⇒ Yarınki alarmı dokuza al
Öğleden sonraki hatırlatmayı sil, işi hallettim ⇒ Öğleden sonraki hatırlatmayı sil
Bunu kaydet, pompanın vidası on üç anahtar ⇒ Not al: pompanın vidası on üç anahtar
Not defterine yaz, badana için dört kova boya ⇒ Not al: badana için dört kova boya
Yedek anahtar neredeydi, hatırlıyor musun ⇒ Yedek anahtar neredeydi
Pompa ile ilgili ne yazmıştım, bak bakalım ⇒ Pompa notunu aç
En son yazdığım notu aç bana ⇒ En son yazdığım notu aç
Eve gelirken yoğurt alacağım, unutmayayım diye listeye yaz ⇒ Listeye yoğurt ekle
Şeker bitti çay bitti, ikisini de listeye koy ⇒ Listeye şeker, çay ekle
Listeye ne eklediysem hepsini oku ⇒ Listeyi oku
Listeden yoğurdu düş, aldım geldim ⇒ Listeden yoğurdu çıkar
Çocuklara cips yaz listeye ⇒ Listeye Çocuklara cips ekle
Kerem'e haber et, yarın dükkân kapalı ⇒ Kerem'e yarın dükkân kapalı yaz
Kerem'e sorsana, parça gelmiş mi ⇒ Kerem'e yaz: parça gelmiş mi
Kerem'e de ki, akşama hazır olsun ⇒ Kerem'e akşama hazır olsun yaz
""")
    @Test fun `rahat soz 4`() = bak("""
Kerem'e WhatsApp'tan ulaş, beni arasın de ⇒ Kerem'e beni arasın yaz
Kerem'i bağla bana ⇒ Kerem'i ara
Kerem'e telefon et ⇒ Kerem'i ara
Eşimi arar mısın, merak etmiştir ⇒ Eşimi ara
Az önce arayanı geri ara ⇒ Beni arayanı geri ara
Sesi kökle ⇒ Sesi sonuna kadar aç
Sesi kapatıver, bebek uyuyor ⇒ Sesi kapatıver
Telefon çok bağırıyor, sesini biraz düşür ⇒ sesini biraz düşür
Müziği başlat, işe başlıyorum ⇒ Müziği başlat
Şu çalanı geç, başkası gelsin ⇒ Sonraki şarkıya geç
Ferdi Tayfur dinlemek istiyorum, aç bir tane ⇒ Ferdi Tayfur dinlemek istiyorum
Işığı aç, düştü bir şey ⇒ Işığı aç
Hava nasıl, dışarı çıkacağım ⇒ Hava nasıl
Yarın kaç derece olacak, bahçede çalışacağız ⇒ Yarın hava kaç derece
Yağmur yağıyor mu bizim orada ⇒ Yağmur yağıyor mu
Çeyrek altın kaç para, düğün var ⇒ Çeyrek altın kaç para
Kilosu kırk iki liradan elli kilo un ne tutar ⇒ elli çarpı kırk iki
Yedi bin beş yüzü üçe böl bakalım ⇒ Yedi bin beş yüz bölü üç
Yüz seksen beş artı doksan iki kaç etti ⇒ Yüz seksen beş artı doksan iki kaç eder
Bir dönüm kaç metrekare, bilmiyorum ⇒ Bir dönüm kaç metrekare
Market için üç yüz elli lira harcadım, yaz bir kenara ⇒ Not al: Market için üç yüz elli lira harcadım
Bu ay toplam gider ne kadar oldu ⇒ Bu ay ne kadar harcadım
Nöbetçi eczane hangisi bu gece ⇒ En yakın nöbetçi eczane nerede
Beni eve bırak, haritayı aç ⇒ eve yol tarifi
Yakınlarda lastikçi bul, lastik patladı ⇒ En yakın lastikçi nerede
Kek tarifine bakacağım, aç bir tane ⇒ Kek tarifi ara
Hamur yoğurma makinesi nasıl çalışır, videosunu bul ⇒ YouTube'da Hamur yoğurma makinesi nasıl çalışır ara
YouTube'da motor sarımı izlemek istiyorum ⇒ YouTube'da motor sarımı çal
Fotoğraf çekeceğim, kamerayı aç ⇒ Kamerayı aç
Galeriyi aç, dünkü resme bakacağım ⇒ Galeriyi aç
Ekranı biraz karart, gözüm yoruldu ⇒ Ekranı biraz karart
Yarın sabah yola çıkacağız, beş buçukta alarm kursana ⇒ Yarın sabah beş buçukta yola çıkacağız diye alarm kur
Bu gece geç yatacağım, sabah alarmını bir saat ileri at ⇒ sabah alarmını bir saat ileri al
Saat dörtte okuldan çocuğu alacağım, yarım saat evvelden söyle ⇒ Saat dörtte okuldan çocuğu alacağım, yarım saat önceden hatırlat
Perşembe günü ustaya para vereceğim, akılda dursun ⇒ Perşembe günü ustaya para vereceğim diye hatırlat
Her sabah tansiyon ölçeceğim, sekizde bana haber ver ⇒ Her sabah sekizde tansiyon ölçeceğim diye hatırlat
Toplantıyı yarından öbür güne kaydırdılar, ona göre değiştir ⇒ Toplantıyı öbür güne al
Yirmi dakika kestireceğim, sonra beni kaldır ⇒ Yirmi dakika sonra beni uyandır
Sen bana yarın onda vergi dairesini söyle ⇒ bana yarın onda vergi dairesini söyle
Şu numarayı kaydet bir yere, sıfır üç yüz yetmiş altı ⇒ Not al: sıfır üç yüz yetmiş altı
Depodaki un sayısı kırk iki, bunu bir yaz hele ⇒ Not al: Depodaki un sayısı kırk iki
Hatırlamam lazım, arabanın muayenesi haziranda ⇒ arabanın muayenesi haziranda, unutmayayım
Kapı ölçülerini bir yere yazmıştım, nerede o ⇒ Kapı ölçüleri nerede
Tapunun ada numarasını not etmişim, bul onu ⇒ Tapunun ada numarası neydi
Market listesine bakayım, aç ⇒ Market listesini oku
Pazardan ne alacağımı unuttum, listeyi söyle ⇒ Listeyi oku
Listeye üç kilo soğan, beş kilo patates yaz ⇒ Listeye üç kilo soğan, beş kilo patates ekle
Tarık'a cevap ver, tamam de ⇒ Tarık'a tamam yaz
Tarık'ı ara bakayım, neredeymiş ⇒ bakayım Tarık'ı ara
Tarık'a konum gönder, yolu bulamıyor ⇒ Tarık'a konumumu at
Kardeşimi arayalım, bir hâlini sorayım ⇒ Kardeşimi ara
Çok gürültü var burada, sesi yükselt ⇒ sesi yükselt
Bebek uyudu, telefonu sessize alıver ⇒ telefonu sessize al
Şarkıyı durdur, biri geldi ⇒ Şarkıyı durdur
Biraz neşelenelim, oynak bir şey çal ⇒ oynak bir şey çal
Işık lazım, feneri açıver ⇒ feneri aç
Feneri kapatmayı unutmuşum, kapat ⇒ Feneri kapat
Dışarı çıkıyorum, şemsiye alayım mı ⇒ şemsiye alayım mı
Yarın don olur mu, bitkileri içeri alacağım ⇒ Yarın hava kaç derece
Doların durumu ne, borç ödeyeceğim ⇒ Dolar kaç lira
Beş yüz liranın yüzde on sekizi ne eder, fatura keseceğim ⇒ Beş yüz liranın yüzde on sekizi ne eder
Otuz altı kere on iki kaç, hesaplayıver ⇒ Otuz altı kere on iki kaç
Bugün tüp aldım, beş yüz yirmi lira ⇒ Bugün tüpe beş yüz yirmi lira verdim
Telefona bin iki yüz lira fatura ödedim, kaydet ⇒ Telefona bin iki yüz lira fatura ödedim
Acıktım, yakında lokanta var mı ⇒ En yakın lokanta nerede
Hastaneye gideceğim, yolu göster ⇒ Hastaneye yol tarifi
Bana inverter nedir kısaca anlat ⇒ inverter nedir
Trendyol'dan iş eldiveni bakacağım ⇒ Trendyol'da iş eldiveni ara
Şu yazı ne diyor, okusana ⇒ Bu sayfayı oku
Ekranın resmini çek, birine göndereceğim ⇒ Ekran görüntüsü al
Bir önceki sayfaya dön, yanlış bastım ⇒ Geri dön
WhatsApp'a gir, gruba bakacağım ⇒ WhatsApp'a gir
Kamerayı aç da şunun resmini çekeyim ⇒ Kamerayı aç
Namaza ne kadar var, abdest alacağım ⇒ Namaza ne kadar var
Yılbaşına kaç gün kaldı, plan yapacağım ⇒ Yılbaşına kaç gün kaldı
Yarın öğleden sonra ikide sünnet düğünü var, saat birde haber ver ⇒ Yarın saat birde öğleden sonra ikide sünnet düğünü var diye hatırlat
Yarınki randevum iptal oldu, sil onu listeden ⇒ Yarınki randevum hatırlatmasını sil
Pazartesiye kadar şu işi bitirmem lazım, unutturma ⇒ Pazartesi şu işi bitirmem lazım, unutturma
Alarm sesi çok kısık, yükselt biraz ⇒ Sesi yükselt
Cam ölçüsü yüz kırka doksan, bunu kaydet ⇒ Not al: Cam ölçüsü yüz kırka doksan
Unutmadan yaz, çatıya on metre oluk lazım ⇒ Not al: çatıya on metre oluk lazım
Bir not tut, jeneratörün yağı değişti ⇒ Not al: jeneratörün yağı değişti
Bana dünkü notumu oku ⇒ Dün aldığım notlar
Kahve ile şeker alınacak, listeye ekleyiver ⇒ Listeye kahve ile şeker ekle
Bir de listeye ampul yaz, iki tane ⇒ listeye iki tane ampul ekle
Aldım hepsini, listeyi boşalt ⇒ Listeyi temizle
Nihat'a mesaj yazalım, yarın uğra diye ⇒ Nihat'a yarın uğra yaz
Nihat'ı bir çaldır ⇒ Nihat'ı ara
Ses gelmiyor hoparlörden, sesi aç ⇒ sesi aç
Şunu biraz kısar mısın, başım ağrıyor ⇒ Sesi kıs
""")
    @Test fun `rahat soz 5`() = bak("""
Bir ilahi koy, sakin olsun ⇒ Bir ilahi koy
Radyoyu kapat, uyuyacağım ⇒ Radyoyu kapat
Önümü göremiyorum, ışık yak ⇒ ışık yak
Bugün yağmur yağacak mı, çamaşır asacağım ⇒ Bugün yağmur yağacak mı
Altın düşmüş mü bugün ⇒ Altın kaç lira
Dört yüz elli bölü on beş kaç eder, söyle ⇒ Dört yüz elli bölü on beş kaç eder
Sekiz yüz lira kira gideri yaz ⇒ Masrafa Sekiz yüz lira kira ekle
Ekmek parası elli lira verdim ⇒ Masrafa elli lira ekmek ekle
Ne kadar masrafım var bu ay ⇒ bu ay ne kadar harcadım
Şeker hastanesi nerede, oraya gideceğim ⇒ Şeker hastanesi nerede
Bana bir çay bahçesi bul, yakın olsun ⇒ En yakın çay bahçesi nerede
Ekranı aşağı kaydır biraz ⇒ Aşağı kaydır
Akşama doğru yedi gibi kuzenim uğrayacak, hatırlatırsan sevinirim ⇒ akşam yedide kuzenim uğrayacak, hatırlatırsan sevinirim
Alarmı iptal edelim, yarın izin aldım ⇒ Alarmı iptal et
Ne kurmuştum ben yarına, bir bak ⇒ Yarın ne işim var
Yarınki sekiz alarmını dokuz yapar mısın ⇒ Yarınki sekiz alarmını dokuza al
Kaynak makinesi iki yüz amper, bunu bir kenara not düş ⇒ Not al: Kaynak makinesi iki yüz amper
Bak şunu yaz da kalsın, sayaç numarası dört beş altı ⇒ Not al: sayaç numarası dört beş altı
Bir şey not ettireceğim, bodrumun anahtarı dedemde ⇒ Not al: bodrumun anahtarı dedemde
Sayaç numarası kaçtı, not etmiştik ⇒ Sayaç numarası kaçtı
Geçen haftaki notlarıma bakayım ⇒ Notlarımı göster
Kıyma alınacak bir kilo, listeye atıver ⇒ Listeye bir kilo kıyma ekle
Peçete kalmamış, yaz da alalım ⇒ Listeye peçete ekle
Listede kıyma varsa sil ⇒ Listeden kıyma çıkar
Alışveriş listem ne durumda ⇒ Alışveriş listesini oku
Volkan'a sor, kaçta geliyormuş ⇒ Volkan'a yaz: kaçta geliyormuş
Müziğin sesi az, biraz aç ⇒ Sesi aç
Kapat artık şu sesi ⇒ sesi Kapat
Çalan şarkı güzelmiş, başa al ⇒ başa al
Orhan Gencebay'dan bir şarkı patlat ⇒ Orhan Gencebay'dan bir şarkı çal
Türkü aç bana, uzun hava olsun ⇒ uzun hava Türkü çal
Dışarısı zifiri karanlık, feneri yak ⇒ feneri yak
Hava bozacak mı bugün, kapıları kapatayım mı ⇒ Bugün hava nasıl
Bugün en fazla kaç derece olur ⇒ Bugün hava kaç derece
Bin dolar kaç lira tutar, araba alacağım ⇒ Bin dolar kaç lira
Altının gramı düştü mü ⇒ Gram altın ne kadar
Yüz kırk çarpı yirmi beş, söyle bakalım ⇒ Yüz kırk çarpı yirmi beş
Dün marangoza iki bin lira ödedim, kaydet ⇒ Masrafa Dün iki bin lira marangoz ekle
Karnım aç, yakında dönerci var mı ⇒ En yakın dönerci nerede
Otogara gideceğim, en kısa yol hangisi ⇒ Otogara yol tarifi
YouTube'dan kaynak videosu aç, öğreneceğim ⇒ YouTube'dan kaynak videosu aç
Ekranı kapat, şarjım az ⇒ Ekranı kapat
Bir geri git bakalım ⇒ Bir geri git
Sabah ezanı kaçta okunuyor, uyanacağım ⇒ Sabah ezanı kaçta okunuyor
Bayrama kaç gün var, bilet alacağım ⇒ Bayrama kaç gün var
Bir fıkra patlat, neşemiz yerine gelsin ⇒ Bir fıkra patlat
Yarın sabah pazara gideceğim, yedi buçukta uyandırıver ⇒ Yarın sabah yedi buçukta beni uyandır
Şu çorbanın altını on beş dakika sonra kısacağım, söyle bana ⇒ On beş dakika sonra çorbanın altını kısacağım diye hatırlat
Bugün beşte Levent'le buluşacağım, dört buçukta dürt beni ⇒ Bugün beşte Levent'le buluşacağım, dört buçukta hatırlat beni
Kira günü ayın yedisi, her ay hatırlat ⇒ Her ayın yedisinde kira günü diye hatırlat
Sabahları altıda kalkıyorum artık, alarmı ona göre kur ⇒ Her sabah altıda beni uyandır
Öbür gün hastane randevum var saat on birde, sakın unutturma ⇒ Öbür gün hastane randevum var saat on birde, unutturma
Yarına ne kurduysam göster ⇒ Yarın ne işim var
Kompresörün basıncı sekiz bar, kaydet dursun ⇒ Not al: Kompresörün basıncı sekiz bar
Levent'in tişört bedeni large, yaz bir köşeye ⇒ Not al: Levent'in tişört bedeni large
Geçen yazdığım nota bir şey ekleyeceğim, aç onu ⇒ Son notu aç
Domates al, salatalık al, listeye yaz bunları ⇒ Listeye domates, salatalık ekle
Çay şeker bitti, listeye geçir ⇒ Listeye çay şeker ekle
Listemde neler kalmış söyle ⇒ Listeyi oku
Ekmeği aldım, üstünü çiz ⇒ Listeden ekmeği çıkar
Levent'i ara, hoparlöre ver ⇒ Levent'i ara
Annemi ara, merak etmesin ⇒ Annemi ara
Kim aramış beni, bir bak ⇒ Kim aramış beni
Telefonun sesi kapalı kalmış, aç ⇒ Sesi aç
Sesi iyice kıs, çocuk uyuyor ⇒ Sesi iyice kıs
Neşeli bir şarkı aç, temizlik yapacağım ⇒ Neşeli bir şarkı aç
Ahmet Kaya çalsın ⇒ Ahmet Kaya çal
Müzik yeter, kapat ⇒ Müziği kapat
Feneri aç, kontör sayacına bakacağım ⇒ Feneri aç
Elektrikler gitti, ışık yak ⇒ ışık yak
Yarın hava nasıl, araba yıkatayım mı ⇒ Yarın hava nasıl
Euro kaç para, bir bak hele ⇒ Euro kaç para
On sekiz koli, kolisi yirmi dört, toplam kaç ⇒ On sekiz çarpı yirmi dört
Bu ay yakıta ne gitti ⇒ Bu ay yakıta ne kadar harcadım
Yakında ATM var mı, para çekeceğim ⇒ En yakın ATM nerede
Ilgaz'a yol tarifi ver, kar varmış ⇒ Ilgaz'a yol tarifi ver
Kaynakçı maskesi fiyatlarına bak bakalım ⇒ Kaynakçı maskesi fiyatlarına bak
YouTube'da baklava yapımı aç, hanım izleyecek ⇒ YouTube'da baklava yapımı aç
Geri çık şuradan ⇒ Geri dön
Akşam ezanına ne kaldı ⇒ Akşam ezanına ne kadar kaldı
Bugün ayın kaçı, unuttum ⇒ Bugün ayın kaçı
Yarım saat sonra çamaşırı asacağım, haber ver ⇒ Yarım saat sonra çamaşırı asacağım diye hatırlat
Hafta içi altı buçukta kalkıyorum, alarmı ona göre ayarla ⇒ Hafta içi her gün altı buçukta beni uyandır
Üç çuval, çuvalı dokuz yüz lira, hepsi ne kadar ⇒ Üç çarpı dokuz yüz
Yarın öğlen ikide bankaya uğrayacağım, bir saat kala söyle ⇒ Yarın öğlen ikide bankaya uğrayacağım, bir saat önceden hatırlat
Üç gün sonra kargo gelecek, aklında olsun ⇒ Üç gün sonra kargo gelecek diye hatırlat
Alarm yedide çalmasın, yedi buçukta çalsın ⇒ Yedi alarmını yedi buçuğa al
Sabahki alarmı yarım saat ileri al, geç yattım ⇒ Sabah alarmını yarım saat ertele
Dişçi hatırlatmasını haftaya at ⇒ Dişçi hatırlatmasını haftaya al
Kurduğum bütün alarmları kapat, izne çıkıyorum ⇒ Bütün alarmları kapat
""")
    @Test fun `rahat soz 6`() = bak("""
İlacı içtim, bir daha hatırlatma ⇒ İlacı hatırlatmasını sil
Tamam içtim ilacı ⇒ İlacı içtim
Aklıma bir fikir geldi, yaz çabuk, tezgâhı sola alalım ⇒ Not al: tezgâhı sola alalım
Notlarıma bak bakalım, boya kodu neydi ⇒ boya kodu neydi
Son notu sil, yanlış oldu ⇒ Son notu sil
İki kilo soğan, bir kilo biber, yarım kilo da maydanoz ekle listeye ⇒ Listeye İki kilo soğan, bir kilo biber, yarım kilo da maydanoz ekle
Listeden soğanı sil, evde varmış ⇒ Listeden soğanı sil
Listeyi temizle, hepsini aldık ⇒ Listeyi temizle
Alışverişe çıkıyorum, listeyi aç ⇒ Listeyi oku
Orhan'a mesaj, akşam yemeğe gel de ⇒ Orhan'a akşam yemeğe gel de yaz
Beni en son kim aradıysa onu ara ⇒ Beni arayanı geri ara
Orhan'ı WhatsApp'tan ara, görüntülü olsun ⇒ Orhan'ı WhatsApp'tan ara
Sessize al telefonu, toplantıya giriyorum ⇒ Telefonu sessize al
Bir saat sessize al, uyuyacağım biraz ⇒ Bir saat sessize al
Zil sesini kapat, titreşim de olmasın ⇒ Telefonu sessize al
Türk sanat müziği aç, rakı içiyoruz ⇒ Türk sanat müziği aç
Bir önceki şarkıya dön, güzeldi ⇒ Bir önceki şarkıya dön
Videoyu durdur, telefon çalıyor ⇒ Videoyu durdur
Işığı söndür, uyuyorum ⇒ Işığı söndür
Ekranı biraz aydınlat, göremiyorum ⇒ Ekranı biraz aydınlat
İnterneti kapat, paketim bitiyor ⇒ İnterneti kapat
Şarjım kaçta kaldı ⇒ Şarjım kaç
Hafta sonu Ilgaz'da kar yağacak mı, kayağa gideceğiz ⇒ Hafta sonu Ilgaz'da kar yağacak mı
Çeyrek altın ne kadar olmuş, takı alacağız ⇒ Çeyrek altın ne kadar olmuş
Yüz euro kaç lira yapıyor şimdi ⇒ Yüz euro kaç lira
Dokuz yüz elliyi üçe böl, kişi başı ne düşüyor ⇒ Dokuz yüz elliyi üçe böl
Bugün üç yüz lira çay parası verdim, yaz ⇒ Masrafa Bugün üç yüz lira çay ekle
Bu ay ne kadar masraf yapmışım, bir topla ⇒ Bu ay ne kadar masraf yapmışım
Eczane açık mı şimdi, en yakını nerede ⇒ En yakın eczane nerede
Eve nasıl giderim buradan ⇒ Eve yol tarifi
Kaynak elektrodu çeşitlerine bak internetten ⇒ Kaynak elektrodu çeşitleri ara
Bu sayfayı bana oku, gözlüğüm yok ⇒ Bu sayfayı oku
Aşağı in, devamını göster ⇒ Aşağı kaydır
Asistan, sen ne iş yaparsın ⇒ Neler yapabiliyorsun
Yarın sabah erkenden yola çıkacağım, beşte kaldır beni ⇒ Yarın sabah beşte beni uyandır
Öğleden sonra dörtte muhasebeci gelecek, aklımda olsun ⇒ Öğleden sonra dörtte muhasebeci gelecek diye hatırlat
Çarşamba günü doktorum var saat üçte, bir gün önceden söyle ⇒ Çarşamba günü doktorum var saat üçte, bir gün önceden hatırlat
Bu akşamki toplantı iptal oldu, sil onu ⇒ Bu akşamki toplantı hatırlatmasını sil
Hatırlatmalarımda ne var bir göreyim ⇒ Hatırlatmalarımı göster
Su sayacı dört bin iki yüz otuz, yaz bunu kenara ⇒ Not al: Su sayacı dört bin iki yüz otuz
Şifreli dolabın anahtarı çekmecede, unutmayayım diye yaz ⇒ Not al: Şifreli dolabın anahtarı çekmecede
Listeye bir şey ekleyeceğim, tuz ile karabiber ⇒ Listeye tuz, karabiber ekle
Bulaşık deterjanı da lazım, onu da ekle ⇒ Listeye bulaşık deterjanı ekle
Yoğurdu unuttuk, listeye koy ⇒ Listeye yoğurt ekle
Selim'e bir mesaj at da akşam erken gelsin ⇒ Selim'e akşam erken gelsin yaz
Selim'e deki yarın işe gelmesin ⇒ Selim'e yarın işe gelmesin yaz
Selim'i arayalım bakalım ⇒ Selim'i ara
Az önce arayan kimdi ⇒ Kim aramış beni
Telefonu biraz sesli yap, duymuyorum ⇒ Sesi aç
Müziğin sesini kıs, konuşamıyoruz ⇒ Müziğin sesini kıs
Kuran aç, dinleyelim ⇒ Kuran çal
Radyo aç, haber dinleyeceğim ⇒ Radyo aç
Neşet Ertaş'tan bir şeyler çal ⇒ Neşet Ertaş çal
Sonraki şarkıya geç, bu güzel değil ⇒ Sonraki şarkıya geç
Feneri kapat artık ⇒ Feneri kapat
Bugün dışarısı soğuk mu, ne giyeyim ⇒ Bugün dışarısı soğuk mu
Bu hafta yağış var mı, çatıyı yaptıracağım ⇒ Bu hafta yağış var mı
Dolar yükselmiş diyorlar, kaç oldu ⇒ Dolar kaç lira
Seksen beş liradan yüz yirmi tane, ne tutar ⇒ Seksen beş çarpı yüz yirmi
Bin beş yüzü dört kişi bölüşeceğiz, kaçar lira düşer ⇒ Bin beş yüz bölü dört
Elektrikçiye iki bin verdim bugün, kaydet ⇒ Masrafa bugün iki bin elektrikçi ekle
Bu hafta neye ne kadar harcadım ⇒ Bu hafta ne kadar harcadım
Yakında lastikçi var mı, lastik patladı ⇒ En yakın lastikçi nerede
En yakın hastaneye götür beni ⇒ En yakın hastane nerede
Ekranda yazanı oku bana ⇒ Bu sayfayı oku
Ekranın resmini çek, lazım olacak ⇒ Ekran görüntüsü al
WhatsApp'ı aç, mesajlara bakacağım ⇒ WhatsApp'ı aç
Şunu geri al, yanlış yaptın ⇒ Geri al
Saat kaç oldu, geç kaldık mı ⇒ Saat kaç oldu
Bugün günlerden neydi ⇒ Bugün günlerden ne
Öğle arasında kargocuya uğramam gerek, on ikiyi çeyrek geçe dürtüver ⇒ Öğle arasında kargocuya uğramam gerek, on ikiyi çeyrek geçe hatırlat
Dokuzdaki toplantıyı on bire çektiler ⇒ Dokuzdaki toplantıyı on bire al
Bakkalın listesinde neler var ⇒ Bakkalın listesini oku
Bugün pazarda dört yüz lira bıraktım, masrafa geç ⇒ Masrafa Bugün dört yüz lira pazar ekle
Kargoya yüz seksen verdim, işle ⇒ Masrafa yüz seksen kargo ekle
Hava soğuyacakmış diyorlar, yarın kaç derece ⇒ yarın kaç derece
Hüseyin'e ulaş, malı ne zaman getiriyor sor ⇒ Hüseyin'e malı ne zaman getiriyor sor yaz
Kamil'i ara, geldi mi öğrenelim ⇒ Kamil'i ara
Telefon bağırıyor, sesini alçalt ⇒ sesini alçalt
Ekran gözümü alıyor, kısar mısın ⇒ Ekran gözümü alıyor, kıs
Bluetooth'u aç, kulaklık bağlayacağım ⇒ Bluetooth'u aç
Zeki Müren'den bir şey aç, keyfimiz yerine gelsin ⇒ Zeki Müren çal
Bu şarkıyı geç, başka çal ⇒ Sonraki şarkıya geç
Şu videoyu iki dakika geri al, kaçırdım ⇒ videoyu iki dakika geri al
Yakınlarda açık lokanta bul, acıktık ⇒ En yakın lokanta nerede
En yakın benzinliğe nasıl gideriz ⇒ En yakın benzinlik nerede
Kastamonu'ya gideceğim, yolu aç ⇒ Kastamonu'ya yol tarifi
WhatsApp'a gir, gelen var mı bakayım ⇒ WhatsApp'a gir
Bugün ayın kaçı, senet günü mü ⇒ Bugün ayın kaçı
İftara kaç dakika var, sofrayı kuracağım ⇒ İftara kaç dakika var
""")
    @Test fun `rahat soz 7`() = bak("""
Resmini al ekranın, ustaya göstereceğim ⇒ Ekran görüntüsü al
Bir dakika tut, çay demleniyor ⇒ Bir dakika tut
Yarım saatlik sayaç kur, hamur dinlensin ⇒ Yarım saatlik sayaç kur
Bana bir şey anlat da güleyim ⇒ Fıkra anlat
Tansiyonum on üç sekiz çıktı, yaz bir kenara ⇒ Not al: Tansiyonum on üç sekiz çıktı
Bir buçuk saat sonra makineyi kapat diye dürt beni ⇒ Bir buçuk saat sonra makineyi kapat diye hatırlat beni
Yarına kurduğum hatırlatmayı cumaya at ⇒ Yarına kurduğum hatırlatmayı cumaya al
Zeytin bitmek üzere, listeye ilave et ⇒ Listeye zeytin ekle
Listeden sabunu düş, aldık onu ⇒ Listeden sabunu çıkar
Bana alınacakları say bakayım ⇒ Listeyi oku
Yirmi üç bin beş yüzden dört bin iki yüz düşersek ⇒ Yirmi üç bin beş yüz eksi dört bin iki yüz
Yarın üşür müyüm, mont alayım mı ⇒ Yarın üşür müyüm
Antalya'da havalar nasıl, tatile gideceğiz ⇒ Antalya'da havalar nasıl
Emre'ye de ki kapıyı kilitlesin ⇒ Emre'ye kapıyı kilitlesin yaz
Osman'a haber uçur, yola çıktık ⇒ Osman'a yola çıktık yaz
Servisçiyi ara, neredeymiş ⇒ Servisçiyi ara
Kısık bu ses, biraz aç ⇒ Sesi aç
Televizyon izliyorum, telefonu sessize alsana ⇒ telefonu sessize al
Son ses aç şu müziği ⇒ Sesi sonuna kadar aç
Wi-Fi'yi kapat aç bir ⇒ Wi-Fi aç
Kadınlar için oyun havası koy, düğün var ⇒ Kadınlar için oyun havası koy
Müslüm Baba çal da efkârlanalım ⇒ Müslüm Baba çal
Müziğe ara ver ⇒ Müziği durdur
Baştan çal şu türküyü ⇒ Şarkıyı başa al
Trendyol'da ayakkabı bak, kırk üç numara ⇒ Trendyol'da ayakkabı bak
Bana hastanenin yolunu tarif et ⇒ hastane yol tarifi
Mehmet'in dükkânına nasıl giderim ⇒ Mehmet'in dükkânına yol tarifi
Mesajlarımı aç da bakayım ⇒ Mesajlarımı aç
Fotoğraflara bakacağım, galeriyi açıver ⇒ Galeriyi aç
Yatsı okundu mu, kaçta okunuyor ⇒ Yatsı ezanı kaçta
Haberleri oku bana, dinleyeyim ⇒ Haberleri oku
On dakikalık süre tut, çay demlendi mi bakacağım ⇒ On dakikalık süre tut
Bana bir fıkra daha anlat ⇒ Fıkra anlat
Tamam, bu kadar yeter, kapat ⇒ Kapat
Biraz yukarı çık sayfada ⇒ Yukarı kaydır
""")
    @Test fun `dokunulmaz`() = bak("""
Yarım saat sonra çamaşırı asacağım, unutturma
Yarın ne işim var benim
Bu hafta neler var, hatırlatmalarıma bir bak
Hangi alarmlar kurulu şu an
Sabah yedideki alarmı yedi buçuğa al
Beni yarın yedide değil sekizde kaldır
Her sabah altıda uyandır beni, hafta sonu hariç
Hafta içi her gün saat sekizde ilacımı hatırlat
Her ayın beşinde kirayı hatırlat bana
Her cuma öğlen on ikide camiye gideceğimi hatırlat
Ayın on beşinde elektrik faturası var, hatırlat
Doğum günü var ayın yirmisinde, unutmayayım
Ali'ye mesaj at, geç kalacağım de
Ali'ye yaz, on dakikaya oradayım
Ali'ye söyle malları getirsin
Ali'ye WhatsApp'tan yaz, nerede kaldın
Ali'yi bir arasana
Selim ustayı ara
YouTube'da Orhan Gencebay çal
Sesi sonuna kadar aç
Hava nasıl olacak yarın, yağmur var mı
Dolar kaç para olmuş
En yakın eczane nerede
Elli kere on sekiz kaç eder
Yüz elli liranın yüzde yirmisi ne kadar
On iki çuval un sekiz yüz elliden ne eder
Bu ay ne kadar harcadım
Şu fotoğrafı bana yazıya çevir
Şunu Türkçeye çevir
Buradaki numarayı ara
Şarjım ne kadar kaldı
Wi-Fi'yi kapat
Ekran görüntüsü al
Instagram'ı aç
Trendyol'da çelik raf bak
Kargom nerede kaldı
Saat kaç oldu
Bugün günlerden ne
İftara ne kadar var
Ezan kaçta okunacak
Sus artık
Yanlış anladın, öyle demedim
Tamam kapat
Son notumu sil
Un ile ilgili notlarımı göster
Notlarımı yazdır
Şu tabloyu Ali'ye gönder
Altıda uyandır beni, yola çıkacağım
Beni saat altıda kaldır, uçağım var
Akşam sekizde maç var, haber ver bana
Akşam sekizde maç var, kaçırmayayım
Yemekten sonra ilaç içecektim, hatırlat
Makine çalışıyor, bir saat sonra bakayım, hatırlat
Pazartesi günü sabah vergi dairesine gideceğim, hatırlat bana
Çarşamba günü öğleden sonra ikide usta gelecek, bana hatırlat
Ayın yirmi beşinde maaşlar yatacak, bir gün önce haber ver
Cumartesi günü düğün var akşam yedide, unutmayalım
Alarmı kur sabah altı buçuğa
Üçteki hatırlatmayı dörde al
Son notuma şunu ekle, vida da lazım
Sütü aldım, listeden sil
Ekmeği aldım işaretle
Listeye domates salatalık biber ekle
Selim'e bir mesaj at, yoldayım de
Selim'e söyle, akşam bize gelsinler
Selim'e haber ver, toplantı iptal
Selim'i ara, açmazsa mesaj at
Kardeşime yaz, doğum günün kutlu olsun
Anneme mesaj yaz, eve geç geleceğim de
Usta Kemal'e WhatsApp'tan ses kaydı atacağım, aç
Selim'le olan konuşmayı aç
Son arayan kimdi
Cevapsız çağrı var mı
Sıradaki şarkıya geç
Yarın mont giyeyim mi
Yüzde on sekiz KDV ekle bin liraya
On iki bin lirayı üç taksite böl
Ahmet bana iki yüz lira getirdi, not al
Rulman fiyatlarına bir bak
Bu yazıyı kopyala
Şu sayfayı bana özetle
Ana ekrana dön
Bu uygulamayı kapat, başka bir şey aç
Neler yapabiliyorsun sen
Seni nasıl kapatacağım
Alarmı bir saat ileri al, geç yattım
Orhan'a yaz bakalım, yarın kaçta geliyormuş
Dışarısı kaç derece, üşür müyüm
Yedi yüz elliye yüzde on ekle, ne yapar
Yüz yirmi santim kaç metre eder
Bu hafta ne kadar para harcamışım ben
Sahibinden'e gir, ikinci el buzdolabı ara
YouTube'a gir, motor tamiri videosu bul
Burada İngilizce yazıyor, Türkçesi ne
Bu sayfayı geri al, yanlış bastım
Dükkânı kapatırken fırını kontrol et diye hatırlat, akşam dokuzda
Kasım ayında mı ödüyorduk vergiyi, bir baksana notlara
Yarın sabahın köründe kalkacağım, beşte çaldır alarmı
Kırk beş dakika sonra çayı ocaktan al de bana
Gece ikide su deposu dolacak, uyandır beni
Her pazartesi sabah sekiz buçukta toplantımız var, haber et
Doktorun verdiği hapı akşam yemeğinden sonra sekizde içeceğim, hatırlat
Alarmı kurmuş muyum ben yarına
Bütün hatırlatmaları göster bana bir bakayım
Ekmek, süt, bir de çay alacağım, listeye geçir
Mustafa'ya bir selam yaz, nasılsın de
Eşime haber ver, geç kalacağım
Mustafa aradı mı bugün
Bana rehberden Mustafa'nın numarasını bul
Radyo aç bana, haber dinleyeceğim
İki yüz elli çuvalı on iki kişi taşırsa kişi başı kaç düşer
Elli metrekareye kaç fayans gider, altmışa altmış
Hamur neden kabarmaz, araştır bakalım
Buzdolabı motoru fiyatı ne kadardır acaba
Google'dan araştır, asenkron motor nasıl çalışır
Bu yazıyı büyüt, göremiyorum
Akşam yedide iftar var, ondan yarım saat önce haber ver
Yarın saat üçte bankada randevum var, iki saat önceden hatırlat
Pazar günü annemlere gideceğiz, cumartesi akşamı hatırlat
Dört saatte bir ilaç alacağım, hatırlat bana
Sabah alarmım kaçtaydı benim
Bir daha beni böyle erken uyandırma
Şunu yazıver, motor kayışı on yedi milim
Hemen not al unutmayayım, Hakan'ın borcu üç bin lira
Kombinin basıncı kaç olacaktı, yazmıştım
Domates, biber, patlıcan al listeye yaz
Hakan'a yazsana, toplantı kaçtaydı
Bugün iki yüz lira benzin aldım, masrafa ekle
Bu ay benzine ne kadar para vermişim
İnternetten bak bakalım, küfe kaç para
Haberlere bak, ne olmuş bugün
Bu ne diyor, Türkçeye çevirsene
Aşağı kaydır
Aşağı in
Şu saatte ilaç var diye her gün dokuzda hatırlat
Alarm kurulu mu bir kontrol et
Aklında kalsın, yedek anahtar çekmecede
Boya kaç kova lazımdı
Bana hareketli bir şeyler çal
Radyoda haberler var mı, aç
İnternetim yok galiba, kontrol et
Euro kaçtan bozuluyor
Akşama annemi aramam lazım, unutturma
İki gün sonra kargo gelecek, evde olayım, hatırlat
Tuvalet kâğıdı azalmış, onu da listeye ilave et
Sabun aldım, listeden silebilirsin
Tarık'a yaz, malı yarın getirsin
Tarık'a bir yazıver, iki koli fazla olsun
Üç buçuk saat kaç dakika eder
Geçen ay ne kadar masraf yapmışız
Otobüs garına yürüyerek kaç dakika
Elektrik panosu nasıl bağlanır, bir araştır
Letgo'da ikinci el kompresör ara
Bu İngilizce ne demek
Cumartesi sabahı erken kalkmam gerek, altı buçuğa kur alarmı
Bana her akşam yatmadan önce kapıyı kontrol etmemi hatırlat, on birde
Öğlen ilacımı içmeyi unutuyorum, her gün on ikide söyle
Saat başı su içmem lazım, hatırlat bana
Annemin doğum günü ocağın onunda, bir gün önceden haber ver
Hatırlatmaları bir göstersene, neler varmış
Aldığım borcu yazayım, Nihat'tan iki bin lira
Cam ölçüsünü nereye yazmıştım
Çatıya kaç metre oluk lazımdı
Listede kaç şey var
Nihat'a yaz ki akşam maçı izleyelim
Nihat'a sesli mesaj at
Eşime yaz, ekmek alsın gelirken
Müslüm Gürses'ten Affet'i çal
Hava kaç derece dışarısı
Yirmi beş dolar kaç lira ediyor
Yetmiş kilo unu yirmi beşerlik çuvala koysam kaç çuval olur
Ankara kaç kilometre
Mantarlı pilav nasıl yapılır
Asenkron motor devir hesabı nasıl yapılır, araştır
Hepsiburada'ya gir, süpürge bak
YouTube'da kaynak nasıl yapılır diye arat
Maç kaç kaç
Şu sayfayı bana kısaca özetle
Buradaki yazıyı not al
Bunu Mehmet'e gönder
Instagram'ı kapat, gözüm yoruldu
Ne diyordum ben, bir önceki notu aç
Yarın sabah altıda servise bineceğim, beşi yirmi geçe uyandır
İki dakika sonra bana ses ver, yumurta kaynıyor
Çarşamba öğlen için berber randevusu aldım, on ikide, aklımda dursun
Her on beş günde bir filtre temizlenecek, hatırlat
Bu akşamki maçı unutmayayım, sekiz buçukta başlıyor
Bodrumun anahtarı kimdeydi
Listeye kola fanta soda ekle
Volkan'a yaz, faturayı atsın bana
Volkan'a akşam sekizde görüşelim yaz
Volkan'ı arar mısın bir
Volkan'a mesaj at, telefonuma bakamadım de
Doksan dokuz liradan on iki tane kaç para
Altı ay kaç gün eder
Kasaptan dört yüz seksen liralık et aldım, masrafa yaz
Bu hafta masraf ne durumda
Bana evin yolunu göster
Trafo nasıl çalışır, bir araştırıver
Dolma kaç dakikada pişer
Amazon'da sıcak silikon tabancası ara
Bu sayfada ne anlatıyor
Şunu paylaş, Volkan'a gitsin
Cumaya düğün var, takım elbiseyi temizleyiciden al diye perşembe hatırlat
Bugünkü hatırlatmaları sil, hepsi bitti
Pazar alarm çalmasın
Aklıma gelmişken, depoya raf lazım, not al
Kompresör kaç bardı
Levent'in bedeni neydi
Market listesini Levent'e gönder
Levent'e söyle, anahtarı paspasın altına koysun
Levent'e yaz, müsait misin
Levent'e mesaj at, geldim kapıdayım
Çankırı'da kar var mı
Üç bin dört yüz ellinin yarısı kaç
Kırk derece kaç fahrenhayt
Lastikçiye altı yüz verdim, masrafa yaz
Geçen hafta ne kadar para harcadım
Kombi neden su akıtır, bir bak
Sahibinden'de ikinci el jeneratör var mı bak
Bu sayfada fiyat ne yazıyor
Ekrandakini Levent'e gönder
Bana bilmece sor
Akşam ezanında haber ver bana, iftarlık alacağım
Pazartesi sabahı ilk iş vergi dairesini arayacağım, hatırlatırsın
Bugün altıda işim var, beşe çeyrek kala hatırlat
Her cuma öğleden sonra ikide tartıyı kontrol edeceğim, hatırlat
Karpuzcunun numarasını yazayım, not et
Dün akşam ne not almıştım
Şu notu yıldızla, lazım olacak
Orhan'a söyle, yarım saate oradayım
Orhan'a yaz, bugün gelmesin
Cevapsız arama var mı
Sesi yarıya indir
Yarın yağmur yağarsa haber ver
İki bin liranın yüzde on sekizi ne kadar
Kırk iki bin dört yüzden on yedi bin çıkınca ne kalıyor
Ankara kaç saat sürer arabayla
Güneş kaçta batıyor bugün
Yılbaşına kaç gün kaldı
Şu yazıyı kopyala, Orhan'a atacağım
Bir saate kadar fırını kapatmam lazım, hatırlatıver
Ayın on beşinde vergi yatacak, unutturma
Yarın kaçta kalkacağım, alarm kaça kurulu
Doğum günü var yirmi ocakta, Selim'in, not et
Tezgâhın boyu kaç metreydi, yazmıştım
Su sayacı kaçtı
Listede kaç şey kaldı
Selim'e yaz, ekmek al gelirken
Eşimi ara, açmazsa mesaj at
Kaç derece dışarısı
Yetmiş beşin yüzde kırkı kaç
Kastamonu yolu kaç kilometre
Jeneratör fiyatı ne kadar, bir araştır
Karaciğer yağlanmasına ne iyi gelir, bak
YouTube'dan kazan temizliği videosu bul
Trendyol'da iş eldiveni bak
Hesap makinesini aç
Dün ne yapmıştım, bir bak
Yarın sekizde servis kapıda olacak, yediye alarm koy
Akşama misafir var, altıda çayı demlemeyi söyle bana
Bana kırk dakika sonra fırına bak de
Cumartesi günü saat on birde nikâh var, cuma akşamından uyar
Her pazartesi sabah dokuzda kasayı say diye haber et
İlaç saatim gelince söylersin, akşam dokuz
Yarın yedi buçuktaki alarmı kaldır, izinliyim
Bütün hatırlatmalar silinsin, temiz başlayalım
Bugün daha ne işim kalmış
Haftaya hangi işlerim var
Kilerin kilidi yeni alındı, anahtar mavi kutuda, bunu unutma
Şunu geçir deftere, kayış numarası altmış iki on
Usta malzemeyi salı getirecekmiş, not düşüver
Geçen kaydettiğim boya markası neydi
Terazinin garantisi ne zaman bitiyordu, bir bakıver notlara
Kayışla ilgili yazdıklarımı çıkar bana
Bulgur tükenmiş, mercimek de az kalmış, listeye al onları
Alışverişe giderken unutmayayım, çöp poşeti lazım
Listeye üç paket makarna at, bir de salça
Peyniri aldım, silebilirsin
Tuz varmış evde, listeden düş onu
Yirmi litre mazot koydum, bin lira tuttu
Bu hafta cebimden ne kadar çıktı
Mazota bu ay kaç para vermişim
Üç yüz altmışı yirmi dörde bölsek ne çıkar
Tanesi on iki buçuktan seksen ekmek ne kadar tutar
Beş bin liraya yüzde on beş zam gelse kaç olur
Yedi kişiyiz, hesap iki bin yüz geldi, adam başı kaç
Yüz elli dolar bugün kaç para
Altın ne âlemde bugün
Pazar günü pikniğe gideceğiz, yağar mı
Oğluma yaz, okuldan çıkınca dükkâna uğrasın
Murat ustaya söyle yarın sabah erken gelsin
Ayşe'ye doğum günün kutlu olsun diye mesaj at
Dükkânı ara, açmıyorlarsa ben giderim
Beni arayan numara kimmiş, geri dön ona
Müziğin sesi az geliyor, aç biraz daha
Toplantıya giriyorum, telefon çalmasın
Merdiven karanlık, ışık tut
Işığı kapatabilirsin, buldum
Çalmasın artık bu müzik
Az önceki şarkıyı bir daha çal
YouTube'dan rulman nasıl değişir onu bul
Sahibinden'e gir, ikinci el hamur makinesine bak
Google'dan bak bakalım, karbonat neyle sökülür
Hesap makinesini açsana, bir şey hesaplayacağım
Saat kaç olmuş, ezan okundu mu
Ramazan'a ne kadar kaldı
Şarjım yetecek mi, kaç kalmış
Şu ekranda yazanı bana sesli oku
Bugün neler olmuş memlekette
Fenerbahçe maçı kaç kaç bitti
Son yazdığım nota bir de fiyatını ekle, iki yüz lira
Eve götür beni
Pazartesi günü altıda kalkmam gerekiyor, alarmı hazırla
Yirmi dakikaya kadar beni kaldır, biraz uzanayım
Yarın annemin randevusu var hastanede, saat dokuz buçukta, unutmayalım
Elektrik faturasının son günü ayın yirmisi, iki gün önceden hatırlatıver
Akşam eve giderken ekmek alacağım, yedide çağrıştır bana
Bugün akşam sekizde veli toplantısı var, not et de unutmayayım
Sabahki alarm on dakika geç çalsın
Perşembeki dişçiyi iptal et, gidemiyorum
Bu akşam ne vardı benim
Alarm kurulu mu yarına
Yeni sözleşme mart sonuna kadar geçerli, unutmamak için yaz
Buzdolabının garantisi iki yıl, kaydet bir yere
Kısa bir not, hortumun çapı yirmi milim
Misafir odasının ölçüsü üçe dört, bunu tut aklında
Hortumun çapı kaçtı bizim
Garantiyle ilgili not vardı, göster
Marketten alınacaklara peçete ile sabun yaz
Alışveriş listemi sıfırla
Lastik tamirine iki yüz elli verdim az önce
Dün akşam yemeğe dokuz yüz lira ödemiştik, ekle giderlere
Geçen ay toplam ne kadar masrafım olmuş
Bu ay ekmeğe ne harcamışız
Dört yüz seksenin üçte biri ne eder
Kırk beş kilo un, kilosu yirmi iki lira, ne eder
İki yüz elli euro ne kadar yapar bizim parayla
Sterlin kaç oldu
Kızıma mesaj at, beni arasın müsait olunca
Ahmet Bey'e yaz, faturayı gönderdim
Teyzemi bir arayıver
Lambayı yakıver, göremiyorum
Çok parlak bu ekran, gözüm yandı
YouTube'da çocuklar için masal aç
Netflix'i aç, film izleyelim
İnternetten bak, buğday fiyatı ne olmuş
Buralarda çay içecek yer var mı
Haftanın hangi günündeyiz
Bayrama kaç gün var
Pilim kaçta, bitiyor mu
Otuz saniye say
Yanlış yazdın, geri al onu
Selim'e yaz, telefonun sesini kapat uyuyacağım
Not al: telefonun sesini kapat, uyuyacağım
Selim'e geliyorum de
Listeye süt ekle
Yarın sabah yedide beni uyandır
Selim'e yaz listeyi unutma, süt bitti
Claude'a sor, hamur neden ekşir
Yarın dokuzda bankaya git diye hatırlat
Selim'i ara
Feneri aç, sesi kapat
WhatsApp'ı aç, Selim'e geliyorum yaz
Bu akşam ne yapsam
Neden uyuyamıyorum, bilmiyorum
Hayat nasıl gidiyor
Ekmek neden bayatlar, araştır
Selim'e mesaj at, evde yumurta kalmamış listeye yaz
Yarın sekizde ve dokuzda ilacımı hatırlat
Müziği kapat, ışığı da kapat
Bir şey soracağım, Türkiye'nin en yüksek dağı hangisi
Yanlış anladın, listeye değil nota ekle
Son notu sil
Masrafları göster
Toplantı kaçtaydı
Tamam, sağ ol
Evet
Hayır, istemiyorum
""")
    /** Yanlış saate ya da yanlış kişiye giden sözler: sonuçlarına da bakılır. */
    @Test fun `sonuc dogru`() { fun i(m: String) = Isler.coz(Zincir.temizle(y(m)), s)
        fun k(m: String) = (i(m) as Is.Kur).l.joinToString { it.zaman!!.saatYazi + " " + it.metin }
        assertEquals("08:00 Dişçi", k("Yarın sekiz gibi dişçiyi hatırlat")); assertEquals("18:00 Eve gideceğim", k("Beni akşam altı gibi bir dürt, eve gideceğim")); assertEquals("06:00 Uyanma vakti", k("Yarın beni erkenden uyandır, altı olsun")); assertEquals("12:00 Selim gelecek", k("Yarın öğlen on ikide Selim gelecek, aklımda olsun"))
        assertEquals("yumurta", (i("Evde yumurta kalmamış, alışveriş listesine yaz") as Is.NotaEkle).metin); assertTrue(i("Sabahki alarmı kapat, tatil yarın") is Is.Sil); assertTrue(i("Yarın alarm çalmasın, izinliyim") is Is.Sil); assertEquals("Anahtar komşuda kaldı", (i("Şunu bir kenara yaz, anahtar komşuda kaldı") as Is.Not).metin) }
    @Test fun `gece mi gunduz mu`() { val a = An(An.gunNo(2026, 12, 28), 20 * 60 + 50)
        fun z(m: String) = (Isler.coz(Zincir.temizle(y(m)), a) as Is.Kur).l.single().let { Rahat.gunduz(it, m)?.saatYazi }
        assertEquals("15:00", z("Saat üçte okuldan çocuğu alacağım, hatırlat")); assertNull(z("Gece üçte su deposuna bakmayı hatırlat")); assertNull(z("Sabah beşte ekmeği çıkar diye hatırlat")); assertNull(z("Yedide çöpü çıkar diye hatırlat")); assertNull(z("Üçte beni uyandır")) }
    /** «Ne zaman?» sorusunun cevabı da rahat söylenir; saat kaybolursa hatırlatma yanlış vakitte çalar. */
    @Test fun `ne zaman cevabi`() { val a = An(An.gunNo(2026, 12, 28), 20 * 60 + 50)
        for ((m, b) in listOf("sekiz gibi" to "08:00", "Yarın sekiz gibi" to "08:00", "Yarın akşama doğru altı gibi olsun" to "18:00", "akşam yedi gibi" to "19:00", "dokuz buçuk gibi" to "21:30", "Sekiz." to "08:00", "yarın sekiz" to "08:00", "8 buçuk" to "08:30", "yarın saat 7" to "07:00", "gece on iki" to "00:00", "akşam on ikide" to "00:00", "bir saat sonraya" to "21:50", "yarın 10.15" to "10:15", "salı günü 14:30" to "14:30", "yarın akşama" to "19:00", "cumaya" to "09:00", "sabah 7 gibi" to "07:00", "yarın öğleden sonra üç gibi" to "15:00")) (Isler.birlestir("Dişçiyi hatırlat", m, a) as Is.Kur).l.single().let { assertEquals(m, b + " Dişçiyi", it.zaman!!.saatYazi + " " + it.metin) }
        assertNull(Isler.birlestir("Dişçiyi hatırlat", "bilmem", a)); for (m in listOf("Bana bidonu almayı hatırlat", "Dişçiyi hatırlatır mısın?", "Şunu bir hatırlatıver.")) assertTrue(m, Rahat.hatirlatMi(m)); for (m in listOf("Hatırlatmaları göster", "Ne hatırlatacaktın", "Listeye bidonu ekle")) assertFalse(m, Rahat.hatirlatMi(m)) }
    /** Gün bir parçada, saat ötekinde: eskiden ikiye bölünüp biri yanlış saate kuruluyordu. */
    @Test fun `gun ve saat ayri parcada`() { for ((m, b) in listOf("Her sabah tansiyon ölçeceğim, sekizde bana haber ver" to "Her sabah sekizde tansiyon ölçeceğim diye hatırlat", "Yarın sabah yola çıkacağız, beş buçukta alarm kursana" to "Yarın sabah beş buçukta yola çıkacağız diye alarm kur", "Cuma günü camiye gideceğim, on ikide hatırlat" to "Cuma günü on ikide camiye gideceğim diye hatırlat")) assertEquals(b, y(m)) }
}
