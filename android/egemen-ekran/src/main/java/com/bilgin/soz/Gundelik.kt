package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/**
 * Gündelik, dağınık söyleyişler (1.0.33): «iki saat sonra fırını kapatmam lazım», «dokuzdaki alarmı ona al», «listeye bir de peynir ekle»,
 * «bu ay ne kadar masraf yapmışım», «yarın yağmur yağacak mı». DogalSozTest dener. [Isler.coz] çağırır.
 */
object Gundelik {
    private fun r(s: String) = Regex(s)
    // ---- dolgu
    private const val D = "ya+|şey|şeyi|ee+|ıı+|hmm+|hani|hele|abi|abicim|hocam|kanka|canım|arkadaşım|zahmet olmazsa|sana zahmet|bir zahmet|bi zahmet|rica etsem|rica ediyorum|mümkünse|müsaitsen"
    private val BASTA = rx("^(?:(?:$D|bak)[,.]?\\s+)+(?=\\S+\\s+\\S)", true); private val SONDA = rx("(?:[,.]?\\s+(?:$D|be|yahu|artık|bari))+(?=[.!?]*$)", true)
    /** Baştaki ve sondaki «ya», «şey», «hocam», «zahmet olmazsa» atılır. */
    fun sadele(m: String): String { val s = SONDA.replaceFirst(BASTA.replaceFirst(m.trim(), ""), "").trim(); val t = BENI_KUR.replace(s) { it[1] + " uyandır" }; return if (t.split(' ').size < 2) m.trim() else t }
    private val BENI_KUR = rx("^(beni\\s+.{3,40}?)\\s+(?:kur|ayarla|kaldır)(?:ar mısın|sana|ıver)?[.!]*$", true)

    // ---- Türkçe ve İngilizce söylenişi ayrı duyulan uygulama adları
    private val KROM = rx("(?<!\\p{L})(?:krom|kron|kırom|kıron|kurom|korom|krum|kruom|grom|hrom|krome|çrome|crome|kroom|kroum)(?:['’]?(l[ae]r[ıi]n|l[ae]rdan|dan|tan|nan|un|ün|den|da|ta|de|a|e|ya|ye|u|ü|yu)?)(?!\\p{L})(?!\\s+(?:kapla|boru|nikel|çelik|fiyat|kuru|kaç|ne kadar))", true); private val KROM_IS = rx("(?<!\\p{L})(?:haber|ara|aç|açar|gir|git|bak|bul|yaz|kapat|göster|izle)\\p{L}*", true)
    /** «Kromdan haberleri ara», «Kronlardan haberlere bak» → «Chrome'dan haberleri ara». Metal olan krom'a dokunmaz. */
    fun adlar(m: String): String { val g = KROM.find(m) ?: return m; if (m.substring(0, g.range.first).trim().split(Regex("\\s+")).size > 3 || !KROM_IS.containsMatchIn(m.substring(g.range.last + 1))) return m
        val e = ZamanSoz.kucuk(g[1] ?: ""); val y = when { e.isEmpty() -> ""; e.startsWith("l") || e in listOf("dan", "tan", "nan", "den", "un", "ün") -> "'dan"; e in listOf("da", "ta", "de") -> "'da"; e in listOf("a", "e", "ya", "ye") -> "'a"; else -> "'u" }; return m.replaceRange(g.range, "Chrome$y") }

    // ---- haber
    private val HABERLI = r("\\bhaber(?:ler\\w*|i|e|de|in)?\\b"); private val HABER_DEGIL = r("\\bhaber(?:im|in|i|imiz)? (?:ver|et|gonder|olsun|yok|vardi|aldi|al|sal|ucur|birak)|\\b(?:bittiginde|olunca|gelince|bitince|not al|not et|hatirlat\\w*|mesaj\\w*)\\b")
    private val HABER_DOLGU = r("^(?:haber\\w*|ara\\w{0,3}|bak\\w*|ne|neler|neymis|nedir|var|varmis|varsa|yok|yokmus|oku\\w*|goster\\w*|getir\\w*|soyle\\w*|ozetle\\w*|ac|acar|acsana|bul\\w{0,3}|anlat\\w*|bana|bir|bi|su|hadi|hemen|google\\w*|internet\\w*|bugun\\w*|gunun|son|dakika|guncel|gundem\\w*|sicak|yeni|hakkinda|ile|ilgili|olan|cikan|olmus|olup|biten|oluyor|de|da|ki|m[iu]|m[iu]s[iu]n|acaba|bakalim|bakayim|icin|egemen|simdi|bizim|butun|tum|genel|ulke\\w*|dunya\\w*da|turkiyede|lazim|istiyorum|merak|ediyorum)$"); private val HABERSIZ = r("^(?:(?:bugun |dunyada |turkiyede |memlekette |ulkede |gundemde )+(?:ne|neler) (?:oluyor|olmus|oldu|var|olup bitiyor|konusuluyor)|gundem(?:de)? (?:ne|neler|nedir)(?: var)?)$")
    /** Haber isteniyorsa konusu («» hepsi), değilse null: «haberlere bir bak bakalım neler varmış», «Galatasaray'la ilgili haber var mı». */
    fun haber(m: String): String? { val s = Isler.sade(m); if (HABERSIZ.matches(s)) return if (r("^bugun (?:ne|neler) var$").matches(s)) null else ""; if (!HABERLI.containsMatchIn(s) || HABER_DEGIL.containsMatchIn(s)) return null
        val k = m.replace(Regex("[,.;:!?«»\"]+(?=\\s|$)"), " ").split(Regex("\\s+")).filter { it.isNotEmpty() && !HABER_DOLGU.matches(duz(it)) }; if (k.size > 4 || k.size == s.split(' ').size - 1 && k.size > 2) return null
        return konu(k.joinToString(" ")) }
    fun konu(k: String) = k.replace(rx("\\s+(?:ile\\s+)?(?:ilgili|hakkında(?:ki)?)$", true), "").replace(rx("\\s+ile$", true), "").replace(rx("['’](?:n?[ıiuü]n|yl[ae]|l[ae]|d[ae]n?|t[ae]n?|[yn]?[ae])$", true), "").trim()
    private val CHROME = rx("^chrome(?:['’]?(?:dan|den|da|de|u|a))?\\s+(?:aç\\p{L}*\\s+|gir\\p{L}*\\s+)?(.+)$", true); fun chromeda(m: String): String? = CHROME.find(m)?.get(1)
    private val UZAK = rx("^(.{2,30}?)['’]?(?:dan|den|tan|ten)\\s+(.{2,30}?)['’]?(?:ya|ye|na|ne|a|e)?\\s+(?:arası\\s+)?(?:kaç (?:kilometre|km|saat|dakika)|ne kadar (?:sürer|uzak|tutar|yol)|kaç saatte gid|yol tarifi|nasıl gid|mesafe)\\p{L}*(?:\\s+(?:sürer|sürüyor|çeker|tutar|yol|var|gidilir|ne kadar))*[?.]*$", true); private val UZAK2 = rx("^(\\p{L}{3,20})\\s+(?:ile\\s+)?(\\p{L}{3,20})\\s+arası\\s+(?:kaç|ne kadar)\\p{L}*.*$", true)
    /** «Çankırı'dan Ankara'ya kaç kilometre» → (nereden, nereye) */
    fun uzaklik(m: String): Pair<String, String>? = (UZAK.find(m) ?: UZAK2.find(m))?.let { g -> val a = g[1]!!.trim(); val b = g[2]!!.trim(); if (r("^(?:bura|ora|bu|su|o|sen|ben|ne|sabah|aksam)").containsMatchIn(duz(a)) || a.split(' ').size > 3 || b.split(' ').size > 3) null else a to b }

