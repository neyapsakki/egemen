package com.bilgin.soz

/** 1.0.43 — «Deprem mi oldu?»: AFAD'ın herkese açık listesi. Büyüklük ve yer olduğu gibi söylenir, yorum yapılmaz. Android'e bağımlı değildir. */
object Deprem {
    /** [ms]: deprem anı. */
    class D(val ms: Long, val buyukluk: Double, val yer: String, val en: Double, val boy: Double)
    private fun r(s: String) = Regex(s)
    private val KONU = r("\\bdeprem\\w*|\\bzelzele\\w*|\\bsallandi\\w*|\\bsarsinti\\w*"); private val DEGIL = r("\\b(?:haber\\w*|hatirlat\\w*|not|nota|yaz|ara|arastir\\w*|ac|canta\\w*|sigorta\\w*|nasil|nedir|neden|niye|nicin|ne yap\\w*|yonetmeli\\w*|cizim\\w*|kac kisi|gecen|19\\d\\d|20\\d\\d)\\b")
    private val SOZ = r("\\b(?:deprem\\w*|zelzele\\w*|sallandi\\w*|sarsinti\\w*|m[iu]\\w*|oldu\\w*|olmus\\w*|son\\w*|nerede\\w*|nerde\\w*|var|kac\\w*|ne|zaman|buyuklu\\w*|siddet\\w*|az|once|demin|simdi|su an|bugun\\w*|dun|bir|yine|acaba|bana|soyle\\w*|goster\\w*|bak\\w*|neler|listele\\w*|saat\\w*|burada|yakin\\w*|24|yirmi dort|icinde|biz|gercekten|galiba|peki)\\b")
    fun coz(m0: String, s0: String): Is.Deprem? { val s = s0.replace(Regex("['’]"), " "); if (!KONU.containsMatchIn(s) || DEGIL.containsMatchIn(s) || s.split(' ').size > 9) return null; val yer = Yerler.ayikla(m0, SOZ.replace(s, " ")) ?: return null
        return Is.Deprem(yer, r("\\b(?:az once|demin|simdi|su an|sallandi\\w*|sarsinti\\w*|yakin\\w*|burada)\\b").containsMatchIn(s) || r("^(?:yine )?deprem(?: m[iu])?(?: oldu)?(?: m[iu])?$").matches(s)) }
    fun uzak(a: Double, b: Double, c: Double, d: Double): Double { val x = Math.toRadians(c - a); val y = Math.toRadians(d - b); val h = Math.sin(x / 2).let { it * it } + Math.cos(Math.toRadians(a)) * Math.cos(Math.toRadians(c)) * Math.sin(y / 2).let { it * it }; return 12742 * Math.asin(Math.sqrt(h)) }
    private fun b(x: Double) = "%.1f".format(java.util.Locale.ROOT, x).replace(".", ",")
    /** [l]: son 24 saat. [ev]: (ad, enlem, boylam) – sorulan yer ya da kayıtlı şehir; [sorulan]: yer sözde geçti. */
    fun soz(l: List<D>, ev: Triple<String, Double, Double>?, sorulan: Boolean, yakin: Boolean, saat: (Long) -> String): String {
        fun satir(x: D) = "• ${saat(x.ms)}, ${b(x.buyukluk)}: ${x.yer}"
        val s = l.sortedByDescending { it.ms }; val y = ArrayList<String>()
        if (ev != null && (sorulan || yakin)) { val n = s.filter { uzak(ev.second, ev.third, it.en, it.boy) <= 150 }; y.add(if (n.isEmpty()) "Son 24 saatte ${ev.first} çevresinde (150 kilometre) kayıtlı deprem yok." else "Son 24 saatte ${ev.first} çevresinde ${n.size} deprem:\n" + (n.take(3) + listOfNotNull(n.maxByOrNull { it.buyukluk })).distinct().sortedByDescending { it.ms }.joinToString("\n") { satir(it) + ", ${Math.round(uzak(ev.second, ev.third, it.en, it.boy))} km uzakta" }) }
        if (!sorulan) { val u = s.filter { it.buyukluk >= 3 }; y.add(if (u.isEmpty()) "Türkiye çevresinde son 24 saatte 3 ve üstü deprem yok." else "3 ve üstü ${u.size} deprem:\n" + (u.take(4) + listOfNotNull(u.maxByOrNull { it.buyukluk })).distinct().sortedByDescending { it.ms }.joinToString("\n") { satir(it) }) }
        return y.joinToString("\n") + (if (yakin) "\nYeni bir sarsıntının listeye girmesi birkaç dakika sürebilir." else "") + "\n(AFAD)" }
}
