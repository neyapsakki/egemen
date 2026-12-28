package com.bilgin.soz

/** 1.0.50 — «Dişçi randevum ne zaman», «Selim'in doğum günü ne zaman»: önce kullanıcının kendi hatırlatmalarına bakılır; internette aranacak bir şey değildir. */
object BenimIsim {
    /** [sozler]: aranan sözler · [ad]: söylendiği gibi · [benim]: «randevum» gibi yalnız kullanıcının bileceği bir şey mi */
    data class Soru(val sozler: List<String>, val ad: String, val benim: Boolean)
    private val NE = trR("(?iu)^(?:egemen |peki |acaba |benim |bizim )*(.{3,50}?) (?:ne zaman(?:dı|ydı)?|(?:saat )?kaçta(?:ydı)?|hangi gün(?:dü)?|ayın kaçında(?:ydı)?|hangi tarihte(?:ydi)?)[?.! ]*$")
    private val GENEL = Regex("^(?:randevu|toplanti|hatirlatma|muayene|gorusme|bulusma|kontrol|ziyaret)"); private val BENIM = trR("(?iu)(?<!\\p{L})(?:randevu|toplantı|muayene|görüşme|buluşma)(?:y?[ıiuü]?m|m[ıiuü]z)(?!\\p{L})"); private val DOGUM = trR("(?iu)doğum günü"); private val ATLA = setOf("ile", "icin", "olan", "bir", "olacak", "bizim", "benim", "var", "gun", "gunu")
    private fun w(s: String) = Isler.sade(s).replace(Regex("['’]\\p{L}*"), "").split(Regex("[^\\p{L}\\d]+")).filter { it.length > 2 }
    fun coz(m: String): Soru? { val g = NE.find(m.trim()) ?: return null; val ad = g.groupValues[1].trim(); val l = w(ad).filter { it !in ATLA }; if (l.isEmpty() || l.size > 5) return null; return Soru(l.filterNot { GENEL.containsMatchIn(it) }.ifEmpty { l }, ad, BENIM.containsMatchIn(ad) || DOGUM.containsMatchIn(ad)) }
    private fun ayni(a: String, b: String): Boolean { val k = minOf(a.length, b.length, 5).coerceAtLeast(3); return a.length >= 3 && b.length >= 3 && a.take(k) == b.take(k) }
    /** Bütün sözleri taşıyan ilk hatırlatmanın sırası, yoksa -1. */
    fun bul(s: Soru, l: List<String>): Int = l.indexOfFirst { x -> val y = w(x); s.sozler.all { a -> y.any { ayni(a, it) } } }
}
