package com.bilgin.soz

/**
 * «Yarın sabah sekizde un siparişini hatırlat» → ne zaman, ne, ne sıklıkta. İnternet gerekmez.
 * Depo'daki sistem/depo/jarvis.py + anla.py söz kurallarının telefondaki eşidir; ikisi sistem/testler/telefon/soz_karsilastir.py ile yan yana denenir.
 */
object ZamanSoz {
    data class Hatirlatma(val zaman: An?, val metin: String, val tekrar: String?, /** «alarm kur», «uyandır»: hep sesli çalar */ val alarm: Boolean = false)

    val SAYI = linkedMapOf("bir" to 1, "iki" to 2, "üç" to 3, "dört" to 4, "beş" to 5, "altı" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9, "on" to 10, "on bir" to 11, "on iki" to 12, "yirmi" to 20, "otuz" to 30, "kırk" to 40, "kırk beş" to 45, "elli" to 50)
    private val SAYI_EK = linkedMapOf("birde" to 1, "ikide" to 2, "üçte" to 3, "dörtte" to 4, "beşte" to 5, "altıda" to 6, "yedide" to 7, "sekizde" to 8, "dokuzda" to 9, "onda" to 10, "on birde" to 11, "on ikide" to 12)
    private val GUNLER = linkedMapOf("pazartesi" to 0, "salı" to 1, "çarşamba" to 2, "perşembe" to 3, "cuma" to 4, "cumartesi" to 5, "pazar" to 6)
    private val AYLAR = listOf("ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık")
    private val AY = AYLAR.joinToString("|"); private const val GUN = "pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar"
    private val ONLAR = mapOf("on" to 10, "yirmi" to 20, "otuz" to 30, "kırk" to 40, "elli" to 50)
    private val BIRLER = mapOf("bir" to 1, "iki" to 2, "üç" to 3, "dört" to 4, "beş" to 5, "altı" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9)
    private const val B9 = "bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz"
    fun kucuk(t: String) = t.replace("I", "ı").replace("İ", "i").lowercase(java.util.Locale.ROOT)
    /** Türkçe harfsiz yazılan zaman sözleri («yarin aksam uc bucukta») düzeltilir; başka hiçbir sözcüğe dokunulmaz. */
    private val HARFSIZ = listOf("yarin" to "yarın", "bugun" to "bugün", "obur" to "öbür", "aksam" to "akşam", "ogle" to "öğle", "sali" to "salı", "carsamba" to "çarşamba", "persembe" to "perşembe", "bucuk" to "buçuk", "hatirlat" to "hatırlat", "yarim" to "yarım", "agustos" to "ağustos", "eylul" to "eylül", "kasim" to "kasım", "aralik" to "aralık", "subat" to "şubat", "icinde" to "içinde").map { (a, b) -> Regex(trDesen("(?<![\\p{L}])$a(?=ki(?![\\p{L}])|(?:[dt][ae]n?|[iıuü]|y?[ae]|n?[iı]n|n|leyin|ti?ci|sana|ma|lar[iı]?)?(?![\\p{L}]))"), RegexOption.IGNORE_CASE) to b } +
        listOf("uc" to "üç", "dort" to "dört", "bes" to "beş", "alti" to "altı", "kirk" to "kırk").flatMap { (a, b) -> listOf(Regex(trDesen("(?<![\\p{L}])$a(?=[dt][ae](?:n)?(?![\\p{L}])|\\s+(?:dakika|dk|saat|gun|gün|hafta|ay|bu[cç]uk(?:ta)?)(?![\\p{L}]))"), RegexOption.IGNORE_CASE) to b, Regex(trDesen("(?<=saat )$a(?![\\p{L}])"), RegexOption.IGNORE_CASE) to b) } +
        listOf(trR("(?iu)(?<=(?:her|öbür|bir|iki|üç|dört|beş|\\d) )gun(?=(?:l[ae]r|de|den|u)?(?!\\p{L}))") to "gün")
    fun harfle(m: String): String { var s = m; for ((r, y) in HARFSIZ) s = r.replace(s) { if (it.value[0].isUpperCase()) buyut(y) else y }; return AYRI_EK.replace(s, "$1'$2") }
    private val AYRI_EK = Regex("(\\b\\d{1,2}[:.]\\d{2}|(?<=saat )\\d{1,2}) ([dt][ae])(?![\\p{L}])")
    fun buyut(s: String) = if (s.isEmpty()) s else (if (s[0] == 'i') "İ" else if (s[0] == 'ı') "I" else s[0].uppercase()) + s.substring(1)

    private val IKILI = rx("\\b(on|yirmi|otuz|kırk|elli)\\s+($B9)\\b(?= (?:dakika|dk|saat|gün|$AY))")
    private val EKLI = SAYI_EK.keys.sortedByDescending { it.length }.map { rx("\\b$it\\b") to "${SAYI_EK[it]}'de" }
    private val YALIN = SAYI.keys.sortedByDescending { it.length }.map { rx("\\b$it\\b(?= (dakika|dk|saat|gün|buçuk|yarım))") to SAYI[it].toString() }
    fun sayiDegistir(m: String): String { var t = IKILI.replace(m) { (ONLAR[it[1]!!]!! + BIRLER[it[2]!!]!!).toString() }; for ((r, y) in EKLI) t = r.replace(t, y); for ((r, y) in YALIN) t = r.replace(t, y); return t }