    // ---- söylenen saatler: «beşi kırk beş», «saat beş, kırk beş», «5 45'e», «yarımda»
    private const val H1 = "on bir|on iki|on üç|on dört|on beş|on altı|on yedi|on sekiz|on dokuz|yirmi bir|yirmi iki|yirmi üç|yirmi|bir|iki|üç|dört|dörd|beş|altı|yedi|sekiz|dokuz|on"; private const val M1 = "(?:on|yirmi|otuz|kırk|elli)(?: (?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?|çeyrek|[0-5]?\\d"; private const val M_EK = "(?:\\s?['’]?(?:[dt][ae](?:ki)?|[yn]?[ae]|[yn]?[ıiuü]))?"
    private const val IS_ = "alarm|uyan|kur|beni|kaldır|hatırlat|için|ayarla|diye|haber|gibi|olsun|ver|çal"; private const val YOK_ = "(?!\\s*(?:dakika|dk|saat|gün|hafta|ay|tane|kilo|lira|tl|adet|çuval|ekmek|geç|kala|var|bin|yüz|kişi|litre|metre|buçu))"
    private val VIRGUL = rx("((?<!\\p{L})(?:saat|$H1|otuz|kırk|elli|buçuk|çeyrek|\\d{1,2})$M_EK)\\s*[,;.]\\s+(?=(?:$H1|otuz|kırk|elli|buçu\\p{L}*|çeyrek|\\d{1,2}|alarm\\p{L}*|kur|kala|var|geçe)$M_EK(?!\\p{L}))", true); private val ISLI = rx("(?<!\\p{L})(?:alarm|uyandır|kaldır|hatırlat|kalkma|uyanma)", true)
    private val GECEN = rx("(?<!\\p{L})(?:saat\\s+)?($H1|\\d{1,2})['’]?[yn]?[ıiuü]\\s+($M1)$M_EK(?:\\s+geç(?:e|iyor|erken))?(?!\\p{L})$YOK_", true); private val YANYANA = rx("(?<!\\p{L})(saat\\s+)?($H1|\\d{1,2})\\s+($M1)$M_EK(?!\\p{L})$YOK_(?=(\\s+(?:$IS_)|[.!?\\s]*$)?)", true); private val YARIMDA = rx("(?<!\\p{L})(?:saat\\s+)?yarım(?:da|a)(?!\\p{L})", true)
    private val YALIN_S = rx("(?<!\\p{L})saat\\s+($H1|\\d{1,2})(?=\\s+(?:alarm|uyandır|kur|için|kaldır))", true); private val BUCUK_A = rx("(?<!\\p{L})((?:$H1|\\d{1,2})) buçu[kğ]a(?!\\p{L})", true); private val SAAT_A = rx("(\\d{1,2}[:.]\\d{2})\\s*['’]?(?:[yn]?[ae]|[yn]?[ıiuü])(?!\\p{L})", true); private val OGLE = rx("saat ([1-4]):(\\d\\d)'de"); private val GUNDUZ_YOK = rx("(?<!\\p{L})(?:sabah|gece|öğle|akşam|uyan|kaldır|alarm)\\p{L}*", true)
    private val HS = H1.split("|").associateWith { a -> a.split(" ").sumOf { mapOf("on" to 10, "yirmi" to 20, "bir" to 1, "iki" to 2, "üç" to 3, "dört" to 4, "dörd" to 4, "beş" to 5, "altı" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9)[it]!! } }; private val MS = mapOf("otuz" to 30, "kırk" to 40, "elli" to 50)
    private fun h(s: String) = s.toIntOrNull() ?: HS[ZamanSoz.kucuk(s)]; private fun dk(s: String): Int? = ZamanSoz.kucuk(s).let { x -> if (x == "çeyrek") 15 else x.toIntOrNull() ?: x.split(" ").sumOf { MS[it] ?: HS[it] ?: return null } }
    fun saatDuz(m: String): String { if (!ISLI.containsMatchIn(m)) return m; var s = m; repeat(4) { s = VIRGUL.replace(s) { it[1] + " " } }; fun yaz(a: String, b: String): String? { val x = h(a) ?: return null; val y = dk(b) ?: return null; return if (x in 0..23 && y in 1..59) "saat %d:%02d'de".format(java.util.Locale.ROOT, x, y) else null }
        s = GECEN.replace(s) { yaz(it[1]!!, it[2]!!) ?: it.value }; s = YANYANA.replace(s) { g -> val d = ZamanSoz.kucuk(g[3]!!); if (g[1] == null && g[4] == null || d.length == 1 || d in HS && HS[d]!! < 10) g.value else yaz(g[2]!!, g[3]!!) ?: g.value }; s = BUCUK_A.replace(s) { it[1] + " buçukta" }; s = YALIN_S.replace(s) { g -> h(g[1]!!)?.let { "saat $it:00'de" } ?: g.value }; s = SAAT_A.replace(s) { it[1] + "'de" }; if (GUNDUZ_YOK.containsMatchIn(s).not()) s = OGLE.replace(s) { g -> "saat ${g[1]!!.toInt() + 12}:${g[2]}'de" }; return YARIMDA.replace(s, "saat 12:30'da") }

