package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/**
 * Konuşurken kendini düzeltme: «yarın yedide, yok pardon sekizde hatırlat» → «yarın sekizde hatırlat».
 * Yalnız düzeltilen şey ile yenisi aynı türdense (saat-saat, süre-süre, gün-gün, tutar-tutar, aynı iş) eskisi atılır; değilse söze dokunulmaz.
 */
object Duzelt {
    private const val N = "(?:on bir|on iki|bir|iki|üç|dört|dörd|beş|altı|yedi|sekiz|dokuz|on|\\d{1,2})"
    private const val ONLUK = "(?:(?:on|yirmi|otuz|kırk|elli)(?:\\s(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?|\\d{2})"
    private const val SAAT = "(?:saat\\s)?$N(?:\\s(?:buçu[kğ]|çeyrek|$ONLUK))?['’]?(?:[dt][ae]|y?[ae]|u|[ae]? doğru)(?!\\p{L})"
    private const val SAYI = "(?:(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|altmış|yetmiş|seksen|doksan|yüz|bin|buçuk|yarım|çeyrek|\\d[\\d.,]*)(?:\\s+|(?!\\p{L})))+"
    private const val SURE = "$SAYI\\s*(?:dakika|saat|saniye|gün|hafta|ay)(?:lık|lik|ya|ye|a|e)?(?!\\p{L})"
    private const val GUN = "(?:bugün|yarın|öbür gün|haftaya|pazartesi|salı|çarşamba|perşembe|cumartesi|cuma|pazar)(?:y?[ae]|y?[ıiuü]|leyin)?(?!\\p{L})"
    private const val PARA = "$SAYI(?:\\s*(?:lira|tl|euro|dolar)\\p{L}*)?"
    private const val KESIN = "yok\\s+pardon|pardon|yok\\s+yok|yok\\s+yanlış(?:\\s+söyledim)?|(?:ay\\s+)?yanlış\\s+(?:söyledim|oldu|dedim)|daha\\s+doğrusu|düzeltiyorum|yok\\s+dur|dur\\s+dur|özür\\s+dilerim"
    private const val ZAYIF = "yok|yani|dur|hayır|şey"
    private val TUR = listOf(SURE, SAAT, GUN, PARA)
    private val ARA = "[\\s,.;]*(?:$KESIN|$ZAYIF)[\\s,.;]+"
    // «yedide, yok sekizde»: hemen arkasından aynı tür
    private val BITISIK = TUR.map { rx("(?<!\\p{L})$it$ARA(?=(?:saat\\s)?$it)", true) }
    private val DEGIL = TUR.map { rx("(?<!\\p{L})$it\\s+değil[\\s,.;]+(?=(?:saat\\s)?$it)", true) }
    private val KESIN_R = rx("[\\s,.;]*(?<!\\p{L})(?:$KESIN)[\\s,.;]+", true); private val TUR_R = TUR.map { rx("(?<!\\p{L})$it", true) }; private val HEP = rx("[\\s,.;]+(?:$KESIN|yok|hayır|dur)[\\s,.;]+", true)
    private const val FIIL = "ekle|yaz|ara|aç|kur|sil|çıkar|hatırlat|çal|bul|oku|gönder|kapat|tut"
    private val SON = rx("(?<!\\p{L})($FIIL)(?:ar mısın|er misin|sana|sene|ıver|iver)?[\\s.!]*$", true); private val YER = rx("^(listeye|alışveriş listesine|nota|masrafa|gidere|tabloya|youtube'?d[ae]n?|google'?d[ae]|haritada)\\s", true)