    /** Şu anki saniye. «Bir dakika sonra» 11:46:50'de söylenince 10 saniye sonra değil, 11:48'de çalsın. */
    @JvmField var saniye: () -> Int = { 0 }
    private val SONRA = rx("(\\d+)\\s*(dakika|dk|saat|gün)\\s*(sonra|içinde)"); private val YARIM_SONRA = rx("yarım saat (sonra|içinde)"); private val OBUR = rx("\\b(yarından sonra|öbür gün|öbürgün)\\b"); private val YARIN = rx("\\byarın\\b"); private val BUGUN = rx("\\bbugün\\b")
    private val GUN_R = GUNLER.map { (ad, no) -> Triple(ad, no, rx("\\b$ad((?:\\s+günü)?|ya|ye|a|e|ı|i)?\\b")) }; private val PZT = rx("\\bpazartesi\\b"); private val DILIM = rx("\\b(sabah|öğlen|öğleden sonra|akşam|gece)(?:ı|si)?\\b")
    private val SD1 = rx("(?:saat\\s*)?\\b(\\d{1,2})[:.](\\d{2})\\b(?:'?(?:de|da|te|ta))?")
    private val SD2 = listOf(rx("(?:saat\\s*)?\\b(\\d{1,2})\\s*(buçu[kğ]a?|yarım)?\\s*(?:'?(?:de|da|te|ta|ye|ya|ğa|ga)|'e|'a)\\b"), rx("\\bsaat\\s*(\\d{1,2})\\s*(buçu[kğ]a?|yarım)?\\b"), rx("\\b(\\d{1,2})\\s*(buçu[kğ]a?|yarım)\\b"), rx("\\b(\\d{1,2})\\s*(buçu[kğ]a?|yarım)?\\s*gibi\\b"))
    private val UYANDIR_SD = rx("uyandır|\\d[:.]\\d\\d")

    /** (an ya da null, zaman sözü çıkarılmış metin) */
    fun zamanCoz(metin: String, simdi: An, gunsuz: Boolean = false): Pair<An?, String> {
        val t = sayiDegistir(kucuk(metin)); var kalan = t
        SONRA.find(t)?.let { m -> val n = m[1]!!.toLong(); if (n > 100000) return null to t; return simdi.arti((if (n <= 15 && m[2].let { it == "dakika" || it == "dk" } && saniye() >= 30) 1 else 0) + (n * when (m[2]) { "saat" -> 60; "gün" -> 1440; else -> 1 }).toInt()) to t.replace(m.value, " ") }
        YARIM_SONRA.find(t)?.let { return simdi.arti(30) to t.replace(it.value, " ") }
        var gun = simdi.gun; var gi: String? = null; val ob = OBUR.find(t)
        if (ob != null) { gun += 2; gi = ob.value } else if (YARIN.containsMatchIn(t)) { gun += 1; gi = "yarın" } else if (BUGUN.containsMatchIn(t)) gi = "bugün"
        else if (!gunsuz) for ((ad, no, r) in GUN_R) { val m = r.find(t) ?: continue; if (ad == "pazar" && PZT.containsMatchIn(t)) continue; val f = Math.floorMod(no - simdi.hafta, 7); gun += if (f == 0) 7 else f; gi = m.value; kalan = kalan.replaceRange(m.range, " "); break }
        if (gi != null && kalan === t) kalan = kalan.replaceFirst(gi, " ")
        val dilim = DILIM.find(t)?.let { kalan = kalan.replaceFirst(it.value, " "); it[1] }
        var saat: Int? = null; var dk = 0
        var m = SD1.find(t)
        if (m != null) { saat = m[1]!!.toInt(); dk = m[2]!!.toInt() } else { m = SD2.firstNotNullOfOrNull { it.find(t) }; if (m != null) { saat = m[1]!!.toInt(); dk = if (m[2] != null) 30 else 0 } }
        if (m != null) kalan = kalan.replaceFirst(m.value, " ")
        if (saat == null) { if (gi != null || dilim != null) { saat = mapOf("sabah" to 9, "öğlen" to 12, "öğleden sonra" to 15, "akşam" to 19, "gece" to 22)[dilim] ?: 9; dk = 0 } else return null to t }
        if (saat > 23 || dk > 59) return null to t
        if ((dilim == "akşam" || dilim == "öğleden sonra") && saat < 12) saat += 12
        if (dilim == null && saat in 1..4 && (gi != null || gunsuz) && !UYANDIR_SD.containsMatchIn(t)) saat += 12
        if (dilim == "gece" && saat in 6..11) saat += 12
        if (dilim == "öğlen" && saat < 6) saat += 12
        var z = An(gun, saat * 60 + dk)
        if (z <= simdi && gi == "bugün" && dilim == null && saat < 12 && z.arti(720) > simdi) z = z.arti(720)
        if (z <= simdi && gi == null) z = if (dilim == null && saat < 12 && z.arti(720) > simdi) z.arti(720) else An(z.gun + 1, z.dk)
        return z to kalan
    }