    // ---- hatırlatmadaki zaman sözleri
    private const val N = "bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|on beş|yirmi|otuz|kırk|kırk beş|elli|yarım|\\d+"
    private val DEG: List<Pair<Regex, String>> = listOf("bu (akşam|gece|sabah|öğlen|öğleden sonra)(?:ki)?" to "bugün $1", "akşama(?! kadar| doğru)" to "akşam", "sabaha(?! kadar| karşı| doğru)" to "sabah", "geceye(?! kadar)" to "gece", "(?:öğlene|öğleye|öğle)(?! kadar| doğru| arası| yemeği| namazı|den)" to "öğlen", "yarına(?! kadar)" to "yarın", "öbür güne(?! kadar)" to "öbür gün",
        "çeyrek saat" to "15 dakika", "($N) (saat|dakika) sonra(?:ya|sı|sına|sında)" to "$1 $2 sonra", "($N) (saat|dakika)(?:ye|ya|e|a)(?: kadar)?(?! bir)" to "$1 $2 sonra", "(var|vardı) (?:onu|bunu|orayı) " to " ", "(?:sakın )?unutmayayım diye (?=hatırlat|haber)" to "").map { (a, b) -> rx("(?<!\\p{L})$a(?!\\p{L})".replace(" (?!\\p{L})", " "), true) to b }
    private val SAATLI = rx("\\d|buçuk|çeyrek|(?<!\\p{L})(?:birde|ikide|üçte|dörtte|beşte|altıda|yedide|sekizde|dokuzda|onda)(?!\\p{L})|sonra(?!dan)|saat", true)
    private val YAKLASIK = listOf("sabaha (?:karşı|doğru)" to "sabah 5'te", "(?:akşama doğru|akşam ?üst[üu]|akşam ?üzeri)" to "saat 17:00'de", "(?:öğlene|öğleye) doğru|öğleden önce" to "saat 11:00'de", "öğle arası(?:nda)?" to "saat 12:30'da", "ikindi(?:de|ye|ye doğru|vakti|üstü)?" to "saat 16:00'da").map { (a, b) -> rx("(?<!\\p{L})(?:$a)(?!\\p{L})", true) to b }
    private val HAFTAYA = rx("(?<!\\p{L})(?:haftaya|gelecek hafta|önümüzdeki hafta)\\s+(pazartesi|salı|çarşamba|perşembe|cumartesi|cuma|pazar)(?:ya|ye)?(?:\\s+günü(?:ne)?)?(?!\\p{L})", true); private val CUMA_N = rx("(?<!\\p{L})(cuma)\\s+namaz\\p{L}*", true); private val AYAD = listOf("ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık")
    fun zamanDuz(m: String, simdi: An): String { var s = HAFTAYA.replace(saatDuz(m)) { g -> val (_, a, d) = An.tarih(simdi.gun + 7 - simdi.hafta + listOf("pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi", "pazar").indexOf(ZamanSoz.kucuk(g[1]!!))); "$d ${AYAD[a - 1]}" }
        if (!SAATLI.containsMatchIn(CUMA_N.replace(s, ""))) s = CUMA_N.replace(s, "cuma günü saat 12:30'da namazı") else s = CUMA_N.replace(s, "cuma günü namazı");  if (!SAATLI.containsMatchIn(s)) for ((a, b) in YAKLASIK) if (a.containsMatchIn(s)) { s = a.replaceFirst(s, b); break }; for ((a, b) in DEG) s = a.replace(s, b); return s.replace(Regex("\\s+"), " ").trim() }