    fun coz(m0: String, simdi: An = An.simdi()): String = yumusat(duzelt(yumusat(m0, simdi)), simdi)
    private fun duzelt(m0: String): String { var m = m0; if (!Regex("yok|pardon|yanlis|yani|dur|hayir|degil|dogrusu|duzelt|ozur|sey").containsMatchIn(duz(m)) || m.length > 300) return m0
        for (k in 0..3) { var y = m
            for (r in DEGIL + BITISIK) { val g = r.find(y); if (g != null) { y = y.replaceRange(g.range, ""); break } }
            if (y == m) { KESIN_R.find(m)?.let { g -> val a = m.substring(0, g.range.first); val b = m.substring(g.range.last + 1)      // «dokuzda toplantı var, pardon onda»
                for (r in TUR_R) { val w = r.find(b)?.takeIf { it.range.first == 0 } ?: continue; val e = r.findAll(a).lastOrNull() ?: continue; y = a.replaceRange(e.range, w.value.trim() + (if (e.value.endsWith(" ")) " " else "")) + b.substring(w.range.last + 1).let { if (it.isBlank()) "" else " " + it.trimStart() }; break } } }
            if (y == m) { HEP.find(m)?.let { g -> val a = m.substring(0, g.range.first); val b = m.substring(g.range.last + 1); val fa = SON.find(a); val fb = SON.find(b)      // «süt ekle, yok yoğurt ekle»
                if (fa != null && fb != null && ZamanSoz.kucuk(fa[1]!!) == ZamanSoz.kucuk(fb[1]!!) && b.trim().contains(' ')) { val yer = YER.find(a.trim())?.get(1); y = if (yer != null && !YER.containsMatchIn(b.trim())) "$yer ${b.trim()}" else b.trim() } } }
            if (y == m) break; m = y.replace(Regex("\\s+"), " ").trim() }
        return if (m.length < 4) m0 else m }

    // ---- konuşmanın pürüzleri: «ıı», iki kez söylenen gün, «sekiz sekiz buçuk gibi», «on beş yirmi dakika sonra», «bir buçuk saat sonra»
    private val DOLGU = rx("(?<!\\p{L})(?:ı{2,}h?|e{2,}h?|hm+|ıh+|aa+)(?!\\p{L})[\\s,.]*", true); private val SEY = rx("(?<!\\p{L})şey[\\s,]+(?=(?:$SAAT|$SURE|$GUN))", true)
    private val IKI_GUN = rx("(?<!\\p{L})($GUN)[\\s,]+\\1(?!\\p{L})", true); private val SAAT_IKI = rx("(?<!\\p{L})($N)[\\s,]+\\1\\s+buçuk(?:ta)?(?:\\s+gibi)?(?!\\p{L})", true); private val SAAT_ARA = rx("(?<!\\p{L})(yedi|sekiz|dokuz|on|on bir|bir|iki|üç|dört|beş|altı)\\s+(sekiz|dokuz|on|on bir|on iki|iki|üç|dört|beş|altı|yedi)\\s+gibi(?!\\p{L})", true)
    private const val SS = "(?:(?:on|yirmi|otuz|kırk|elli)(?:\\s(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz))?|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|\\d{1,3})"
    private val SURE_ARA = rx("(?<!\\p{L})($SS)(?:\\s+|\\s*[-–]\\s*)($SS)\\s+(dakika|saat|gün)(?=\\s+(?:sonra|içinde))", true); private val BUCUK_SURE = rx("(?<!\\p{L})($N)\\s+buçuk\\s+saat(?=\\s+(?:sonra|içinde|tut|süre|var)|(?:ya|e|lik)?(?:\\s+kadar)?(?!\\p{L}))", true)
    private val BI = rx("(?<!\\p{L})bi(?=\\s+(?:$SS|yarım|çeyrek|saat|dakika)(?!\\p{L}))\\s+", true); private val BI2 = rx("(?<!\\p{L})bi(?!\\p{L})", true); private val YATMA = rx("(?<!\\p{L})(?:(bu akşam|bu gece|akşam|gece)\\s+)?(?:yatmadan(?:\\s+(?:önce|evvel))?|yatarken)(?!\\p{L})", true); private val ERKEN = rx("(?<!\\p{L})(?:(sabah)\\s+)?erkenden(?!\\p{L})", true); private val AYDA = rx("(?<!(?:\\p{L}|\\d|iki |üç |dört |beş |altı |yedi |sekiz |dokuz |on ))(?:her )?ayda bir(?: kere| kez| defa)?(?!\\p{L})", true)
    private val SAATLI = rx("(?<!\\p{L})(?:$SAAT|saat\\s+$N|\\d{1,2}[:.]\\d{2})|(?:sonra|içinde)(?!\\p{L})", true); private val HATIR = Regex("hatirlat|uyandir|unut|aklim|soyle|haber|seslen|durt|\\bde$")
    private fun sy(x: String) = SayiSoz.tek(duz(x).replace("dord", "dort").replace("dortt", "dort")); private val GIBI = rx("(?<!\\p{L})($N)(\\s+buçuk)?\\s+(?:gibi|civarı|civarında|sularında|sularına|falan|filan)(?!\\p{L})", true)
    fun yumusat(m0: String, simdi: An): String { var m = DOLGU.replace(m0, ""); m = SEY.replace(m, ""); m = IKI_GUN.replace(m, "$1"); m = SAAT_IKI.replace(m) { "${it[1]} buçukta" }
        m = SAAT_ARA.replace(m) { val a = sy(it[1]!!); val b = sy(it[2]!!); if (a != null && b != null && b.toInt() - a.toInt() == 1) "${it[1]} gibi" else it.value }
        m = SURE_ARA.replace(m) { val a = sy(it[1]!!); val b = sy(it[2]!!); if (a != null && b != null && b > a && sy(it[1] + " " + it[2]) == null) "${it[1]} ${it[3]}" else it.value }
        m = BUCUK_SURE.replace(m) { val a = sy(it[1]!!)?.toInt(); if (a != null && a in 1..12) "${a * 60 + 30} dakika" else it.value }; if (HATIR.containsMatchIn(duz(m).trim('.', '!', ' '))) m = GIBI.replace(m) { val a = sy(it[1]!!)?.toInt(); if (a != null && a in 1..12) (if (it[2] != null) "$a:30'da" else "$a'de") else it.value }; m = BI.replace(m, ""); m = BI2.replace(m, "bir")
        if (HATIR.containsMatchIn(duz(m).trim('.', '!', ' '))) { if (!SAATLI.containsMatchIn(m)) { m = YATMA.replace(m, "saat 22:00'de"); m = ERKEN.replace(m, "saat 07:00'de") }; m = AYDA.replace(m, "her ayın ${An.tarih(simdi.gun).third}'inde") }
        return m.replace(Regex("\\s+"), " ").trim().ifEmpty { m0 } }