    private val BIR_ = BIRLER.toMutableMap().apply { remove("dört"); put("dörd", 4) }
    private val GUN_SAYISI = rx("(\\bay(?:ın)?\\s+)(?:(on|yirmi|otuz)\\s*)?(?:(bir|iki|üç|dörd|beş|altı|yedi|sekiz|dokuz))?((?:s?[iıuü]n)d[ea]|s?[iıuü])\\b")
    private fun gunSayisi(t: String) = GUN_SAYISI.replace(t) { m -> val n = (mapOf("on" to 10, "yirmi" to 20, "otuz" to 30)[m[2]] ?: 0) + (BIR_[m[3]] ?: 0); if (n > 0) "${m[1]}${n}inde" else m.value }
    private const val EK_GUN = "(\\d{1,2})\\W{0,2}(?:s?[iıuü])?(?:nd[ea])?(?:\\s+günü)?"
    private val T1 = rx("\\bher ay başı(?:nda)?\\b"); private val T2 = rx("\\bher ay (?=sonu)|(?<!bu )\\bay (?=sonu)"); private val T3 = rx("\\bay başı(?:nda)?\\b")
    private val HER_AY = rx("\\bher ay(?:ın)?\\s+(?:(son(?:u|unda)?)(?:\\s+günü(?:nde)?)?|$EK_GUN)(?!\\w)")
    private val H_ICI = rx("\\bhafta içi(?:leri)?\\b\\s*(?:her ?gün|her)?"); private val H_SON = rx("\\bhafta son(?:u\\w*|ları\\w*)\\b\\s*(?:her ?gün|her)?"); private val HER = rx("\\bher\\b"); private val HER_S = rx("\\bher\\b|sonları")
    private val GAD = GUNLER.keys.sortedByDescending { it.length }.joinToString("|"); private val GAD_R = rx(GAD)
    private val GUNLERI = rx("\\bher (?:(?:$GAD)\\b[\\s,]*(?:ve |ile )?)+(?:günü|gün)?|\\b(?:(?:$GAD)\\b[\\s,]*(?:ve |ile )?)+günleri|\\b(?:$GAD)l[ea]r[iı]\\b"); private val HER_GUN = rx("\\b(?:her ?gün\\b|her (?=sabah|akşam|gece|öğlen))\\s*")
    private val YILLIK = rx("\\bher (?:yıl|sene)\\b|\\b(?:yılda|senede) bir(?: kere| kez| defa)?\\b")
    /** «gün aşırı», «iki günde bir», «her 3 haftada bir», «altı ayda bir» */
    private val ARAYLA by lazy { rx("\\b(?:her )?(?:(\\d{1,2}|${SAYI.keys.sortedByDescending { it.length }.joinToString("|")}) (gün|hafta|ay)(?:de|da|te|ta) bir(?: kere| kez| defa)?|gün ?aşırı)\\b") }
    private val GAD_GUN = rx("(?<!\\p{L})(?:$GAD)(?!\\p{L})"); private val BASLA = rx("\\b(?:itibaren|başla\\w*)\\b|(?<=yarın|bugün)(?:dan|den)\\b")
    /** (tekrar ya da null, tekrar sözü çıkarılmış metin) */
    fun tekrarCoz(t: String): Pair<String?, String> {
        val u = gunSayisi(T3.replace(T2.replace(T1.replace(t, "her ayın 1inde"), "her ayın "), "her ayın 1inde"))
        HER_AY.find(u)?.let { a -> if (a[1] != null || a[2]!!.toInt() in 1..31) return "ay:${if (a[1] != null) 31 else a[2]!!.toInt()}" to u.replace(a.value, " ") }
        val hi = H_ICI.find(t); val hs = H_SON.find(t)
        if (hi != null || hs != null && HER_S.containsMatchIn(t)) return (if (hi != null) "0,1,2,3,4" else "5,6") to HER.replace(t.replace((hi ?: hs)!!.value, " "), " ")
        GUNLERI.find(t)?.let { g -> return GAD_R.findAll(g.value).map { GUNLER[it.value]!! }.toSortedSet().joinToString(",") to t.replace(g.value, " ") }
        HER_GUN.find(t)?.let { return "0,1,2,3,4,5,6" to t.replaceFirst(it.value, " ") }
        return null to t
    }

    private val ADET = "(yarım|bir buçuk|\\d+|${SAYI.keys.sortedByDescending { it.length }.joinToString("|")})"
    private val ARALIK = rx("\\b(?:her saat(?:\\s+baş(?:ı|ında))?(?!\\s*\\d)|saat baş(?:ı|ında|ları|larında)(?:\\s+bir)?|saatte bir|(?:her\\s+)?$ADET\\s*(saat|dakika|dk)(?:'?[td][ae]\\s+bir(?:\\s+(?:kere|kez|defa))?|\\s+(?:ara|arayla|aralıkla|aralıklarla|aralıklı|arada bir)))\\b")
    private const val SAATLI = "(?:(sabah|öğlen|öğleden sonra|akşam|gece)\\s+)?(?:saat\\s+)?(\\d{1,2})(?:[:.](\\d{2})|\\s*(buçu[kğ]))?\\s*"
    private val BASTAN = rx("\\b$SAATLI'?(?:(?:[dt][ae]n)(?:\\s+(?:itibaren|sonra|başla\\w*))?|(?:[dt][ae])\\s+başla\\w*|(?:ile|-)(?=\\s*(?:sabah|akşam|gece|öğlen|saat)?\\s*\\d))(?!\\w)")
    private val KADAR = rx("\\b$SAATLI'?(?:[yğ]?[ae])?\\s*(?:kadar|arası(?:nda)?)\\b"); private val DILIM_SON = rx("\\b(öğlene|öğleye|akşama|geceye|gece yarısına|yatana|gün boyu)(?:\\s+kadar)?\\b")
    private fun saatDk(m: MatchResult, enAz: Int? = null): Int? { val d0 = m[1]; var s = m[2]!!.toInt(); val d = m[3]?.toInt() ?: if (m[4] != null) 30 else 0; if (s > 24 || d > 59) return null; if (s == 24) s = 0
        if (s < 12 && (d0 == "akşam" || d0 == "öğleden sonra" || d0 == "gece" && s >= 6 || d0 == "öğlen" && s < 6)) s += 12; if (enAz != null && d0 == null && s < 12 && s * 60 + d <= enAz) s += 12; return s * 60 + d }
    private val A1 = rx("\\b(?:her ?gün|her (?=sabah|akşam))"); private val A2 = rx("\\bher ?gün\\b|\\bher (?=sabah|akşam)"); private val A3 = rx("\\byarın(?:dan)?\\b"); private val A4 = rx("\\b(?:yarın(?:dan)?|bugün)\\b"); private val A5 = rx("\\b(?:başla\\w*|itibaren|boyunca|aralık\\w*|sabah|akşam)\\b"); private val RAKAM = rx("\\d")
    /** «8'den 18'e kadar saat başı» → hatırlatma ya da null. */
    fun aralikCoz(t0: String, simdi: An): Hatirlatma? {
        val t = sayiDegistir(t0); val m = ARALIK.find(t) ?: return null; val a = m[1]; val br = m[2]
        val n = if (a == null && br == null) 60 else if (br == "saat" && a == "yarım") 30 else if (br == "saat" && a == "bir buçuk") 90 else (a!!.toIntOrNull() ?: SAYI[a] ?: 0) * if (br == "saat") 60 else 1
        if (n !in 5..720) return null
        var k = t.replaceFirst(m.value, " "); val hi = H_ICI.containsMatchIn(k); val hs = !hi && H_SON.containsMatchIn(k); if (hi) k = H_ICI.replace(k, " ") else if (hs) k = H_SON.replace(k, " "); val gun = hi || hs || A1.containsMatchIn(k); k = A2.replace(k, " "); var yarin = A3.containsMatchIn(k); k = A4.replace(k, " ")
        val b = BASTAN.find(k); var bas = b?.let { saatDk(it) }; if (b != null) k = k.replaceFirst(b.value, " ")
        val s = KADAR.find(k); val ds = DILIM_SON.find(k)
        var son: Int? = if (s != null) saatDk(s, bas ?: if (yarin || gun) null else simdi.dk) else if (ds != null) when (ds[1]!![0]) { 'ö' -> 720; 'a' -> 1140; else -> if (ds[1] != "gece yarısına") 1320 else 1439 } else null
        if (s != null) k = k.replaceFirst(s.value, " ") else if (ds != null) k = k.replaceFirst(ds.value, " ")
        if (bas == null) { val (z, kl) = zamanCoz(k, An(simdi.gun, 0), true); if (z != null && RAKAM.containsMatchIn(k)) { bas = z.dk; k = kl } }
        if (bas == null && (yarin || gun)) bas = 540
        if (bas == null) { bas = if (n % 60 == 0) (simdi.dk / 60 + 1) * 60 else simdi.dk + n; if (bas >= 1440) { bas %= 1440; yarin = true } }
        if (son == null) son = if (bas < 1260) 1320 else 1439
        if (son < bas) son = 1439
        var g = simdi.gun + if (yarin) 1 else 0; if (!gun && !yarin && son <= simdi.dk) g++
        val tk = "dk:$n@${An(0, bas).saatYazi}-${An(0, son).saatYazi}" + if (hi) "#g01234" else if (hs) "#g56" else if (gun) "" else "#" + An.iso(g)
        val ilk = Tekrar.sonraki(An(g, bas).arti(-1), tk, maxOf(simdi, An(g, 0).arti(-1))) ?: return null
        return Hatirlatma(ilk, A5.replace(k, " "), tk)
    }