    // ---- «hatırlat» denmeden söylenen iş: «iki saat sonra fırını kapatmam lazım», «perşembe 11'de toplantım var»
    private val SORU = r("\\b(?:m[iu]|m[iu]y\\w*|m[iu]s\\w*|ne|neyi|neden|niye|nicin|nasil|kac\\w*|kim\\w*|hangi\\w*|nere\\w*|neler)\\b")
    private val VAR = r("(?:\\b(?:lazim|gerek|gerekiyor|gerekli|sart|var|vardi|zorundayim|gideyim|alayim|yapayim)|m[ae]liyi[mz]|[ae]ca[gk]i[mz]|[ae]ce[gk]i[mz]|[iu]c[ae][mz]|[aeiu]c[ae]z|[ae]c[ae][mz])$")
    private val ZAMAN = r("\\bsonra\\b|\\bsaat\\b|\\b(?:yarin|bugun|obur gun|haftaya|pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar|sabah\\w*|aksam\\w*|gece\\w*|oglen\\w*|ogleden|ayin)\\b|\\d+['’]?[iu]?n?[dt][ae]\\b|\\b(?:ocak|subat|mart|nisan|mayis|haziran|temmuz|agustos|eylul|ekim|kasim|aralik)\\w*")
    private val KESIN = r("\\b(?:saat|dakika|dk|gun|hafta)\\w* sonra\\b|\\bsaat \\w+|\\d+['’]?[dt][ae]\\b|\\b(?:birde|ikide|ucte|dortte|beste|altida|yedide|sekizde|dokuzda|onda)\\b"); private val BITIS = r("(?:yaz|ekle|gonder|at|ac|ara|sil|cal|oku|bul|goster|sor|kaydet|git|gir|indir|oynat|izle\\w*|\\w+m[iu]s|\\w+[dt][iu][mk]?|\\w+yor\\w*)$")
    private val SOYLE = rx("^(.*m[ae]y[ıi]\\s.*?|.*(?:sonra|\\d['’]?[dt][ae])\\s.*?m[ae]y[ıi])\\s+(?:söyle|de|haber et)(?:r misin|yiver|sene)?[.!]*$", true)
    fun fiilsiz(m00: String, simdi: An): Is? { val m0 = zamanDuz(m00, simdi); val s = Isler.sade(m0); if (s.length > 160 || SORU.containsMatchIn(s)) return null; SOYLE.find(m0)?.let { g -> return kur(g[1]!! + " hatırlat", simdi) }
        if (!ZAMAN.containsMatchIn(s)) return null; val olay = VAR.containsMatchIn(s); if (!olay && (!KESIN.containsMatchIn(s) || s.split(' ').size > 7 || BITIS.containsMatchIn(s))) return null; return kur(m0.trimEnd('.', '!', ' ') + " hatırlat", simdi) }
    private fun kur(m: String, simdi: An): Is? { val l = ZamanSoz.coz(zamanDuz(Isler.yonelme(m), simdi), simdi) ?: return null; if (l.any { it.zaman == null || it.metin == "Hatırlatma" }) return null; return Is.Kur(adla(l), "hatırlatayım mı") }
    /** «Cuma namazı»ndaki cuma gün sözü sayılıp düşmesin. */
    fun adla(l: List<ZamanSoz.Hatirlatma>) = l.map { if (it.metin == "Namazı") it.copy(metin = "Cuma namazı") else { val x = it.metin.replace(rx("^(?:bir\\s+)?d[ae]\\s+(?=\\S)", true), "").replace(rx("(?<=\\s\\S{2,20})\\s+de$", true), "").let { y -> if (" " in y) y else y.replace(rx("^(\\p{L}{2,}[ıiuüae])y[ıiuü]$", true), "$1").replace(rx("^(\\p{L}{3,}[ıiuü]m)[ıiuü]$", true), "$1") }; if (x == it.metin || x.isBlank()) it else it.copy(metin = ZamanSoz.buyut(x)) } }

    // ---- hatırlatmaları sorma, kaydırma
    private const val GUNLER = "pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar"
    private val ARALIK = r("^(?:peki |benim )?(bugun|yarin|obur gun|bu hafta sonu|hafta sonu|bu hafta|gelecek hafta|onumuzdeki hafta|haftaya|bu ay|(?:$GUNLER)(?: gunu)?)(?:ki|ya|ye|a|e)? (?:icin )?(?:benim )?(?:(?:ne|neler|bir|bi|sey|seyler|seyim|isim|islerim|is|programim\\w*|program|plan\\w*|ajanda\\w*|randevu\\w*|toplanti\\w*|hatirlatma\\w*|onemli|unuttugum|yapacak\\w*|yapilacak\\w*) ?)+(?:(?:var|vardi|yapacagim|yapicam|yapacaktim|yapmam|yapmaliyim|lazim|gerek\\w*|miydi|mi|mu|neydi|nedir|olacak) ?)*$"); private val SORAN = r("\\b(?:ne|neler|mi|mu|miydi|neydi|nedir)\\b|programim$")
    fun aralik(s: String, simdi: An): Is.Listele? { val g = ARALIK.find(s)?.groupValues?.get(1) ?: return null; if (!SORAN.containsMatchIn(s)) return null; val h = simdi.hafta; val b = simdi.gun
        return when { g == "bugun" -> Is.Listele(b); g == "yarin" -> Is.Listele(b + 1); g == "obur gun" -> Is.Listele(b + 2); g.endsWith("hafta sonu") -> if (h == 6) Is.Listele(b) else Is.Listele(maxOf(b, b + 5 - h), b + 6 - h); g == "bu hafta" -> Is.Listele(b, b + 6 - h); g == "bu ay" -> { val (y, a, d) = An.tarih(b); Is.Listele(b, b + An.ayGun(y, a) - d) }
            "hafta" in g -> Is.Listele(b + 7 - h, b + 13 - h); else -> { val f = Math.floorMod(GUNLER.split("|").indexOf(g.removeSuffix(" gunu")) - h, 7); Is.Listele(b + if (f == 0) 7 else f) } } }

