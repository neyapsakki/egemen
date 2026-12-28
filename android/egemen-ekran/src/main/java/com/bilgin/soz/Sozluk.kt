package com.bilgin.soz

import com.bilgin.yaz.Adlar

/** 1.0.40 — Kişisel sözlük: kullanıcının sık geçen adları ve mikrofonun onları nasıl yanlış yazdığı. Android'e bağımlı değildir. */
object Sozluk {
    /** [ad]: doğru yazılışı. [duyulan]: mikrofonun yazdığı yanlış hâller. */
    data class Ad(val ad: String, val duyulan: List<String> = emptyList())
    fun ekle(l: List<Ad>, ad: String, duyulan: String = ""): List<Ad> { val a = ad.trim().replace(Regex("\\s+"), " "); val d = Adlar.kucuk(duyulan.trim()); if (a.length !in 2..40) return l; val e = l.firstOrNull { Adlar.kucuk(it.ad) == Adlar.kucuk(a) }; val y = Ad(a, ((e?.duyulan ?: emptyList()) + d).filter { it.isNotEmpty() && it != Adlar.kucuk(a) }.distinct().takeLast(8)); return (l.filter { it !== e } + y).takeLast(300) }

    private val KEL = Regex("[\\p{L}\\p{N}_]+(?:['’][\\p{L}]+)?"); private fun sade(s: String) = Adlar.kucuk(s).replace('’', '\'')
    private fun kok(s: String) = s.substringBefore('\'').substringBefore('’')
    /**
     * Mikrofonun yazdığı [once] ile kullanıcının elle düzelttiği [simdi] arasında tek bir yer değişmişse: (yanlışı, doğrusu).
     * Yalnız okunuşu benzeyen ve Türkçe sözlükte olmayan ad öğrenilir; «geldi» yerine «gitti» yazmak öğrenilmez.
     */
    fun fark(once: String, simdi: String, turkce: (String) -> Boolean): Pair<String, String>? {
        val a = KEL.findAll(once).map { it.value }.toList(); val hepsi = KEL.findAll(simdi).map { it.value }.toList(); if (a.isEmpty() || hepsi.isEmpty()) return null
        // kutuda başka yazı da olabilir: söylenen parça baştan ve sondan hizalanır
        val aday = HashMap<Pair<String, String>, Float>()
        for (bas in 0 until hepsi.size) for (boy in maxOf(1, a.size - 2)..a.size + 2) { if (bas + boy > hepsi.size) break; val b = hepsi.subList(bas, bas + boy); var i = 0; while (i < a.size && i < b.size && sade(a[i]) == sade(b[i])) i++; var j = 0; while (j < a.size - i && j < b.size - i && sade(a[a.size - 1 - j]) == sade(b[b.size - 1 - j])) j++
            val x = a.subList(i, a.size - j); val y = b.subList(i, b.size - j); if (x.isEmpty() || y.isEmpty() || x.size > 3 || y.size > 3 || a.size > 1 && i + j == 0) continue; if (hepsi.size != a.size && i + j < minOf(2, a.size - 1)) continue
            val d = x.dropLast(1).joinToString(" ") { sade(it) }.let { p -> (if (p.isEmpty()) "" else "$p ") + sade(kok(x.last())) }; val t = (y.dropLast(1) + kok(y.last())).joinToString(" "); if (sade(t) == d) continue
            if (y.size == 1 && turkce(sade(t)) || sade(t).length < 3) continue; val k1 = Adlar.anahtar(d.replace(" ", "")); val k2 = Adlar.anahtar(t.replace(" ", "")); if (k1.isEmpty() || k2.isEmpty()) continue; val u = uzak(k1, k2) / maxOf(k1.length, k2.length).toFloat(); if (u <= .55f) aday[d to t] = u }
        val l = aday.entries.sortedBy { it.value }; return if (l.isEmpty() || l.size > 1 && l[1].value - l[0].value < .1f) null else l[0].key }
    private fun uzak(a: String, b: String): Int { var o = IntArray(b.length + 1) { it }; for (i in 1..a.length) { val d = IntArray(b.length + 1); d[0] = i; for (j in 1..b.length) d[j] = minOf(o[j] + 1, d[j - 1] + 1, o[j - 1] + if (a[i - 1] == b[j - 1]) 0 else 1); o = d }; return o[b.length] }
}