    private val TA = rx("\\b(?:haftaya bugün|bir hafta sonra(?: bugün)?|haftaya bu gün)\\b"); private val TB = rx("\\b(\\d{1,2})\\s+($AY)\\w*(?:\\W?(?:ta|te|da|de))?\\b"); private val TC = rx("\\bbu ay(?:ın)? son\\w*(?:\\s+günü(?:nde)?)?"); private val TD = rx("\\b(bu |gelecek |önümüzdeki )?ayın\\s+$EK_GUN(?!\\w)")
    private val TE = rx("\\b($AY)'?(?:ın|in)?\\s+(\\d{1,2})'?(?:s?[iıuü])?n[dd]e\\b"); private val TF = rx("\\b(\\d{1,2})'?(?:s?[iıuü])?n[dd]e\\b"); private val TG = rx("\\bhafta sonu\\w*\\b")
    /** (gün ya da null, metin) */
    fun tarihCoz(t: String, simdi: An): Pair<Int?, String> {
        TA.find(t)?.let { return simdi.gun + 7 to t.replace(it.value, " ") }
        val u = gunSayisi(t); val (y0, a0, g0) = An.tarih(simdi.gun)
        fun buyil(a: Int, g: Int): Int? = listOf(y0, y0 + 1).firstOrNull { g in 1..An.ayGun(it, a) && An.gunNo(it, a, g) >= simdi.gun }?.let { An.gunNo(it, a, g) }
        fun ayGunu(g: Int, sonraki: Boolean): Int { var y = y0; var a = a0; if (sonraki) { if (a == 12) { y++; a = 1 } else a++ }; return An.gunNo(y, a, minOf(g, An.ayGun(y, a))) }
        TB.find(u)?.let { m -> val g = buyil(AYLAR.indexOf(m[2]) + 1, m[1]!!.toInt()) ?: return null to t; return g to u.replace(m.value, " ") }
        TC.find(u)?.let { return An.gunNo(y0, a0, An.ayGun(y0, a0)) to u.replace(it.value, " ") }
        TD.find(u)?.let { m -> val g = m[2]!!.toInt(); if (g in 1..31) return ayGunu(g, (m[1] ?: "").trim() in listOf("gelecek", "önümüzdeki") || g < g0) to u.replace(m.value, " ") }
        TE.find(u)?.let { m -> if (m[2]!!.toInt() in 1..31) { val g = buyil(AYLAR.indexOf(m[1]) + 1, m[2]!!.toInt()) ?: return null to t; return g to u.replace(m.value, " ") } }
        TF.find(u)?.let { m -> val g = m[1]!!.toInt(); if (g in 1..31) return ayGunu(g, g < g0) to u.replace(m.value, " ") }
        TG.find(t)?.let { return simdi.gun + Math.floorMod(5 - simdi.hafta, 7) to t.replace(it.value, " ") }
        return null to t
    }

