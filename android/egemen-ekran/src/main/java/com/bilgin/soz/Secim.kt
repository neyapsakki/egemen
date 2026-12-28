package com.bilgin.soz

/** «Hangisini istediniz?» sorusuna verilen cevaplar: aynı ya da çok benzeyen söz bir daha gelince sormadan anlaşılır. Yalnız telefonda durur. */
class Secim(kayit: String = "") {
    private val l = LinkedHashMap<String, String>().apply { kayit.split("\n").forEach { val i = it.indexOf('\t'); if (i > 0) put(it.substring(i + 1), it.substring(0, i)) } }
    val sayi get() = l.size
    fun ekle(m: String, niyet: String) { val s = iz(m); if (s.isEmpty()) return; l.remove(s); l[s] = niyet; while (l.size > EN) l.remove(l.keys.first()) }
    /** Sayılar ve saatler değişse de aynı söz sayılır; başka bir konu geçiyorsa benzemez. */
    fun bul(m: String): String? { val s = iz(m); if (s.isEmpty()) return null; l[s]?.let { return it }; val w = s.split(" ").toSet(); if (w.size < 4) return null
        return l.entries.map { (k, v) -> val x = k.split(" ").toSet(); v to (x intersect w).size.toFloat() / (x union w).size }.filter { it.second >= .75f }.maxByOrNull { it.second }?.first }
    fun yaz() = l.entries.joinToString("\n") { it.value + "\t" + it.key }
    private fun iz(m: String) = Isler.sade(m).split(" ").filter { it.isNotEmpty() }.joinToString(" ") { if (SayiSoz.tek(it) != null || it[0].isDigit()) "#" else it }
    private companion object { const val EN = 300 }
}
