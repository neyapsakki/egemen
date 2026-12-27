package com.bilgin.soz

/** Fişin, faturanın okunmuş yazısından tutar, tarih ve iş yeri adı. Emin olunmayan alan boş kalır; kaydetmeden önce kullanıcı görür. */
object Fis {
    class Sonuc(val tutar: String, val gun: Triple<Int, Int, Int>?, val ad: String)
    private const val T = "(\\d{1,3}(?:[. ]\\d{3})+[.,]\\s?\\d{2}|\\d{1,6}[.,]\\s?\\d{2})"
    private val TUTAR = Regex("[*xX₺]?\\s?$T(?!\\d)"); private val GUN = Regex("(?<!\\d)(\\d{1,2})\\s?[./-]\\s?(\\d{1,2})\\s?[./-]\\s?(20\\d{2}|\\d{2})(?!\\d)")
    private val AD_DEGIL = Regex("(?iu)^(?:tarih|saat|fiş|fis|sicil|vergi|vkn|tckn|tel|adres|no|eku|mersis|fatura|e-?arşiv|sayın|teşekkür|bilgi fişi|hoş ?geldiniz|müşteri)|\\d{4,}|mah\\.|cad\\.|sok\\.|(?:v\\.?\\s?d\\.?)$")
    private fun duz(s: String) = com.bilgin.egemen.ekran.Komut.duz(s)
    /** «1.234,50», «1 234.50», «480,5 0» → «1234,50» */
    private fun oku(s: String): java.math.BigDecimal? { val x = s.replace(" ", ""); val k = x.takeLast(2); val t = x.dropLast(3).replace(Regex("[.,]"), ""); return "$t.$k".toBigDecimalOrNull() }
    fun coz(m: String): Sonuc? { val l = m.lines().map { it.trim() }.filter { it.isNotEmpty() }; val s = l.map { duz(it) }
        fun son(i: Int): java.math.BigDecimal? = TUTAR.findAll(l[i]).lastOrNull()?.groupValues?.get(1)?.let { oku(it) }
        // «Genel toplam», «ödenecek», «toplam» sırasıyla; ara toplam, KDV toplamı ve iskonto sayılmaz. Tutar alt satıra kaymış olabilir.
        var t: java.math.BigDecimal? = null
        for (r in listOf("genel ?toplam|odenecek|odenen tutar|vergiler dahil", "^t[o0]pl?am|^t[o0]p\\b|^tutar\\b|\\bt[o0]plam\\b", "nakit|kredi kart|banka kart")) { val i = s.indices.lastOrNull { Regex(r).containsMatchIn(s[it]) && !Regex("ara ?toplam|kdv|iskonto|indirim|matrah|para ustu").containsMatchIn(s[it]) } ?: continue; t = son(i) ?: l.getOrNull(i + 1)?.takeIf { it.length <= 16 }?.let { son(i + 1) }; if (t != null) break }
        if (t == null) t = l.indices.filter { !Regex("para ustu|nakit").containsMatchIn(s[it]) }.mapNotNull { son(it) }.maxOrNull(); if (t == null || t.signum() <= 0) return null
        val g = l.firstNotNullOfOrNull { x -> GUN.find(x)?.groupValues?.let { q -> val y = q[3].toInt().let { if (it < 100) 2000 + it else it }; Triple(y, q[2].toInt(), q[1].toInt()).takeIf { it.second in 1..12 && it.third in 1..31 && y in 2015..2040 } } }
        val ad = l.take(6).firstOrNull { x -> x.count { it.isLetter() } >= 4 && x.length <= 48 && !AD_DEGIL.containsMatchIn(x) && !TUTAR.containsMatchIn(x) } ?: ""
        return Sonuc(t.setScale(2).toPlainString().replace('.', ',').removeSuffix(",00"), g, ad.lowercase(java.util.Locale("tr")).split(" ").joinToString(" ") { it.replaceFirstChar { c -> c.titlecase(java.util.Locale("tr")) } }.trim(' ', '*', '-', '.')) }
}
