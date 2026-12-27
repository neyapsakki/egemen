package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * 1.0.40 — Düzeltme hafızası: «öyle demedim, … demek istedim» ya da anlaşılmayan sözün hemen ardından söylenen doğrusu saklanır.
 * Aynı söz yeniden söylenince doğrusu yapılır; benzer sözde beyne örnek olarak gösterilir. Kural yazmadan genellenir. Android'e bağımlı değildir.
 */
class Hatira(kayit: List<Cift> = emptyList()) {
    /** [soz]: söylenen; [dogru]: kullanıcının sonradan verdiği açık söz. [iyi]/[kotu]: kaç kez işe yaradı, kaç kez reddedildi. */
    data class Cift(val soz: String, val dogru: String, val iyi: Int = 1, val kotu: Int = 0, val ms: Long = 0)
    private val l = ArrayList(kayit); val hepsi: List<Cift> get() = l.toList()

    /** Sayı ve saat değişebilir, adlar değişebilir: eşleşme yalnız sözün bütününe bakar. */
    fun ekle(soz: String, dogru: String, ms: Long): Boolean { val s = soz.trim(); val d = dogru.trim(); if (s.length < 4 || d.length < 4 || iz(s) == iz(d) || s.length > 300 || d.length > 300) return false
        val i = l.indexOfFirst { iz(it.soz) == iz(s) }; if (i >= 0) l[i] = l[i].copy(dogru = d, iyi = if (iz(l[i].dogru) == iz(d)) l[i].iyi + 1 else 1, kotu = 0, ms = ms) else l.add(Cift(s, d, ms = ms)); while (l.size > EN_COK) l.remove(l.minByOrNull { it.ms }!!); return true }
    /** Aynı söz daha önce düzeltildiyse doğrusu. */
    fun ayni(soz: String): Cift? = l.firstOrNull { iz(it.soz) == iz(soz) && it.kotu <= it.iyi }
    /** Beyne gösterilecek en benzer örnekler. */
    fun benzer(soz: String, en: Int = 4): List<Cift> { val a = parca(soz); return l.filter { it.kotu <= it.iyi }.map { it to yakin(a, parca(it.soz)) }.filter { it.second >= ESIK }.sortedByDescending { it.second }.take(en).map { it.first } }
    fun oldu(soz: String, iyi: Boolean) { val i = l.indexOfFirst { iz(it.soz) == iz(soz) }; if (i >= 0) { l[i] = if (iyi) l[i].copy(iyi = l[i].iyi + 1) else l[i].copy(kotu = l[i].kotu + 1); if (l[i].kotu > l[i].iyi + 1) l.removeAt(i) } }
    fun sil(c: Cift) { l.remove(c) }

    companion object {
        const val EN_COK = 300; const val ESIK = .30f
        fun iz(s: String) = Komut.duz(Zincir.temizle(s)).replace(Regex("[^a-z0-9]+"), " ").trim()
        private fun parca(s: String): Map<String, Int> { val x = " " + iz(s) + " "; val m = HashMap<String, Int>(); for (i in 0..x.length - 3) m.merge(x.substring(i, i + 3), 1, Int::plus); return m }
        private fun yakin(a: Map<String, Int>, b: Map<String, Int>): Float { if (a.isEmpty() || b.isEmpty()) return 0f; var t = 0.0; for ((k, v) in a) t += v * (b[k] ?: 0); return (t / Math.sqrt(a.values.sumOf { it * it }.toDouble() * b.values.sumOf { it * it })).toFloat() }

        private val RED = "(?:hayır[,.]?\\s+|yok[,.]?\\s+)?(?:ben\\s+)?(?:(?:öyle|onu|bunu|böyle)\\s+(?:demedim|demek istemedim|istemedim|değil)|yanlış\\s+(?:anladın|oldu|yaptın|bu)|(?:bu|o)\\s+değil(?:di)?(?=\\s*[,.;:!]|\\s*$)|olmadı\\s+(?:bu|öyle))"
        private val DUZELTME = rx("^$RED[,.;:]?\\s+(?:ben\\s+)?(?:şunu\\s+(?:dedim|demek istedim)[,.:]?\\s+)?(.{4,300}?)(?:\\s+(?:demek\\s+istedim|demek\\s+istiyorum|dedim|diyorum|istedim))?[\\s.!]*$", true)
        private val YALNIZ_RED = rx("^$RED(?:\\s+(?:ki|ya|egemen))?[\\s.!]*$", true)
        private val DEMEK = rx("^(.{4,300}?)\\s+(?:demek\\s+istedim|demek\\s+istemiştim)[\\s.!]*$", true)
        /** «Öyle demedim, Hepsiburada'da ara» → doğrusu; yalnız «öyle demedim» → "" (doğrusu sorulur); düzeltme değilse null. */
        fun duzeltme(m: String): String? { val s = m.trim(); if (YALNIZ_RED.containsMatchIn(s)) return ""; DUZELTME.find(s)?.let { return it[1]!!.trim().trim(',', '.', ' ') }; DEMEK.find(s)?.let { return it[1]!!.trim().trim(',', '.', ' ') }; return null }
        /** Beynin talimatına eklenecek örnekler. */
        fun ornek(l: List<Cift>) = if (l.isEmpty()) "" else "Bu kullanıcının daha önce düzelttikleri (benzerini böyle çevir):\n" + l.joinToString("\n") { "«${it.soz}» → ${it.dogru}" } + "\nŞimdi çevir:\n"
        /** Az önceki sözün başka türlü söylenişi mi: ilki anlaşılmadıysa ikincisi onun doğrusu sayılır. */
        fun ayniIstek(once: String, simdi: String): Boolean { val a = iz(once).split(' ').filter { it.length > 2 }.map { it.take(4) }.toSet(); val b = iz(simdi).split(' ').filter { it.length > 2 }.map { it.take(4) }.toSet(); val k = a.intersect(b).size; return iz(once) != iz(simdi) && k >= 1 && k * 2 >= minOf(a.size, b.size) }
    }
}
