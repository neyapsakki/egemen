package com.bilgin.soz

/**
 * 1.0.47 — Aynı isteğin başka söylenişi, bilinen söylenişine çevrilir. En önemlisi olumsuz sözler: «yarın beni uyandırma», «alarm kurma» eskiden alarm KURUYORDU.
 * Not, mesaj, «… diye yaz» gibi içinde söz taşıyan cümlelere dokunulmaz. Android'e bağımlı değildir.
 */
object Soyle {
    private fun r(s: String) = Regex("(?iu)$s"); private const val U = "(?<![\\p{L}])"
    private val TASIYAN = r("$U(?:not|nota|notum|mesaj|yaz|yazar|yazsana|diye|de ki|söyle ona|sor|çevir|ingilizce\\p{L}*|listeye|listesine(?! ne)|gönder|at)(?!\\p{L})"); private const val B = "[\\s.!?…]*$"; private const val L = "(?:\\s+(?:lütfen|artık|sakın|bir daha|bakalım|bana|egemen))*"
    /** Taşıyan söz denetiminden önce bakılanlar */ private val ILK = listOf(
        r("^(\\p{L}+(?: \\p{L}+)?['’]?(?:y?[ea])) (?:whatsapp['’]?t?[ta]n |mesajla )(.{3,120}?) diye sor$L$B") to "$1 WhatsApp'tan $2 yaz",
        r("^(?:bana |yeni |bir )*(.{2,40}?) (?:diye|adında|adlı|isminde|isimli) (?:bir |yeni )*(not|liste|tablo)\\p{L}* (?:aç|yap|oluştur|başlat)$L$B") to "yeni $2 aç adı $1 olsun", r("^(?:bana |bir )*(not|liste|tablo) (?:aç|yap|oluştur) adı (.{2,40}?) olsun$B") to "yeni $1 aç adı $2 olsun",
        r("^(.{4,60}? için) (.{0,40}?)(?:bir )?(?:uyarı|hatırlatma|hatırlatıcı|bildirim) (?:gönder|at|yolla|ver)$L$B") to "$1 $2 hatırlat",
        r("^(.{3,70}?)(?: için)? (?:bir )?alarma ihtiyacım (?:var|olacak)$L$B") to "$1 için alarm kur",
        r("^(.{3,70}?) (?:bir )?(?:hatırlatıcıya|hatırlatmaya|uyarıya) ihtiyacım (?:var|olacak)$L$B") to "$1 hatırlatma kur")
    private val L_ = listOf(
        r("^(?:bana )?yeni (?:bir )?(?:hatırlatma|hatırlatıcı)$B") to "hatırlatma kur", r("^(?:bana )?yeni (?:bir )?alarm$B") to "alarm kur",
        r("^(?:iptal|vazgeçtim|vazgeç|boş ?ver|neyse)$B") to "teşekkürler",
        r("gece ?yarısı(?:nda|na)?(?!\\p{L})") to "gece on ikide",
        r("^(?:bu yıl |bu sene )?(ramazan(?: ayı| bayramı)?|kurban bayramı|kadir gecesi|miraç kandili|berat kandili|bayram)(?:na|ya|a|e)?(?: hangi gün| ne zaman)(?: başlıyor| başlayacak| geliyor|)$B") to "$1 kaç gün kaldı", r("^(ramazan|kadir gecesi|bayram)(?:a|ın başlamasına|ne|na)? ne kadar (?:var|kaldı)$B") to "$1 kaç gün kaldı",
        r("^(bugün |yarın |öbür gün |bu akşam |)(?:sabah |akşam |öğleden sonra |öğleden önce )?(?:boş muyum|müsait miyim|işim var mı|bir işim var mı|programım ne|programım nedir)$B") to "$1ne var", r("^(bugün |yarın |)(?:akşam|öğleden sonra|sabah)(?: \\S+?[dt][ae]n sonra)? ne(?:ler)? var$B") to "$1ne var",
        r("^(?:kaç para|ne kadar|kaç lira) harcadım (bugün|dün|bu hafta|bu ay|geçen ay|geçen hafta)$B") to "$1 ne kadar harcadım", r("^uçak mod(?:una|unu) (?:al|geç|geçir|getir)$B") to "uçak modunu aç", r("^(?:bir )?(?:sonraki|sıradaki) (?:şarkı|parça)$B") to "sonraki şarkıya geç", r("^(?:bir )?önceki (?:şarkı|parça)$B") to "önceki şarkıya geç",
        r("^(yarın|bugün)?(?:.{0,50}?\\s)?(?:hatırlatma|hatırlatıcı|alarm)\\p{L}* (?:koydun|kurdun|ayarladın|ekledin|kurmuş|koymuş|kurulmuş)(?:\\s?m[uı](?:yum|ydum|ydun)?)$B") to "$1 hatırlatmalarım neler",
        r("^(?:benim )?(?:bir )?(?:sonraki|sıradaki|ilk) (?:alarm|hatırlatma|hatırlatıcı)\\p{L}* (?:ne|ne zaman|kaçta|neydi|hangisi)$B") to "hatırlatmalarım neler", r("^kaç gün (?:kaldı|var|kalmış) (.{3,30}?)$B") to "$1 kaç gün kaldı", r("^(?:beni )?(?:en )?son (?:beni )?arayan (?:kimdi|kim|kimmiş)$B") to "son arayanı göster",
        r("^(?:en yakın )?nöbetçi eczane(?:ler|yi)?(?: (?:nerede|neresi|hangisi|göster|bul|var mı))?$B") to "nöbetçi eczaneleri ara",
        r("^(.{2,30}?) alarm\\p{L}* (?:kaldır|iptal et|sil|kapat)(?:ıp|ip|)(?:,| ve| sonra|)* (.{2,20}?[ea]) (?:ayarla|kur|al|getir|çek)$L$B") to "$1 alarmını $2 al",
        r("^(?:bana |lütfen )*(?:bekleyen |yaklaşan )?(?:toplantı|randevu|etkinlik|hatırlatma|alarm)\\p{L}* liste(?:sini|si) (?:göster|söyle|oku|aç|ver)(?:ir misin|ebilir misin)?$L$B") to "hatırlatmalarım neler",
        r("^(?:bana |lütfen |benim )*(?:spotify|youtube|deezer|fizy)\\p{L}*(?:['’]\\p{L}+)? (?:çalma )?liste(?:mi|lerimi|sini) aç$L$B") to "çalma listemi çal", r("^(?:bana |lütfen |benim )*(.{0,30}?)çalma liste(mi|sini) aç$L$B") to "$1çalma liste$2 çal",
        r("^(bugün |yarın |akşam |sabah |bu akşam |)(?:yanıma |dışarı çıkarken )?(?:şemsiye|yağmurluk)\\p{L}* (?:almalı mıyım|alayım mı|almam gerekir mi|gerekir mi|gerek var mı|gerekli mi|lazım mı|alsam mı)$L$B") to "$1yağmur yağacak mı", r("^(bugün |yarın |hafta sonu |)hava(?:lar)? (?:ne zaman )?(?:ısınacak|soğuyacak|düzelecek|açacak|bozacak)(?:lar)? mı$L$B") to "$1hava nasıl",
        r("^(.{2,25}?['’]?[dt][ea]) (?:mevcut |şu anki |şu an )?(?:hava )?sıcaklı(?:k|ğı) (?:nedir|ne|kaç|kaç derece|ne kadar)$L$B") to "$1 hava kaç derece", r("^(?:buralarda|dünyada|memlekette|ülkede|türkiye['’]?de|gündemde) (?:neler|ne) (?:oluyor|var|var ne yok|oldu)$L$B") to "son haberler neler",
        r("^(?:(?:beni|sakın|lütfen|artık) )*(.{0,30}?)\\s*(?:(?:beni|sakın|artık) )*uyandırma(?:yın|sın|yınız)?$L$B") to "$1 alarmını iptal et",
        r("^(.*?\\b(?:alarm|hatırlatma|hatırlatıcı|uyarı)\\p{L}*)$L (?:kapa|sustur|durdur|sıfırla|devre dışı bırak|kalıcı olarak (?:kapat|sustur|durdur)|istemiyorum|olmasın|çalmasın|çalma|kurma(?:yın|sana)?|koyma|gerek yok|gerekmiyor|lazım değil|boş ver|vazgeçtim)$L$B") to "$1 iptal et",
        r("^(?:bana )?(?!.{0,38}(?<!\\p{L})(?:toplantı|için|günü|saatlik|dakikalık|yeni|eski|iki|hangi|şimdi) hatırlatma)(.{2,40}?)(?:[yn]?[ıiuü]) (?:hatırlatma(?:yın|sana)?|hatırlatmasan olur)$L$B") to "$1 hatırlatmasını iptal et",
        r("^(?:benim )?(?:kurduğum|kurulu|ayarladığım) (?:olan )?(?:bütün |tüm )?(?:alarm|hatırlatma|hatırlatıcı)\\p{L}*(?: (?:göster|söyle|neler|listele|oku))?$B") to "hatırlatmalarım neler",
        r("^(?:bugün |yarın )?(?:hatırlamam|unutmamam) gereken (?:bir |başka )*(?:şey|bir şey)\\p{L}* (?:var mı|neler|ne)$B") to "hatırlatmalarım neler",
        r("^(?:yaklaşan |sıradaki |bütün |tüm )*(?:toplantı|randevu|etkinlik|görüşme)(?:ları|leri|larım|lerim|larımı|lerimi)(?: (?:göster|söyle|neler|listele|oku|var mı))?$B") to "hatırlatmalarım neler",
        r("^(?:bana |lütfen )*(?:(?:şu |bu |son )?liste(?:yi|mi|min|nin|m)?|listede(?:ki|kiler\\p{L}*)?)(?: içeriğini| içindekileri)? (?:söyle|göster|oku|okur musun|bildir|bul|tekrar et|tekrarla|listele|ver|kontrol etmem gerek|kontrol et)$L$B") to "listede ne var",
        r("^(?:bana |lütfen )*((?!kişi|rehber|arama|çalma|oynatma|izleme|engel|arkadaş).{2,30}? liste)(?:mi|sini|min|sinin) (?:içeriğini |içindekileri )?(?:söyle|göster|tekrar et|tekrarla|listele|bildir|say)$L$B") to "$1sinde ne var",
        r("^(.{2,30}? liste)(?:sine|me) (?:ne|neler) (?:koydum|yazdım|ekledim|yazmıştım|eklemiştim|koymuştum)$B") to "$1sinde ne var",
        r("^(?:hangi|kaç(?: tane)?|ne kadar) liste(?:lerim|m|ler)? var(?: benim)?$B") to "listelerimi göster",
        r("^(?:dışarıda|dışarıdaki|şu an|şu anki|bugünkü|anlık|hava)(?: (?:dışarıda|dışarıdaki|şu an|anlık|hava|bugün))* sıcaklı(?:k|ğı) (?:nedir|ne|kaç|kaç derece|ne kadar)$B") to "hava kaç derece",
        r("^(?:bugünün|bugünkü|şu anki|geçerli) tarih(?:i)? (?:nedir|ne|kaç|neydi)$B") to "bugün ayın kaçı", r("^(?:güncel |bugünkü )?döviz(?: kuru| kurları)? (?:nedir|ne|ne kadar|kaç|nasıl|ne durumda)$B") to "dolar kaç lira", r("^(dolar|euro|avro|sterlin|altın|gram altın) (?:ne durumda|nasıl|kaça çıktı|kaç oldu|nerede|ne kadar oldu|ne oldu)$B") to "$1 kaç lira")
    fun duz(m: String): String { if (m.length !in 5..110) return m; for ((x, y) in ILK) if (x.containsMatchIn(m)) return x.replace(m, y).replace(Regex("\\s+"), " ").trim(); if (TASIYAN.containsMatchIn(m)) return m; for ((x, y) in L_) { val g = x.find(m) ?: continue; return x.replace(m, y).replace(Regex("\\s+"), " ").trim().let { if (it == "ne var") "bugün ne var" else it } }; return m }
}