    // ---- «yarın sekizde ve akşam altıda ilacımı hatırlat», «yarın sekizde dişçiyi, dokuzda bankayı hatırlat»: iki ayrı hatırlatma
    private const val DILIM = "(?:sabah|öğlen|akşam|gece)"; private val IKI_SAAT = rx("^(.*?)((?:$DILIM\\s+)?$SAAT)\\s*(?:,|,?\\s+(?:ve|bir de|hem de))\\s+((?:$DILIM\\s+)?$SAAT)\\s+(.{3,}(?:hatırlat|uyandır)\\p{L}*)[.!]*$", true)
    private val IKI_IS = rx("^((?:$GUN\\s+)?)((?:$DILIM\\s+)?$SAAT)\\s+(\\S+(?:\\s\\S+){0,3}?)\\s*(?:,|,?\\s+(?:ve|bir de))\\s+((?:$DILIM\\s+)?$SAAT)\\s+(?:da\\s+|de\\s+)?(\\S+(?:\\s\\S+){0,3}?)\\s+(hatırlat\\p{L}*)[.!]*$", true); private val GUNLU = rx("(?<!\\p{L})$GUN", true)
    fun ikiSaat(m: String): List<String>? { IKI_SAAT.find(m)?.let { g -> val on = g[1]!!.trim(); if (GUN_SOZU.containsMatchIn(ZamanSoz.kucuk(g[4]!!))) return@let; return listOf("$on ${g[2]} ${g[4]}".trim(), "$on ${g[3]} ${g[4]}".trim()) }
        IKI_IS.find(m)?.let { g -> if (Regex("hatirlat").containsMatchIn(duz(g[3]!!))) return@let; return listOf("${g[1]}${g[2]} ${g[3]} ${g[6]}", "${g[1]}${g[4]} ${g[5]} ${g[6]}") }; return null }
    private val GUN_SOZU = rx("(?<!\\p{L})(?:yarın|bugün|haftaya)(?!\\p{L})")
    /** Günü yalnız ilk işte söylenmişse sonrakine de geçer: «yarın sekizde dişçiyi hatırlat, dokuzda da bankayı hatırlat». */
    fun gunTasi(l: List<String>): List<String> { var g: String? = null; val s = rx("(?<!\\p{L})$SAAT", true); return l.map { p -> val x = GUNLU.find(p)?.value?.trim(); if (x != null) { g = x; p } else if (g != null && s.containsMatchIn(p) && Regex("hatirlat|uyandir").containsMatchIn(duz(p))) "$g $p" else p } }
}