    val HATIRLAT = rx("(hatırlat|hatırla|alarm|beni uyandır|\\bbeni\\b.{1,30}\\buyandır|haber ver|\\bher .{0,30}\\buyandır)")
    private val TEMIZ = rx("\\b(bana|beni|lütfen|için|diye|bir|kur|kurar mısın|hatırlat\\w*|alarm\\w*|haber ver\\w*|saat(?=\\s*(?:\$|\\d))|haftaya)\\b"); private val BOSLUK = rx("[\\s,.;:!?]+")
    private fun temizMetin(t: String) = BOSLUK.replace(TEMIZ.replace(t, " "), " ").trim(' ', '-', '\'')
    private const val VAZGEC = "(?:hatta|yok|dur|daha\\s+doğrusu|doğrusu|tam|en\\s+iyisi|olmaz|hayır|yanlış|değil|gibi|doğru|civarı|falan|filan|yaklaşık|yahut|veya)"
    private const val SUF_T = "(?:'?(?:de|da|te|ta|ye|ya|ğa|ga)|'e|'a)"; private const val SUF = "$SUF_T?\\b"; private const val BELIRSIZ = "(?:gibi|doğru|civarı|yaklaşık|falan|filan)"
    private val SAAT_R = rx("(?:\\bsaat\\s+)?(?:\\d{1,2}\\s*(?:buçu[kğ]a?|yarım)\\s*$SUF|\\d{1,2}[:.]\\d{2}$SUF|\\d{1,2}(?!\\d)(?!'?(?:s?[iıuü])?nd[ea])(?=\\s*(?:$BELIRSIZ|$SUF_T))\\s*$SUF)")
    private val ARA_R = rx("(?:[\\s,;:!?…–—.]|$VAZGEC|\\s+(?:ve|ile)\\s+)*"); private val COK_BOSLUK = rx(" {2,}")
    /** «7 gibi, hatta 8'e, tam 8'e» → son söylenen saat kalır. */
    private fun saatKumeTemizle(t0: String): String {
        var t = t0; val m = SAAT_R.findAll(t).toList(); if (m.size < 2) return t
        val p = ArrayList<Triple<Int, Int, String>>(); var i = 0
        while (i < m.size) { var j = i; while (j + 1 < m.size && ARA_R.matches(t.substring(m[j].range.last + 1, m[j + 1].range.first))) j++; if (j > i) p.add(Triple(m[i].range.first, m[j].range.last + 1, m[j].value)); i = j + 1 }
        for ((a, b, y) in p.asReversed()) t = t.substring(0, a) + " " + y + " " + t.substring(b)
        return COK_BOSLUK.replace(t, " ")
    }

