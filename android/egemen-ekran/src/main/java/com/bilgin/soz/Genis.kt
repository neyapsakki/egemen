package com.bilgin.soz

/**
 * 1.0.44 — Geniş kalıplar: sözün sırası ne olursa olsun, içinde geçen ve geçmeyen köklere bakılır. «Sabah için hangi alarmlar kurulu», «öğlen ilaç için alarm kurdum mu» birer sorudur; hatırlatma kurulmaz.
 * Kalıplar herkese açık MASSIVE söz listesinin (Amazon, CC BY 4.0) eğitim bölümüne bakılarak yazıldı, hiç bakılmamış bölümüyle ölçüldü. Android'e bağımlı değildir.
 */
object Genis {
    private fun r(s: String) = Regex(s)
    private const val GUNLER = "pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar"
    private val AD = r("\\b(?:alarm\\w*|hatirlat(?:ma|ici|ic)(?!k)\\w*|animsatic\\w*)\\b")
    private val SOR = r("\\b(?:var m[iu]\\w*|yok mu|hangi\\w*|neler\\w*|nelerdir|ned[iu]r|ne zaman\\w*|kacta\\w*|kac tane|kontrol|goster\\w*|listele\\w*|oku\\w*|soyle\\w*|bildir\\w*|bilgi\\w*|ayrinti\\w*|detay\\w*|durumu?|dogrula\\w*|onayla\\w*|gozden|incele\\w*|kurdum|kurdun|kurmus\\w*|kurduk|kurulmus|kuruldu\\w*|kurulu m[iu]|ayarladim m[iu]|ayarladigim|biraktim m[iu]|bekleyen|bekleme\\w*|siradaki|yaklasan|calar|calacak|calacagini|kaca|kac|neyim var|neydi|gorme\\w*|gormek|saatini|listesi\\w*|kurulu)\\b|\\b(?:m[iu]|mudur)$")
    /** Emir varsa söz soru değildir: kurma, silme, değiştirme kendi yolundan sürer. */
    private val EMIR = r("\\b(?:kur|kurar|kursana|kursene|kurun|kuruver|kurmani|kuralim|kurabilir|ekle\\w*|ayarla|ayarlar|ayarlasana|ayarlayabilir|ayarlamani|olustur\\w*|koy\\w*|sil\\w*|kaldir\\w*|iptal\\w*|temizle\\w*|degistir\\w*|ertele\\w*|sifirla\\w*|devre|sustur\\w*|durdur\\w*|kapat\\w*|kurtul\\w*|al|cek|kaydir\\w*|hatirlat|hatirlatir|hatirlatsana|hatirlativer|uyandir(?!acak)\\w*|kaldirir|ver\\w* misin bir)\\b")
    private val COGUL = r("^(?:(?:benim|butun|tum|kurulu|bekleyen|kayitli|bugunku|yarinki) )*(?:alarmlar\\w*|hatirlatma ?lar\\w*|hatirlatici ?lar\\w*|animsaticilar\\w*)$|^(?:alarm|hatirlatma) (?:durumu|listesi|ayarlari\\w*)$|^bana .*\\b(?:alarmlarim|hatirlat(?:ma|ici)larim)\\w* hatirlat$")
    private val BENIM = r("^(?:bana |benim |bugun |yarin |bu hafta |gun icin |bugun icin |yarin icin )*(?:program|takvim|ajanda|plan)(?:im|lar\\w*)?(?:da|de)? (?:ne|nedir|ne var|neler var|nasil|goster\\w*|sirada ne var|bos mu|dolu mu)$")
    /** «bugün», «yarın», «cuma», «bu hafta»: sorulan gün aralığı; söylenmediyse hepsi. */
    fun gunler(s: String, simdi: An): Is.Listele { val b = simdi.gun; val h = simdi.hafta
        return when { r("\\bobur gun").containsMatchIn(s) -> Is.Listele(b + 2); r("\\byarin").containsMatchIn(s) -> Is.Listele(b + 1); r("\\b(?:gelecek|onumuzdeki|haftaya) ?hafta\\b").containsMatchIn(s) -> Is.Listele(b + 7 - h, b + 13 - h); r("\\bhafta sonu").containsMatchIn(s) -> if (h == 6) Is.Listele(b) else Is.Listele(maxOf(b, b + 5 - h), b + 6 - h)
            r("\\b(?:bu hafta|hafta boyunca)\\b").containsMatchIn(s) -> Is.Listele(b, b + 6 - h); r("\\b(?:bugun|bu aksam|bu gece|bu sabah|bu ogle)").containsMatchIn(s) -> Is.Listele(b)
            else -> r("\\b($GUNLER)(?: gunu)?(?:ne|ye|ya|ki|nku)?\\b").find(s)?.let { val f = Math.floorMod(GUNLER.split("|").indexOf(it.groupValues[1]) - h, 7); Is.Listele(b + f) } ?: Is.Listele(null) } }
    private val SIL_AD = r("\\b(?:alarm\\w*|hatirlat(?:ma|ici)(?!k)\\w*|animsatic\\w*)\\b"); private val SIL_FIIL = r("\\b(?:sil(?:sene|in|er|mek|mem|meni|iver|ebilir)?|kaldir(?:sana|ir|mak|mani|iver|abilir)?|iptal|temizle\\w*|devre disi|kurtul\\w*|ihtiyacim (?:yok|kalmadi)|gerek (?:yok|kalmadi))\\b"); private val YENIDEN = r("\\b(?:ayarla\\w*|kur\\w*|ekle\\w*|degistir\\w*|al|yerine|hatirlat)\\b")
    private val SIL_DOLGU = r("\\b(?:alarm\\w*|hatirlat(?:ma|ici)\\w*|animsatic\\w*|sil\\w*|kaldir\\w*|iptal|et\\w*|temizle\\w*|devre|disi|birak\\w*|kurtul\\w*|ihtiyacim|gerek\\w*|yok|kalmadi|artik|lutfen|bana|benim|bu|su|o|bir|icin|olan|kurulu|kurulmus|ayarlan\\w*|kurdugum|m[iu]s[iu]n(?:iz)?|istiyorum|lazim|suresiz|kalici|olarak|mevcut|gunu|saat|adli|diye|takvim\\w*|dan|den|simdi|hemen|hey|egemen)\\b"); private val HEPSI = r("\\b(?:butun|tum|hepsi\\w*|her)\\b")
    private val MAIL = r("\\b(?:e ?-?posta\\w*|email\\w*|e-mail\\w*|mail\\w*|gelen kutu\\w*)\\b"); private val MAIL_SOR = r("\\b(?:var m[iu]|geldi m[iu]|gelen|yeni|kontrol|goster\\w*|oku\\w*|bak\\w*|ac|neler|kim\\w*|son|okunmamis)\\b"); private val MAIL_DEGIL = r("\\b(?:yaz\\w*|gonder\\w*|yolla\\w*|at|cevap\\w*|yanit\\w*|hatirlat\\w*|not|nota|ekle\\w*|sil\\w*|adres\\w*|olustur\\w*|google\\w*|nedir|nasil)\\b")
    /** E-postalara bakma isteği: Egemen postayı okumaz, posta uygulamasını açar. */
    fun postaMi(m: String): Boolean { val s = Isler.sade(m); return MAIL.containsMatchIn(s) && MAIL_SOR.containsMatchIn(s) && !MAIL_DEGIL.containsMatchIn(s) && s.split(' ').size <= 10 }
    private val LISTE = r("^(?:(?:bana|benim|lutfen|su|son) )*(?:(.{2,25}?) )?liste(?:m|mi|mde|si|sini|sinde|mdeki\\w*|sindeki\\w*)(?: (?:bana|tekrar|bir|simdi|ne|neler|hepsini))* (?:oku\\w*|goster\\w*|kontrol|bak\\w*|soyle\\w*|ver\\w*|var|kaldi|getir\\w*)(?: (?:et\\w*|eder|m[iu]s[iu]n|misin|lazim|bana))*$"); private val LISTE_DEGIL = r("\\b(?:ekle\\w*|yaz\\w*|sil\\w*|cikar\\w*|calma|sarki|kisi|rehber|film|oyna\\w*|haber|alarm\\w*|hatirlat\\w*|fiyat|mazota?|video\\w*)\\b")
    private val KUR_ = r("\\b(?:doviz|kur|kuru|kurlar\\w*|kurunu|degeri|karsiligi)\\b"); private val KUR_DEGIL = r("\\b(?:hatirlat\\w*|alarm\\w*|not|nota|hisse\\w*|ekle\\w*|yaz|toplanti|saat|sayac)\\b")