    private const val HL = "(?:hatırlatma|hatırlatıcı|alarm)\\p{L}*"; private const val AL = "(?:ertele|ötele|kaydır|taşı|al|çek|değiştir|geciktir)(?:r mısın|r misin|ır mısın|ir misin|t|sana|sene|ıver|iver|yelim|alım)?"
    private val TASI1 = rx("^(?:(.*?)\\s+)?$HL\\s+(.+?)\\s+$AL[.!]*$", true); private val TASI2 = rx("^(.+?)(?:'?[yn]?[ıiuü])\\s+(.+?)\\s+(?:ertele|ötele|geciktir)\\p{L}*(?: mısın| misin)?[.!]*$", true); private val TASI3 = rx("^(?:(.*?)\\s+)?${HL}\\s+(?:ertele|ötele|geciktir)\\p{L}*\\s+(.+?)[.!]*$", true)
    fun tasi(m0: String): Is.Tasi? { val g = TASI1.find(m0) ?: TASI3.find(m0) ?: TASI2.find(m0) ?: return null; val z = g[2]!!.trim(); if (!ZAMAN_VAR.containsMatchIn(duz(z)) && SURE.find(sayi(z)) == null) return null
        return Is.Tasi((g[1] ?: "").trim().replace(rx("^(?:benim|bana|beni|şu|o|bu)\\s+", true), "").replace(rx("^uyandır\\p{L}*$", true), ""), z) }
    private val ZAMAN_VAR = r("\\d|\\b(?:yarin|bugun|obur gun|haftaya|$GUNLER|sabah|aksam|gece|ogle|bir|iki|uc|dort|dord|bes|alti|yedi|sekiz|dokuz|on)\\w*"); private val SURE = rx("(?<!\\p{L})(yarım|bir buçuk|\\d+)\\s*(saat|dakika|dk|gün|hafta)(?:\\s*(sonra\\p{L}*|ileri\\p{L}*|geri\\p{L}*|geciktir|önce\\p{L}*|öne|erken\\p{L}*|daha))?(?!\\p{L})", true); private val GERIYE = r("^(?:geri|once|one|erken)")
    private fun sayi(z: String) = ZamanSoz.sayiDegistir(ZamanSoz.kucuk(z)).replace(rx("(?<!\\p{L})bir (?=saat|gün|hafta|dakika)"), "1 ")
    private val YON = listOf("on ikiye" to 12, "on bire" to 11, "bire" to 1, "ikiye" to 2, "üçe" to 3, "dörde" to 4, "beşe" to 5, "altıya" to 6, "yediye" to 7, "sekize" to 8, "dokuza" to 9, "ona" to 10).map { (a, n) -> rx("(?<!\\p{L})$a(?!\\p{L})", true) to "$n'de" }
    private val BUCUGA = rx("(?<!\\p{L})(bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on bir|on iki|on) buçuğa(?!\\p{L})", true); private val GUN_VAR = rx("(?<!\\p{L})(?:yarın|bugün|öbür gün|haftaya|pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar|ayın|ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)", true)
    /** Yeni zaman: «yarım saat», «ona», «yarın sabah dokuza», «cumaya». Anlaşılmazsa null. */
    fun yeniZaman(eski: An, soz0: String, simdi: An): An? { SURE.find(sayi(soz0))?.let { g -> val n = (if (g[1] == "yarım") 30 else if (g[1] == "bir buçuk") 90 else g[1]!!.toInt() * 60) / (if (g[2]!!.startsWith("d")) 60 else 1) * (if (g[2] == "gün") 24 else if (g[2] == "hafta") 168 else 1); return eski.arti(if (GERIYE.containsMatchIn(duz(g[3] ?: ""))) -n else n) }
        var z = BUCUGA.replace(zamanDuz(soz0, simdi)) { it[1] + " buçukta" }; for ((a, b) in YON) z = a.replace(z, b); val gunlu = GUN_VAR.containsMatchIn(z); val t = ZamanSoz.sayiDegistir(ZamanSoz.kucuk(z)); val saatli = Regex("\\d").containsMatchIn(ZamanSoz.tarihCoz(t, simdi).second); val dilim = rx("sabah|akşam|gece|öğle").containsMatchIn(t)
        val tarih = ZamanSoz.tarihCoz(t, simdi).first; val x = ZamanSoz.zamanCoz(z, simdi).first
        if (!saatli && !dilim) return (tarih ?: x?.gun)?.let { An(it, eski.dk) }; x ?: return null; if (tarih != null) return An(tarih, x.dk); if (gunlu) return x
        val adaylar = if (dilim) listOf(An(eski.gun, x.dk)) else listOf(x.dk % 720, x.dk % 720 + 720).map { An(eski.gun, it) }; return adaylar.minByOrNull { Math.abs(it.t - eski.t) } }

