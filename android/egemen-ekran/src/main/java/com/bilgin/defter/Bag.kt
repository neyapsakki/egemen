package com.bilgin.defter

/** 1.0.40 — Notun içinden başka nota geçiş ve #etiket. Bağ, notun yazısında «↗Başlık» diye durur; sonundaki görünmeyen işaret nerede bittiğini söyler. Android'e bağımlı değildir. */
object Bag {
    const val SON = '\u2063'; private val BAG = Regex("↗([^\\n$SON]{1,120})$SON"); private val ETIKET = Regex("(?<![\\p{L}\\p{N}#/&=?])#(\\p{L}[\\p{L}\\p{N}_-]{1,30})(?![\\p{L}\\p{N}])")
    fun yaz(baslik: String) = "↗" + baslik.replace(Regex("[\\n$SON↗]"), " ").trim().take(120) + SON
    /** Yazıdaki bağların yeri ve başlığı. */
    fun baglar(m: String): List<Pair<IntRange, String>> = if ('↗' !in m) emptyList() else BAG.findAll(m).map { it.range to it.groupValues[1] }.toList()
    /** [i] harfine denk gelen bağın başlığı. */
    fun yerdeki(m: String, i: Int): String? = baglar(m).firstOrNull { i in it.first }?.second
    fun etiketYerleri(m: String): List<IntRange> = if ('#' !in m) emptyList() else ETIKET.findAll(m).map { it.range }.toList()
    fun etiketler(m: String): List<String> = if ('#' !in m) emptyList() else ETIKET.findAll(m).map { it.groupValues[1] }.toList()
    /** En çok kullanılandan aza; büyük küçük harf ayrı sayılmaz. */
    fun say(l: Sequence<String>, en: Int = 12): List<String> { val h = LinkedHashMap<String, Pair<String, Int>>(); for (m in l) for (e in etiketler(m).distinctBy { Metin.sade(it) }) { val k = Metin.sade(e); h[k] = (h[k]?.first ?: e) to (h[k]?.second ?: 0) + 1 }; return h.values.sortedByDescending { it.second }.take(en).map { it.first } }
}
