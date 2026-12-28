package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/** 1.0.44 — Hatırlatma sözündeki tarihin söylenişini düzleştirir: «martın yirmi dördünde» → «24 mart», «yirmi altısında» → sıradaki ayın 26'sı, «yarınki toplantıyı» → «yarın toplantıyı», «saat sekiz de» → «saat sekizde», «bir ay sonra» → günü. Android'e bağımlı değildir. */
object TarihSoz {
    private val AY = listOf("ocak", "şubat", "mart", "nisan", "mayıs", "haziran", "temmuz", "ağustos", "eylül", "ekim", "kasım", "aralık")
    private const val BIR = "bir|iki|üç|dört|dörd|beş|altı|yedi|sekiz|dokuz"
    private const val GUNEK = "(?:s?[ıiuü](?:n(?:de|da|e|a|deki|daki|den|dan))?)"
    private const val SAYI = "((?:on|yirmi|otuz)(?:\\s?(?:$BIR))?|$BIR|\\d{1,2})"
    private val AYLI = rx("(?<!\\p{L})(ocağ|ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralığ|aralık)['’]?(?:ın|in|un|ün)\\s+$SAYI['’]?$GUNEK(?!\\p{L})", true)
    private val AYIN = rx("(?<!\\p{L})(?<!her )(?:bu |önümüzdeki |gelecek )?ayın\\s+$SAYI['’]?$GUNEK(?!\\p{L})", true); private val YALIN = rx("(?<!\\p{L})(?<!ayın )((?:on|yirmi|otuz)\\s?(?:$BIR)|yirmi|otuz)['’]?(?:s?[ıiuü]n(?:de|da|e|a|deki|daki))(?!\\p{L})", true)
    private val KI = rx("(?<!\\p{L})(yarın|bugün|öbür gün|pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar)(?:\\s?ki|\\s?kü| günkü|nin|nın|n[ıi]n)\\s+(?=\\p{L})", true)
    private val DE = rx("(?<!\\p{L})((?:saat|sabah|akşam|gece|öğlen|öğle|yarın|bugün|sonra)\\s+(?:(?:on )?(?:$BIR)|on|\\d{1,2}(?:[:.]\\d\\d)?|(?:(?:on )?(?:$BIR)|on)\\s(?:buçuk|otuz|kırk beş|on beş)))\\s(da|de|ta|te)(?=\\s)", true); private val AYSONRA = rx("(?<!\\p{L})(bir|iki|üç|dört|beş|altı|\\d)\\s+ay\\s+sonra(?!\\p{L})", true)
    /** «sabah altı için», «öğleden sonra dörde», «akşam beşteki toplantı», «saat yediye» → «… 6'da». «Beşe kadar», «yediye çeyrek kala» olduğu gibi kalır. */
    private const val DILIM = "saat|sabah|akşam|gece|öğlen|öğle|öğleden sonra|öğleden önce|yarın|bugün|öbür gün|(?:pazartesi|salı|çarşamba|perşembe|cumartesi|cuma|pazar)(?: günü)?"
    private val HEDEF = rx("(?<!\\p{L})($DILIM)\\s+(on bir|on iki|$BIR|on|\\d{1,2})(?:(?:['’]?(?:y?[ea]|[dt][ea]ki))(?!\\p{L})|\\s+için(?!\\p{L}))(?!\\s+(?:kadar|doğru|çeyrek|on|beş|yirmi|var|kala|geçe|yakın|böl|dakika|\\d))", true)
    private val AYRI = rx("(?<!\\p{L})($DILIM)\\s+(on bir|on iki|$BIR|on)\\s+(ye|ya|[dt][ea]ki)(?=\\s)", true)
    private val KURU = rx("(?<!\\p{L})(sabah|akşam|gece|öğleden sonra|öğleden önce)\\s+(on bir|on iki|$BIR|on)(?=\\s+(?:alarm|olarak|hatırlat|toplantı|randevu)|[\\s.!?]*$)", true)
    private val ONA = rx("^\\s+(?:bir\\s+)?(?:alarm|hatırlat|kur|randevu|toplantı|uyandır)", true)
    private val S = mapOf("bir" to 1, "iki" to 2, "üç" to 3, "dört" to 4, "dörd" to 4, "beş" to 5, "altı" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9)
    fun sayi(x0: String): Int? { val x = ZamanSoz.kucuk(x0).trim(); x.toIntOrNull()?.let { return it }; S[x]?.let { return it }; for ((a, n) in listOf("on" to 10, "yirmi" to 20, "otuz" to 30)) if (x.startsWith(a)) { val k = x.removePrefix(a).trim(); return if (k.isEmpty()) n else n + (S[k] ?: return null) }; return null }
    private fun sirada(d: Int, simdi: An): String? { if (d !in 1..31) return null; val (y0, a0, g) = An.tarih(simdi.gun); var y = y0; var a = a0; if (d < g) { a++; if (a > 12) { a = 1; y++ } }; var n = 0; while (d > An.ayGun(y, a) && n++ < 3) { a++; if (a > 12) { a = 1; y++ } }; return "$d ${AY[a - 1]}" }
    fun duzle(m0: String, simdi: An): String { var m = m0
        m = AYLI.replace(m) { g -> val d = sayi(g[2]!!); val a = duz(g[1]!!).take(3).let { k -> AY.indexOfFirst { duz(it).startsWith(k) } }; if (d == null || d !in 1..31 || a < 0) g.value else "$d ${AY[a]}" }
        m = AYIN.replace(m) { g -> sayi(g[1]!!)?.let { sirada(it, simdi) } ?: g.value }; m = YALIN.replace(m) { g -> sayi(g[1]!!)?.let { sirada(it, simdi) } ?: g.value }
        m = KI.replace(m) { it[1]!! + " " }; m = DE.replace(m) { it[1]!! + it[2]!! }
        m = AYRI.replace(m) { it[1]!! + " " + it[2]!! + it[3]!! }; m = KURU.replace(m) { it.value + " için" }
        m = HEDEF.replace(m) { g -> val n = if (ZamanSoz.kucuk(g[2]!!) == "on bir") 11 else if (ZamanSoz.kucuk(g[2]!!) == "on iki") 12 else sayi(g[2]!!); val son = g.value.lowercase(); if (n == null || n !in 1..23 || son.endsWith(" ona") && !ONA.containsMatchIn(m.substring(minOf(m.length, g.range.last + 1)))) g.value else "${g[1]} " + (if (ZamanSoz.kucuk(g[1]!!).endsWith("saat")) "" else "saat ") + Isler.saatEki("%02d:00".format(java.util.Locale.ROOT, n)) }
        m = AYSONRA.replace(m) { g -> sayi(g[1]!!)?.let { n -> val (y, a, d) = An.tarih(simdi.gun); val t = a - 1 + n; val yy = y + t / 12; val aa = t % 12 + 1; "${minOf(d, An.ayGun(yy, aa))} ${AY[aa - 1]}" } ?: g.value }
        return m }
}