    private val EMIR_SON = rx("\\s*(?:(?:takvim(?:im)?[ea]|ajandam?a|hatırlatıcı(?:ya|lara)|hatırlatmalar(?:ım)?a)\\s*)?(?:olarak\\s+)?(?:bir\\s+(?:alarm|hatırlatma|uyarı|etkinlik|giriş)\\s+)?(?:ekle(?:r misin|yebilir misin|yin)?|ayarla(?:r mısın|yabilir(?: misin)?|yın)?|oluştur(?:ur musun|abilir misin|un)?|kaydet|kaydeder(?: misin)?|kur(?:un|ar mısın|abilir misin)|giriş yap|işaretle|planla|misin)[\\s.!?]*$", true)
    private val EMIR_BAS = rx("^(?:(?:takvim(?:im)?[ea]|ajandam?a|benim|bana|benim için|lütfen|bir|olarak)\\s+)+", true); private val ANLAMSIZ = rx("^(?:benim|bana|uyar|aç|çal|kur|kurun|ihtiyacım var|çalar saatim[i]?|misin|bir|takvim(?:im)?[ea]?|olarak|için|bunu|etkinlik|giriş)?$", true); private val SOYLENDI = rx("hatırlat(?!ma|ıcı)", true)
    /** «Toplantı takvime ekle» → «Toplantı»: sözdeki emir hatırlatmanın yazısında kalmaz. «… ayarlamayı hatırlat» denildiyse dokunulmaz. */
    fun metinler(l: List<ZamanSoz.Hatirlatma>, soz: String): List<ZamanSoz.Hatirlatma> { val s = SOYLENDI.containsMatchIn(soz); return l.map { h -> var x = h.metin.trim(); if (!s) for (i in 0..1) { x = EMIR_SON.replace(x, "").trim(); x = x.replace(rx("\\s+(?:takvim(?:im)?[ea]|olarak|için)$", true), "") }; x = EMIR_BAS.replace(x, "").trim(' ', ',', '.'); if (ANLAMSIZ.matches(x)) x = if (h.alarm) "Alarm" else "Hatırlatma"; if (x == h.metin) h else h.copy(metin = ZamanSoz.buyut(x)) } }
    /** Hatırlatma kurulmadan önce sorulur. */
    fun once(m0: String, s: String, simdi: An): Is? {
        if (COGUL.matches(s) || BENIM.matches(s)) return gunler(s, simdi)
        if (AD.containsMatchIn(s) && SOR.containsMatchIn(s) && !EMIR.containsMatchIn(s)) return gunler(s, simdi)
        if (SIL_AD.containsMatchIn(s) && SIL_FIIL.containsMatchIn(s) && !YENIDEN.containsMatchIn(s.replace(r("\\b(?:kurulu|kurulmus|kurdugum)\\b"), " "))) { val hepsi = HEPSI.containsMatchIn(s) || r("\\b(?:alarmlar|hatirlat(?:ma|ici)lar)").containsMatchIn(s); val a = SIL_DOLGU.replace(HEPSI.replace(s, " "), " ").replace(Regex("\\s+"), " ").trim(); val gn = r("^(bugun|yarin|sabah|aksam)\\w*").find(a)?.groupValues?.get(1); if (hepsi && gn != null && a.split(" ").size <= 2) return Is.Sil(gn, true); return Is.Sil(a, hepsi && a.isEmpty()) }
        return null }
    /** Başka kurala uymayan döviz ve liste soruları. */
    fun sonra(m0: String, s: String): Is? {
        if (KUR_.containsMatchIn(s) && !KUR_DEGIL.containsMatchIn(s)) Gundelik.para(s)?.let { return Is.Doviz(java.math.BigDecimal.ONE, it, false) }
        if (!LISTE_DEGIL.containsMatchIn(s)) LISTE.find(s)?.let { g -> val x = g.groupValues[1]; if (x.isEmpty() || x.split(' ').size <= 2 && !r("\\b(?:bu|bir|hangi|kac|ve)\\b").containsMatchIn(x)) { val ad = if (x.isEmpty()) "" else m0.split(Regex("\\s+")).let { w -> val i = w.indexOfFirst { com.bilgin.egemen.ekran.Komut.duz(it).startsWith(x.split(' ')[0]) }; if (i < 0) x else w.subList(i, minOf(w.size, i + x.split(' ').size)).joinToString(" ") }; return Is.ListeOku(if (ad.isEmpty()) "" else ZamanSoz.buyut(ad) + " listesi") } }
        if (LISTELER.matches(s)) return Is.NotListe; LISTEDE.find(s)?.let { g -> if (!LISTE_DEGIL.containsMatchIn(s)) return Is.ListeOku("") }
        return null }
    private val LISTELER = r("^(?:(?:bana|benim|butun|tum|mevcut|lutfen) )*listeler(?:im|imi|i)?(?: (?:goster\\w*|getir\\w*|neler|oku\\w*|soyle\\w*|ac|bak|duymak istiyorum))?$"); private val LISTEDE = r("^(?:listemde|listede) (?:\\S+ ){1,3}var m[iu](?:ydi)?$")
}
