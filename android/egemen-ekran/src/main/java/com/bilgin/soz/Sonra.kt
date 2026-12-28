package com.bilgin.soz

/**
 * 1.0.50 — Telefonun kendi yapacağı zamanlı işler: «feneri aç on dakika sonra kapat», «bir saat sessize al», «sabah altıya kadar rahatsız etme», «gece on birde telefonu sessize al».
 * Yalnız geri alınabilen dört iş: ses, fener, müzik durdurma. Zaman sözü burada çözülmez, olduğu gibi taşınır; yapılacağı anda o günün saatine göre hesaplanır.
 */
object Sonra {
    /** [hemen] ve [sonra]: sessiz, sesac, fenerac, fenerkapa, dur · [zaman]: «on dakika sonra», «sabah altıya» */
    data class Isi(val hemen: String, val sonra: String, val zaman: String)
    private fun r(s: String) = trR("(?iu)^$s$")
    private val TEMIZ = trR("(?iu)^(?:egemen |hey |lütfen |bana |şu |bu )+|(?: lütfen| artık| bakalım)+$"); private val GERI = "(?:geri |tekrar |yeniden |otomatik )?"
    private val OPLAR = listOf(
        "sessiz" to r("(?:(?:telefonu|telefonumu|cihazı|sesi) )?(?:sessize|sessiz moda|sessize de) (?:al|geçir|çevir)|(?:telefonu|telefonumu) sessiz yap|(?:(?:telefonun|telefonumun) sesini|sesi|zil sesini) (?:kapat|kes)|(?:beni )?rahatsız etme(?:sinler)?|(?:telefonu )?rahatsız etme(?:yin)? (?:moduna|modunu) (?:al|aç)"),
        "sesac" to r("(?:(?:telefonun|telefonumun) sesini|sesi|sesini|zil sesini) ${GERI}aç|(?:telefonu )?sessizden (?:çıkar|al)|(?:telefonu )?sesliye (?:al|geçir)"),
        "fenerac" to r("(?:el )?(?:feneri|fenerini|fener) ${GERI}(?:aç|yak)"), "fenerkapa" to r("(?:el )?(?:feneri|fenerini|fener) ${GERI}(?:kapat|söndür|kapa)"),
        "dur" to r("(?:müziği|şarkıyı|türküyü|videoyu|radyoyu|çalanı) (?:kapat|durdur|kes)"))
    private fun op(s: String): String? { val t = s.trim(' ', ',', '.'); return OPLAR.firstOrNull { it.second.matches(t) }?.first }
    private val TERS = mapOf("sessiz" to "sesac", "sesac" to "sessiz", "fenerac" to "fenerkapa", "fenerkapa" to "fenerac")
    private const val N = "(?:bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|\\d{1,3}|yarım|çeyrek|buçuk)"; private const val SURE = "$N(?: $N){0,2} (?:dakika|saat|dk)"
    private const val GUN = "(?:bu gece|bu akşam|yarın sabah|yarın akşam|yarın öğlen|yarın gece|bugün|yarın|gece|akşam|sabah|öğlen|öğleden sonra)"; private const val SAAT = "(?:$GUN )?(?:saat )?$N(?: $N){0,2}"
    private const val AN = "(?:$SURE sonra|$SAAT(?:['’]?[dt][ae]| gibi)|(?:yarın |bu )?(?:sabah|akşam|öğlen|gece)(?:leyin)?)"; private const val KADAR = "(?:$SAAT(?:['’]?n?y?[ea])|(?:yarın )?(?:sabaha|akşama|öğlene|öğleye|geceye))"
    private val ONCE_AN = trR("(?iu)^($AN) (.{5,40})$"); private val ORTA_AN = trR("(?iu)^((?:telefonu|telefonumu|telefonun sesini|sesi|(?:el )?feneri|müziği|şarkıyı|videoyu|radyoyu)) ($AN) (.{2,20})$")
    private val IKILI = trR("(?iu)^(.{5,40}?)[,.]? (?:ve |ama |sonra |sonra da )?($AN) (?:de |da )?(.{2,30})$"); private val SURELI = trR("(?iu)^((?:telefonu|telefonumu|beni|(?:el )?feneri|sesi) )?($SURE)(?:l[iıuü][gğ][iıuü]n[ae]|l[iıuü]k| boyunca)? (.{2,40})$")
    private val KADARLI = trR("(?iu)^((?:telefonu|telefonumu|beni|(?:el )?feneri|sesi) )?($KADAR) kadar (.{2,40})$")
    private fun gecerli(z: String) = an(z, An(20000, 720)) != null
    /** Zaman sözünü o anki saate göre çözer. */
    fun an(z: String, s: An): An? { val e = ZamanSoz.saniye; ZamanSoz.saniye = { 0 }      // süreye saniyeyi çağıran ekler; iki kez eklenmesin
        try { return (Isler.coz(Zincir.temizle("$z alarm kur"), s) as? Is.Kur)?.l?.singleOrNull()?.zaman } finally { ZamanSoz.saniye = e } }
    fun coz(m0: String): Isi? { if (m0.length !in 12..90) return null; val m = TEMIZ.replace(m0.trim().trimEnd('.', '!', '?', ' '), "").trim(); if (!trR("(?iu)sess|sesi|fener|rahatsız|müzi|şark|video|radyo|türkü").containsMatchIn(m)) return null
        KADARLI.find(m)?.let { g -> val o = op(g.groupValues[1] + g.groupValues[3]) ?: op(g.groupValues[3]); val t = TERS[o]; if (o in setOf("sessiz", "fenerac") && gecerli(g.groupValues[2])) return Isi(o!!, t!!, g.groupValues[2]) }
        SURELI.find(m)?.let { g -> val o = op(g.groupValues[1] + g.groupValues[3]) ?: op(g.groupValues[3]); val z = g.groupValues[2] + " sonra"; if (o in setOf("sessiz", "fenerac") && gecerli(z)) return Isi(o!!, TERS[o]!!, z) }
        ORTA_AN.find(m)?.let { g -> val o = op(g.groupValues[1] + " " + g.groupValues[3]); if (o != null && gecerli(g.groupValues[2])) return Isi("", o, g.groupValues[2]) }
        ONCE_AN.find(m)?.let { g -> val o = op(g.groupValues[2]); if (o != null && gecerli(g.groupValues[1])) return Isi("", o, g.groupValues[1]) }
        IKILI.find(m)?.let { g -> val o = op(g.groupValues[1]); if (o != null && gecerli(g.groupValues[2])) { val s = g.groupValues[3].trim(); val t = op(s) ?: if (r("${GERI}(?:aç|kapat|söndür|yak|kapa)").matches(s)) TERS[o] else null; if (t != null && t == TERS[o]) return Isi(o, t, g.groupValues[2]) } }
        return null }
    fun yapilacak(o: String) = when (o) { "sessiz" -> "telefonu sessize alacağım"; "sesac" -> "sesi geri açacağım"; "fenerac" -> "feneri açacağım"; "fenerkapa" -> "feneri kapatacağım"; else -> "çalanı durduracağım" }
}