    // ---- notlar, listeler
    private val LISTEYE = rx("^(?:şu\\s+|bizim\\s+)?(?:listeye|listeme|listemize|listenin sonuna)\\s+(?:şunu\\s+|şunları\\s+|bir de\\s+|bi de\\s+)?(.+?)\\s+(?:da\\s+|de\\s+)?(?:ekle|yaz|koy|at)(?:r mısın|r misin|ar mısın|er misin|sana|sene|ıver|iver)?[.!]*$", true)
    private val CIKAR = rx("^(?:(.{2,40}?)\\s+)?(?:listesinden|listemizden|listemden|listeden|notundan)\\s+(.{2,60}?)\\s+(?:çıkar|sil|kaldır|çıkart)(?:ır mısın|ar mısın|er misin|sana|sene|ıver|iver)?[.!]*$", true)
    private val ALDIM = rx("^(.{2,40}?)[ıiuü]?\\s+(?:aldım|hallettim|yaptım|tamamladım),?\\s+(?:listeden\\s+)?(?:işaretle|çıkar|sil|çiz|tik at)\\p{L}*[.!]*$", true)
    private val NOT_SOR = r("^not(?:larim|larimiz|lar)(?:da|in icinde)? (.{2,40}?) (?:neydi|ne|nedir|kacti|kac|kac yaz\\w*|ne yaz\\w*|yaziyor mu|nerede\\w*|vardi|nasildi)$|^(.{2,40}?) (?:neydi|kacti|ne|nerede) not(?:larimda|larda)$|^(.{3,40}?) (?:(?:ne|kac|nereye|nasil|ne kadar|kim) )?(?:diye )?(?:yazmistim|not almistim|not etmistim|kaydetmistim|not aldim)$")
    private val NOT_BUL = r("^(?:bana )?(?:(?:gecen\\w*|dun\\w*|onceki gun|gecenlerde|az once) )?(?:(?:yazdigim|aldigim|ettigim|ekledigim|kaydettigim) )?(.{2,30}?)(?: ile ilgili| ilgili| hakkinda\\w*| icin| gecen| hakkindaki| yazan)? not(?:larimi|larim|larini|lari|lar|unu|umu|u)? (?:bul|goster|ac|getir|ara|cikar|neydi|nerede|bak)(?:ar m[iu]s[iu]n|er m[iu]s[iu]n|[iu]r m[iu]s[iu]n|sana|sene)?$")
    private val SON_NOT = r("^(?:bana )?(?:en )?son (?:yazdigim |aldigim |ekledigim )?not(?:umu|um|u)? (oku|ac|goster|getir|neydi|ne|soyle)\\w*(?: m[iu]s[iu]n)?$"); private val ZAMIR = r("^(?:bu|su|o|bunu|sunu|onu|bir|butun|tum|yeni|benim|hatirlat\\w*|alarm\\w*)$")
    private fun ciplak(s: String) = s.trim().replace(rx("['’][yn]?[ıiuü]$", true), "").trim()
    fun notlar(m0: String, s: String): Is? { SON_NOT.find(s)?.let { return Is.NotSon(it.groupValues[1].let { x -> x.startsWith("ok") || x.startsWith("ne") || x.startsWith("soy") }) }
        LISTEYE.find(m0)?.let { return Is.NotaEkle("", it[1]!!.trim()) }
        CIKAR.find(m0)?.let { g -> val n = g[2]!!; if (!ZAMIR.matches(duz(n))) return Is.ListeCikar((g[1] ?: "").replace(rx("^(?:benim|şu|bizim)\\s+", true), "").trim(), ciplak(n)) }; ALDIM.find(m0)?.let { return Is.ListeCikar("", ciplak(it[1]!!)) }
        NOT_SOR.find(s)?.let { g -> val x = konu(g.groupValues.drop(1).first { it.isNotEmpty() }); if (!ZAMIR.matches(x) && !HATIRLATMALI.containsMatchIn(x)) return Is.NotSor(x) }
        NOT_BUL.find(s)?.let { g -> val x = g.groupValues[1].trim(); if (!ZAMIR.matches(x) && !HATIRLATMALI.containsMatchIn(x)) return Is.NotAra(x) }; return null }
    private val HATIRLATMALI = r("\\b(?:hatirlat|alarm|mesaj|tablo)")