    private val UNUTTURMA = rx("\\b(?:sakın\\s+)?(?:bana\\s+)?(?:unutturma(?:yın|yasın)?|unutmayayım|unutmayalım|unutmıyım|aklıma getir|aklımda olsun|haber et|haberin olsun|(?:beni )?dürt(?: beni)?|ses ver|seslen|unutup duruyorum|hep unutuyorum|kaçırmayayım|kaçırmayalım|geç kalmayayım|geç kalmayalım|uyandır|(?:toplantı|randevu)(?:yı|yu|m)? (?:koy|ekle|yaz|ayarla))\\b")
    private val KALKMA = rx("\\b(?:kalkmam|uyanmam|ayakta olmam) (?:lazım|gerek\\w*|şart)\\b|\\b(?:kalkmalıyım|uyanmalıyım|beni kaldır(?:ır mısın)?|kaldır(?:ır mısın)? beni)\\b")
    private val ZAMANLI = rx("\\b(?:$GUN|yarın|bugün|akşam|sabah|öğlen|öğleden|gece|öbür gün|haftaya|saat\\w*|dakika\\w*|ayın|$AY|\\d{1,2})\\b")
    private const val GUN_SOZ = "\\b(?:$GUN|yarın|bugün|öbür gün|haftaya)\\b(?:\\s+günü)?"; private val GUN_SOZ_R = rx(GUN_SOZ); private val AYIR = rx("\\s*(?:[,;.]\\s*(?:bir\\s+de|bi\\s+de|ayrıca|sonra|ve)?|\\s(?:bir\\s+de|bi\\s+de|ayrıca|ve))\\s+(?=(?:$GUN_SOZ))")
    private const val SB = "(?:on bir|on iki|bir|iki|üç|dörd|beş|altı|yedi|sekiz|dokuz|on)"; private const val DKS = "(?:(?:on|yirmi|otuz|kırk|elli)(?: (?:$B9))?|$B9|çeyrek|\\d{1,2})"
    private val KALA = rx("\\b($SB|\\d{1,2})['’]?(?:[yn]?[ea])\\s+($DKS)\\s+(?:dakika\\s+)?(?:kala|var)\\b"); private val GECE = rx("\\b($SB|\\d{1,2})['’]?(?:[yn]?[ıiuü])\\s+($DKS)\\s+(?:dakika\\s+)?geçe\\b")
    private val SAAT_DK = rx("\\b((?:on|yirmi)(?: (?:$B9))?|$B9|\\d{1,2})\\s+(otuz(?: beş)?|kırk(?: beş)?|elli(?: beş)?|yirmi(?: beş)?|on(?: beş)?)(?:['’]?(?:da|de|ta|te))\\b(?!\\s+(?:dakika|saat|gün))")
    private val AY_GUN = rx("\\b((?:on|yirmi|otuz)(?: (?:$B9))?|$B9) (?=($AY))"); private val GUNLU = rx("\\b(?:$GUN|yarın|bugün|öbür gün|haftaya)\\b"); private val SABAHLI = rx("\\b(?:sabah\\w*|gece\\w*|akşam|öğle\\w*|uyandır\\w*)\\b"); private val BIR_DORT = rx("\\b([1-4]):(\\d\\d)'de")
    private val DEGIL = rx("\\b(?:saat )?(?:$SB|dört|\\d{1,2}(?:[:.]\\d\\d)?)(?: buçuk)?['’]?(?:da|de|ta|te) değil,? (?=(?:saat )?(?:$SB|dört|\\d{1,2}))")
    private fun sozSayi(x0: String): Int { val x = x0.trim().replace("dörd", "dört"); return if (x == "çeyrek") 15 else x.toIntOrNull() ?: x.split(" ").sumOf { ONLAR[it] ?: BIRLER[it] ?: 0 } }
    private fun sd(s: Int, d: Int) = "$s:${"%02d".format(java.util.Locale.ROOT, d)}'de"
    /** «altıya çeyrek kala», «yediyi on geçe», «on dokuz otuzda» → rakamla saat */
    fun saatSozu(t0: String): String {
        val t = AY_GUN.replace(t0) { "${sozSayi(it[1]!!)} " }
        var y = KALA.replace(t) { val s = sozSayi(it[1]!!); val d = sozSayi(it[2]!!); if (s in 1..24 && d in 1..59) sd(if (s == 1) 12 else s - 1, 60 - d) else it.value }
        y = GECE.replace(y) { val s = sozSayi(it[1]!!); val d = sozSayi(it[2]!!); if (s in 1..24 && d in 1..59) sd(s, d) else it.value }
        y = SAAT_DK.replace(y) { val s = sozSayi(it[1]!!); val d = sozSayi(it[2]!!); if (s <= 23 && d < 60) sd(s, d) else it.value }
        if (y != t && GUNLU.containsMatchIn(t) && !SABAHLI.containsMatchIn(t)) y = BIR_DORT.replace(y) { if (it.value in t) it.value else "${it[1]!!.toInt() + 12}:${it[2]}'de" }
        return y
    }
    private val H_A = rx("\\d|\\bsaat\\b"); private val H_B = rx("\\b(?:bilgisayar|pc|sunucu|ekran)\\w*"); private val H_C = rx("\\buyandır\\b"); private val H_D = rx("^(?:kaçır|geç kal)"); private val H_E = rx("\\?|\\b(?:ne|nasıl|neden|niye|hangi|kaçta)\\b|\\bm[ıiuü](?:y\\w+)?\\b"); private val H_F = rx("^(?:toplantı|randevu)")
    private fun soz(s: String) = s.split(' ', '\t', '\n').count { it.isNotEmpty() }
    /** «Salı dörtte dişçi var, unutturma» da hatırlatma isteğidir. */
    private fun hatirlatSozu(ham: String): String {
        val t = kucuk(ham); if (t.length != ham.length) return hatirlatSozu(t)
        KALKMA.find(t)?.let { m -> if (!HATIRLAT.containsMatchIn(t) && H_A.containsMatchIn(sayiDegistir(saatSozu(t))) && soz(t) <= 25) return ham.replaceRange(m.range, "beni uyandır") }
        if (H_B.containsMatchIn(t) && H_C.containsMatchIn(t)) return ham
        val m = UNUTTURMA.find(t); if (m == null || HATIRLAT.containsMatchIn(t) || !ZAMANLI.containsMatchIn(sayiDegistir(t)) || soz(t) > 40) return ham
        if (H_D.containsMatchIn(m.value) && H_E.containsMatchIn(t)) return ham
        if (H_F.containsMatchIn(m.value)) return ham.replaceRange(m.range, ham.substring(m.range).split(" ")[0] + " hatırlat")
        return ham.replaceRange(m.range, if (m.value == "uyandır") "beni uyandır" else "hatırlat")
    }
    private val C1 = rx("\\bher\\b|\\bkadar\\b|\\bhariç\\b|\\bdeğil\\b|\\byok\\b|\\bhatta\\b|daha doğrusu"); private val C2 = rx("[a-zçğıöşü]{3}"); private val C3 = rx("^(?:de|da)\\s+", true); private val C4 = rx("\\d|\\bsaat\\b|\\bsabah|\\bakşam|\\böğle|\\bgece")
    private fun coklu(ham: String, simdi: An): List<Hatirlatma>? {
        val t = kucuk(ham); if (!HATIRLAT.containsMatchIn(t) || C1.containsMatchIn(t)) return null
        val p = AYIR.split(t).map { it.trim(' ', ',', '.', ';') }.filter { it.isNotEmpty() }; if (p.size !in 2..6 || p.any { GUN_SOZ_R.findAll(it).count() != 1 }) return null
        return p.map { x ->
            val ic = GUN_SOZ_R.replace(HATIRLAT.replace(x, " "), " ").trim(); if (!C2.containsMatchIn(ic)) return null
            val n = coz(if (HATIRLAT.containsMatchIn(x)) x else "$x hatırlat", simdi)?.singleOrNull() ?: return null
            if (n.zaman == null || n.tekrar != null || n.metin == "Hatırlatma") return null
            val saatsiz = !C4.containsMatchIn(sayiDegistir(x)); if (SUPHE.containsMatchIn(kucuk(n.metin)) || soz(x) > 14 || !saatsiz && supheli(n, x) !in listOf("", TAMAMI)) return null
            n.copy(metin = buyut(C3.replace(n.metin, "")))
        }
    }

    private val SURE = rx("\\b((?:yarım|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|\\d+)(?:\\s+(?:$B9))?)\\s+(dakika|saat)(?:ya|a|e)(?:\\s+kadar)?\\b", true); private val UYANDIR = rx("uyandır"); private val BOS = rx("\\s+")
    /** «Yirmi dakikaya» → «yirmi dakika sonra» */
    fun sureSozu(m: String) = SURE.replace(m) { "${it[1]} ${it[2]} sonra" }
    /** Hatırlatma / alarm isteğiyse içindekiler; değilse null. [zaman] null ise ne zaman olduğu anlaşılamadı. */
    fun coz(metin: String, simdi: An): List<Hatirlatma>? {
        var ham = hatirlatSozu(BOS.replace(metin.trim(), " "))
        if (!HATIRLAT.containsMatchIn(kucuk(ham))) return null
        DEGIL.replace(saatSozu(kucuk(ham)), "").let { if (it != kucuk(ham)) ham = it }
        ham = sureSozu(ham)
        val t = kucuk(ham).trim(' ', '.', '!', '?')
        coklu(ham, simdi)?.let { return it }
        aralikCoz(t, simdi)?.let { return listOf(it.copy(metin = buyut(temizMetin(it.metin).ifEmpty { "Hatırlatma" }))) }
        if (YILLIK.containsMatchIn(t)) { val (g, k) = tarihCoz(saatKumeTemizle(YILLIK.replace(t, " ")), simdi); if (g != null) { val (z, kalan) = zamanCoz(k, An(simdi.gun, 0), true); val tk = Tekrar.yil(g); val dk = z?.dk ?: 540; return listOf(Hatirlatma(Tekrar.sonraki(An(simdi.gun - 1, dk), tk, simdi), buyut(temizMetin(kalan).ifEmpty { "Hatırlatma" }), tk)) } }
        val tr = IKILI.replace(t) { (ONLAR[it[1]!!]!! + BIRLER[it[2]!!]!!).toString() }
        ARAYLA.find(tr)?.let { m -> val (n, br) = if (m[2] == null) 2 to "gün" else (m[1]!!.toIntOrNull() ?: SAYI[m[1]!!] ?: 0) to m[2]!!; if (n in 2..99) { val (g, k) = tarihCoz(saatKumeTemizle(BASLA.replace(HER_GUN.replace(tr.replace(m.value, " "), " "), " ")), simdi); val gunlu = g == null && GAD_GUN.containsMatchIn(k); val (z0, kalan) = if (gunlu) zamanCoz(k, simdi) else zamanCoz(k, An(simdi.gun, 0), true); val dk = z0?.dk ?: 540
            var b = g ?: if (gunlu && z0 != null) z0.gun else simdi.gun; if (An(b, dk) <= simdi) b = if (g == null) b + 1 else b + 7; val ic = temizMetin(kalan).let { if (it.isEmpty() || it == "uyandır" || it == "uyan") (if (UYANDIR.containsMatchIn(t)) "Uyanma vakti" else "Hatırlatma") else it }
            return listOf(Hatirlatma(An(b, dk), buyut(ic), if (br == "ay") Tekrar.arayla("nay", n, b) else Tekrar.arayla("gun", if (br == "hafta") n * 7 else n, b))) } }
        val (tk, t1) = tekrarCoz(t); val t2 = saatKumeTemizle(t1); val (g, t3) = if (tk != null) null to t2 else tarihCoz(t2, simdi)
        var (z, kalan) = if (tk == null && g == null) zamanCoz(t3, simdi) else zamanCoz(t3, An(simdi.gun, 0), true)
        if (g != null) { z = An(g, z?.dk ?: 540); if (z <= simdi) z = null }
        if (tk != null) { val dk = z?.dk ?: 540; z = An(simdi.gun, dk); if (tk.startsWith("ay:")) z = Tekrar.sonraki(An(simdi.gun - 40, dk), tk, simdi) else { val gl = tk.split(",").map { it.toInt() }; while (z!!.hafta !in gl || z <= simdi) z = An(z.gun + 1, dk) } }
        var ic = temizMetin(kalan); if (ic.isEmpty() || ic == "uyandır" || ic == "uyan") ic = if (UYANDIR.containsMatchIn(t)) "Uyanma vakti" else "Hatırlatma"
        return listOf(Hatirlatma(z, buyut(ic), tk))
    }