    // ---- tablodan toplam
    private val MASRAFA = rx("^(?:(.{2,60}?)\\s+)?(masraf|gider|harcama)(?:lar)?(?:[ıi]m)?(?:a|e)\\s+(?:(.{2,100}?)\\s+)?(?:yaz|ekle|işle|gir|kaydet|at)(?:ar mısın|er misin|sana|sene|ıver|iver)?[.!]*$", true)
    /** «Masraflara 1200 lira elektrik faturası yaz», «300 liraya simit aldım, masrafa yaz» → (masraf, kayıt) */
    fun masrafa(m: String): Pair<String, String>? = MASRAFA.find(m)?.let { g -> val x = (g[1] ?: g[3])?.trim()?.trimEnd(',') ?: return null; if (g[1] != null && g[3] != null || !Regex("\\d|(?iu)(?:yüz|bin|lira|tl)").containsMatchIn(x)) null else ZamanSoz.kucuk(g[2]!!) to x }
    private const val SURE_ = "bugün|dün|bu hafta|geçen hafta|bu ay|geçen ay|bu yıl|bu sene|geçen yıl|geçen sene"
    private val TOPLAM1 = rx("^(?:(?:benim|bizim)\\s+)?(.{2,40}?)\\s+tablosu(?:nda|nun|ndaki)?\\s+(?:(?:($SURE_)(?:ki|kü|nun|ın|in)?|toplam\\p{L}*|genel|ne kadar|kaç|kaç para|lira|para|nedir|ne|tuttu|tutuyor|tutar|etti|ediyor|eder|var|olmuş|oldu|yapıyor|yaptı|yapmış|harcama|masraf)\\s*)+[?.]*$", true)
    private val TOPLAM2 = rx("^(?:($SURE_)(?:ki)?\\s+)?(?:toplam\\s+)?(?:ne kadar|kaç (?:lira|para|tl)|ne)\\s+(?:para\\s+)?(?:(masraf|gider|harcama|gelir|satış|ciro)\\p{L}*\\s+)?(?:yap|et|ol|var|harca|git|çık)\\p{L}*(?:\\s+(?:acaba|ben|benim))?[?.]*$", true); private val TOPLAM2B = rx("^(?:($SURE_)(?:ki)?\\s+)?(?:toplam\\s+)?(masraf|gider|harcama)\\p{L}*\\s+(?:toplam\\p{L}*\\s+)?(?:ne kadar|kaç (?:lira|para|tl)|ne|nedir)(?:\\s+\\p{L}+)?[?.]*$", true)
    private val TOPLAM3 = rx("^(?:($SURE_)(?:ki)?\\s+)?(.{1,30}?[ae])\\s+(?:toplam\\s+)?(?:ne kadar|kaç (?:lira|para|tl))\\s+(?:para\\s+)?(?:harca|ver|öde|git|yatır)\\p{L}*(?:\\s+(?:$SURE_))?[?.]*$", true); private val SURELI = rx("($SURE_)", true)
    fun tablo(m0: String): Is.TabloTopla? { TOPLAM1.find(m0)?.let { g -> if (rx("toplam|ne kadar|kaç", true).containsMatchIn(m0)) return Is.TabloTopla(g[1]!!.trim(), ZamanSoz.kucuk(SURELI.find(m0)?.value ?: ""), "") }
        TOPLAM2B.find(m0)?.let { g -> return Is.TabloTopla(ZamanSoz.kucuk(g[2]!!), ZamanSoz.kucuk(g[1] ?: ""), "") }
        TOPLAM2.find(m0)?.let { g -> if (g[2] != null || rx("harca", true).containsMatchIn(m0)) return Is.TabloTopla(ZamanSoz.kucuk(g[2] ?: "masraf"), ZamanSoz.kucuk(g[1] ?: ""), "") }
        TOPLAM3.find(m0)?.let { g -> val n = g[2]!!.trim(); if (!r("^(?:ban|san|on|bun|sun|biz|siz|kim|ner|bura|ora)\\w{0,3}$").matches(duz(n))) return Is.TabloTopla("masraf", ZamanSoz.kucuk(SURELI.find(m0)?.value ?: ""), n) }; return null }
    /** Söylenen sürenin ilk ve son günü (epoch gün); boşsa null. */
    fun sureGun(s: String, b: Int): IntRange? { val h = Math.floorMod(b + 3, 7); val (y, a, d) = An.tarih(b); return when (s) { "bugün" -> b..b; "dün" -> b - 1..b - 1; "bu hafta" -> b - h..b; "geçen hafta" -> b - h - 7..b - h - 1; "bu ay" -> b - d + 1..b; "geçen ay" -> { val (gy, ga) = if (a == 1) y - 1 to 12 else y to a - 1; An.gunNo(gy, ga, 1)..b - d }; "bu yıl", "bu sene" -> An.gunNo(y, 1, 1)..b; "geçen yıl", "geçen sene" -> An.gunNo(y - 1, 1, 1)..An.gunNo(y, 1, 1) - 1; else -> null } }