    // ---- anladığından emin mi
    private val OZEL_GUN = rx("(?:doğum|anneler|babalar|sevgililer|öğretmenler|kadınlar|evlilik|kuruluş|izin) (?:gün|yıl)\\w*")
    const val TAMAMI = "cümlenin tamamı"
    private const val GUN2 = "pazartesi|salı(?!k|n)|çarşamba|perşembe|cuma|cumartesi|pazar(?!ı|a|lık|cı)"
    val SUPHE = rx("(?:^|(?<=[\\s,.]))(?:her|başla\\w*|itibaren|aralık\\w*|arayla|aralarla|kadar|boyunca|sürekli|durmadan|sık sık|ara ara|arada|birkaç|defa|kere|kez|tekrar\\w*|" +
        "\\d+\\s*(?:saat|dakika|dk|gün|hafta|ay|yıl)(?:de|da|te|ta|lik|lık|ler|lar|dir|dır)?|(?:gün|hafta|ay|saat|dakika|yıl)(?:de|da|te|ta) bir|gün aşırı|sonra|önce|evvel|" +
        "sabah(?:a|ı|ları|tan)?|akşam(?:a|ı|ları|dan)?|öğle(?:n|ne|yin|ye|den)?|gece(?:ye|leri|yarısı)?|yarın\\w*|bugün\\w*|dün|haftaya|haftalık|günlük|aylık|saatlik|(?:$GUN2)\\w*|" +
        "kışın|yazın|(?:ilk|son)?bahar\\w*|mevsim\\w*|ramazan\\w*|bayram\\w*|tatil\\w*|iftar\\w*|sahur\\w*|namaz\\w*|ezan\\w*|bu (?:hafta|ay|yıl)|sonraki|öteki|gün\\w*|hafta\\w*|ayın|ayda|(?:gelecek|önümüzdeki|geçen) \\w+|aras[ıi]\\w*|\\d{1,2}(?=\\s+(?:\\d|ile\\b|ve\\b))|\\w{2,}[dt][ıiuü](?:k|kt)[ae]n|hariç|dışında|bitene|olana|gelene|ilk|her\\w*|ya da|yahut|veya|belki|galiba|sanırım|mi desem|mı desem|olsun|erken\\w*|geç\\w*|hatta|yok|değil|hayır|dur|vazgeç\\w*|yani|falan|filan|buçu[kğ]\\w*|çeyrek|geçe|kala|varken|yokken|\\w{2,}(?:ınca|ince|unca|ünce|dığında|diğinde|duğunda|düğünde|tığında|tiğinde|madan|meden|arsa|erse|ırsa|irse|ursa|ürse|mazsa|mezse|madıysa|mediyse)|" +
        "\\d{1,2}[:.]\\d{2}|\\d{1,2}['’]?(?:de|da|te|ta|e|a|ye|ya|den|dan|ten|tan))(?=\$|[\\s,.!?])")
    private val DEGISTI = rx("\\b(?:hatta|yok|dur|daha doğrusu|doğrusu|en iyisi|olmaz|hayır|yanlış|değil)\\b"); private val HATIRLAT_SAY = rx("hatırlat|alarm"); private val AYLI = rx("\\bher ay|\\bayın\\b|\\baylık")
    private const val SAAT_SOZ = "(?:saat\\s+)?\\d{1,2}(?:[:.]\\d{2}|\\s*buçu[kğ])?\\s*['’]?(?:de|da|te|ta|a|e|ya|ye)?(?:\\s+gibi)?"
    private val SADE = rx("(?<!\\w)(?:(?:yarım|\\d+|bir|iki|üç|dört|beş|on|yirmi|otuz|kırk)\\s+(?:saat|dakika|dk)\\s+sonra|(?:(?:bugün|yarın|öbür gün|haftaya (?:$GUN)|(?:$GUN)(?: günü)?|\\d{1,2} (?:$AY)['’]?(?:ta|te|da|de)?|(?:$AY)['’]?(?:ın|in|un|ün)? \\d{1,2}['’]?\\w{0,6}|her ?gün|her(?= (?:sabah|akşam|gece))|her (?:$GUN)|hafta içi(?: her ?gün)?|hafta sonları|(?:(?:$GUN)(?:\\s*,\\s*|\\s+ve\\s+)?)+ günleri|her ayın \\d{1,2}['’]?\\w{0,6})\\s+)?(?:(?:sabah|öğlen|öğleden sonra|akşam|gece)\\s+)?$SAAT_SOZ|her ayın \\d{1,2}['’]?s?[iıuü]nd[ea])(?!\\w)")
    private val SADE2 = rx("\\d.*(?:['’:.]|de|da|te|ta|gibi|buçu)|sonra|\\bsaat \\d|ayın"); private val SADE3 = rx("\\b(?:hatırlat\\w*|alarm kur\\w*|bana|egemen|lütfen)\\b"); private val NOKTA_SON = rx("[.!?]+\\s*\$")
    private fun sadeMi(ham: String): Boolean {
        val t = NOKTA_SON.replace(sayiDegistir(saatSozu(kucuk(ham))), ""); val m = SADE.findAll(t).filter { SADE2.containsMatchIn(it.value) }.toList(); if (m.size != 1) return false
        val k = BOS.replace(SADE3.replace(t.substring(0, m[0].range.first) + " " + t.substring(m[0].range.last + 1), " "), " ").trim(); return !SUPHE.containsMatchIn(ezansiz(k, ham)) && soz(k) <= 9
    }
    private val EZANLI = rx("\\bsaat \\d\\d:\\d\\d['’]"); private val EZAN_SOZ = rx("\\b(?:ezan|namaz|iftar|sahur|imsa[kğ]|ikindi|yatsı|öğle|teravih|vakit|vakt)\\p{L}*")
    /** Vakti «saat 17:33'te» diye söylenmiş sözde ezan, iftar gibi sözler artık belirsizlik değildir. */
    private fun ezansiz(k: String, ham: String) = if (EZANLI.containsMatchIn(kucuk(ham))) EZAN_SOZ.replace(k, "") else k
    /** Açıklanamayan söz ya da "" (emin). Boş değilse anlaşılan geri okunup sorulur. */
    fun supheli(n: Hatirlatma, ham: String): String {
        SUPHE.find(ezansiz(OZEL_GUN.replace(kucuk(n.metin), ""), ham))?.let { return it.value.trim() }
        if (n.zaman == null) return "ne zaman olduğu"
        val h = kucuk(ham); val tk = n.tekrar ?: ""
        if (tk.startsWith("ay:") && !AYLI.containsMatchIn(h)) return "bu ay mı, her ay mı olduğu"
        if (tk.startsWith("yil:") || Tekrar.araylaMi(tk)) return if (HATIRLAT_SAY.findAll(h).count() <= 1 && ham.length <= 110 && soz(n.metin) <= 7) "" else TAMAMI
        if (tk.startsWith("dk:")) return if (HATIRLAT_SAY.findAll(h).count() == 1 && ham.length <= 110 && soz(n.metin) <= 7) "" else TAMAMI
        if (SAAT_R.findAll(sayiDegistir(saatSozu(h))).count() > 1 && !DEGISTI.containsMatchIn(h)) return "birden çok saat"
        return if (!sadeMi(ham) || HATIRLAT_SAY.findAll(h).count() > 1 || ham.length > 110) TAMAMI else ""
    }

    private val ARALIK_YAZI = rx("@(\\d\\d:\\d\\d)-(\\d\\d:\\d\\d)")
    fun gunYazi(z: An, simdi: An) = when (z.gun - simdi.gun) { 0 -> "bugün"; 1 -> "yarın"; in 2..6 -> Tekrar.GUN_AD[z.hafta] + " günü"; else -> An.tarih(z.gun).let { (y, a, g) -> "$g ${buyut(AYLAR[a - 1])}" + (if (y != An.tarih(simdi.gun).first) " $y" else "") + " " + Tekrar.GUN_AD[z.hafta] } }
    /** «yarın saat 08:00: «Un siparişini»» */
    fun tarif(n: Hatirlatma, simdi: An): String { val z = n.zaman!!; val gun = if (z.gun == simdi.gun + 1 && z.dk < 300 && simdi.dk >= 1080) "bu gece" else gunYazi(z, simdi); val t = n.tekrar ?: ""
        if (t.startsWith("dk:")) { val a = ARALIK_YAZI.find(t)!!; return "${if ("#" in t && "#g" !in t) gun else Tekrar.dkGun(t)}, ${a[1]} ile ${a[2]} arası, ${Tekrar.yazi(t, true)}: «${n.metin}»" }
        return if (t.isNotEmpty()) "${Tekrar.yazi(t)} saat ${z.saatYazi}, ilki $gun: «${n.metin}»" else "$gun saat ${z.saatYazi}: «${n.metin}»" }
}