    // ---- döviz ve hava (internetten)
    private val PARA = listOf("USD" to "dolar\\w*|amerikan dolari", "EUR" to "euro\\w*|avro\\w*|yuro\\w*", "GBP" to "sterlin\\w*|pound\\w*|ingiliz sterlini", "CHF" to "(?:isvicre )?frang?k?i?\\w*", "SAR" to "(?:suudi )?riyal\\w*", "RUB" to "(?:rus )?ruble\\w*", "JPY" to "(?:japon )?yen\\w*", "AZN" to "manat\\w*", "BGN" to "leva\\w*")
    private val DOVIZ = PARA.map { (k, p) -> k to r("^(?:bugun |su an |simdi )?(?:(.{1,30}?) )?(?:$p) (?:bugun |su an |simdi )?(?:kac lira|kac tl|kac para|ne kadar|kac|kuru\\w*|kac turk lirasi)(?: (?:oldu|olmus|eder|ediyor|yapar|yapiyor|simdi|bugun|ne|nedir|kac|lira|tl|ne kadar))*$") }; private val TERS = PARA.map { (k, p) -> k to r("^(.{1,30}?) (?:lira|tl|turk lirasi) (?:kac|ne kadar) (?:$p)(?: (?:eder|ediyor|yapar|yapiyor))*$") }
    private val ALTIN = r("^(?:bugun )?(?:(gram|ceyrek|yarim|tam|cumhuriyet|ata) )?altin\\w*(?: fiyat\\w*)? (?:kac\\w*|ne kadar|ne|nedir|fiyat\\w*)(?: \\w+){0,2}$")
    fun doviz(s: String): Is? { for ((k, x) in TERS) x.find(s)?.let { g -> SayiSoz.tek(g.groupValues[1])?.let { return Is.Doviz(it, k, true) } }; for ((k, x) in DOVIZ) x.find(s)?.let { g -> val n = g.groupValues[1]; (if (n.isEmpty()) java.math.BigDecimal.ONE else SayiSoz.tek(n))?.let { return Is.Doviz(it, k, false) } }
        ALTIN.find(s)?.let { return Is.Bak((it.groupValues[1].ifEmpty { "gram" }).replace("ceyrek", "çeyrek").replace("yarim", "yarım") + " altın fiyatı") }; return null }
    private val HAVA = r("\\bhava(?:lar|si|nin|yi)?\\b|\\byagmur\\w*|\\bkar (?:yag|var)|\\byagis\\w*|\\bsemsiye\\w*|\\bkac derece\\b|\\bdon (?:olur|var|olacak)"); private val HAVA_SORU = r("\\b(?:nasil\\w*|durumu\\w*|kac derece|yag(?:acak|ar|iyor)\\w* m[iu]\\w*|var mi|olacak\\w*|olur mu|alayim mi|soyle|soguk mu|sicak mi|gerekir mi|lazim mi)\\b")
    private val HAVA_DEGIL = r("\\b(?:yaz|ara|ac|not|ekle|hatirlat\\w*|google\\w*|chrome\\w*|youtube\\w*|filtre\\w*|yolu|yollari|alani\\w*|limani\\w*|yastigi\\w*|parasi)\\b")
    private val HAVA_SOZ = r("\\b(?:hava\\w*|durumu\\w*|nasil\\w*|yagmur\\w*|kar|yagis\\w*|yag\\w+|m[iu]\\w*|semsiye\\w*|kac|derece|bugun\\w*|yarin\\w*|obur gun\\w*|olacak\\w*|olur|var|alayim|sabah|aksam|gece|hafta|sonu\\w*|bu|$GUNLER|gunu|soyle\\w*|bana|soguk|sicak|disari\\w*|don|gerekir|lazim|su an|simdi|acaba|bir|bak\\w*|icin|orada|burada|dusunuyor\\w*|goster\\w*|gibi)\\b")
    fun hava(m0: String, s: String, simdi: An): Is.Hava? { if (HAVA_DEGIL.containsMatchIn(s) || !HAVA.containsMatchIn(s) || !HAVA_SORU.containsMatchIn(s) || s.split(' ').size > 9) return null
        val kalan = HAVA_SOZ.replace(s, " ").replace(Regex("\\s+"), " ").trim(); var yer = ""
        if (kalan.isNotEmpty()) { if (kalan.split(' ').size > 2) return null; val g = r("^(.{3,30}?)(?:['’]?(?:n?[dt]a|n?[dt]e|n[iu]n|[iu]n))?$").find(kalan) ?: return null; val ekli = g.groupValues[1].length < kalan.length; val ham = m0.split(Regex("\\s+")).firstOrNull { duz(it).startsWith(g.groupValues[1].split(' ')[0]) } ?: return null; if (!ekli && !ham[0].isUpperCase()) return null
            val n = g.groupValues[1].split(' ').size; val w = m0.split(Regex("\\s+")); val i = w.indexOf(ham); yer = ZamanSoz.buyut(w.subList(i, minOf(w.size, i + n)).joinToString(" ").take(g.groupValues[1].length)) }
        val h = simdi.hafta; val g = when { "obur gun" in s -> 2; "yarin" in s -> 1; "hafta sonu" in s -> maxOf(0, 5 - h); r("\\bbu hafta\\b|\\bhaftalik\\b").containsMatchIn(s) -> -1; else -> r("\\b($GUNLER)\\b").find(s)?.let { val f = Math.floorMod(GUNLER.split("|").indexOf(it.value) - h, 7); if (f == 0) 0 else f } ?: 0 }
        return Is.Hava(yer, g, r("yagmur|yagis|semsiye|\\bkar ").containsMatchIn(s)) }
}

/** «Üç kilo kaç gram», «5 metre kaç santim». Söz [Isler.sade] ile sadeleşmiş gelir. */
object Birim {
    private class B(val ad: String, val tur: Int, val k: String, val s: String)
    private val L = listOf(B("gram", 0, "1", "gram|gr|g"), B("kilo", 0, "1000", "kilo|kilogram|kg"), B("ton", 0, "1000000", "ton"), B("miligram", 0, "0.001", "miligram|mg"), B("milimetre", 1, "1", "milim|milimetre|mm"), B("santim", 1, "10", "santim|santimetre|cm"), B("metre", 1, "1000", "metre|mt|m"), B("kilometre", 1, "1000000", "kilometre|km"), B("inç", 1, "25.4", "inc|inch"),
        B("mililitre", 2, "1", "mililitre|ml"), B("litre", 2, "1000", "litre|lt|l"), B("metreküp", 2, "1000000", "metrekup|m3"), B("metrekare", 3, "1", "metrekare|m2"), B("dönüm", 3, "1000", "donum"), B("hektar", 3, "10000", "hektar"), B("saniye", 4, "1", "saniye|sn"), B("dakika", 4, "60", "dakika|dk"), B("saat", 4, "3600", "saat"), B("gün", 4, "86400", "gun"), B("hafta", 4, "604800", "hafta"))
    private val AD = L.joinToString("|") { it.s }; private val R = Regex("^(?:(.{1,30}?) )?($AD) (?:kac|ne kadar) ($AD)(?: (?:eder|yapar|ediyor|yapiyor|olur|var))?$")
    fun coz(s: String): String? { val g = R.find(s)?.groupValues ?: return null; val a = L.first { g[2] in it.s.split("|") }; val b = L.first { g[3] in it.s.split("|") }; if (a.tur != b.tur || a === b) return null; val n = if (g[1].isEmpty()) java.math.BigDecimal.ONE else if (g[1] == "yarim") java.math.BigDecimal("0.5") else SayiSoz.tek(g[1]) ?: return null
        return "${SayiSoz.yaz(n)} ${a.ad} = ${SayiSoz.yaz(n.multiply(java.math.BigDecimal(a.k)).divide(java.math.BigDecimal(b.k), java.math.MathContext(20)))} ${b.ad}." }
}
