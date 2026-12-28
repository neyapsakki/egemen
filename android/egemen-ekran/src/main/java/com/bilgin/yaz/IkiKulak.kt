package com.bilgin.yaz

/**
 * 1.0.46 — İki ses tanımanın yazısını birleştirir. Türkçeyi birincisi daha iyi yazar, yabancı adı ikincisi: yalnız ikincinin bilinen bir ad duyduğu,
 * birincinin ise orada ad görmediği yer değiştirilir; gerisine dokunulmaz. Android'e bağımlı değildir.
 */
object IkiKulak {
    /** Büyük tanımanın yazısı küçüğünkinin yarısından kısaysa sözün bir kısmını atlamıştır, alınmaz. */
    fun olur(kucuk: String, buyuk: String): Boolean { val a = kucuk.split(' ').count { it.isNotBlank() }; val b = buyuk.split(' ').count { it.isNotBlank() }; return b * 2 >= a && b > 0 && b <= a * 2 + 4 }
    /**
     * 1.0.52 — Arkada başkası konuşurken büyük tanıma onun sözünü de yazıyor, küçüğü yazmıyor. Büyüğün araya kattığı, küçüğün hiç duymadığı iki ve daha çok sözcük alınmaz.
     * 68 gerçek kayıt (sesler eşitlenip karıştırıldı): arkada konuşan varken yüz sözcükte yanlış 15,4 → 9,2; sessizde, gürültüde ve telefon mikrofonunda değişmedi (5,9 · 8,6 · 6,9).
     */
    fun arkaSes(b: String, kucuk: String): String {
        val p = b.split(' ').filter { it.isNotEmpty() }; val q = kucuk.split(' ').filter { it.isNotEmpty() }; if (p.isEmpty() || q.isEmpty() || p.size > 2000 || q.size > 2000) return b
        val ps = p.map { sade(it) }; val qs = q.map { sade(it) }; val d = Array(p.size + 1) { IntArray(q.size + 1) }
        for (i in p.indices.reversed()) for (j in q.indices.reversed()) d[i][j] = if (ps[i] == qs[j]) d[i + 1][j + 1] + 1 else maxOf(d[i + 1][j], d[i][j + 1])
        val o = ArrayList<String>(); var i = 0; var j = 0; var degisti = false
        while (i < p.size || j < q.size) {
            if (i < p.size && j < q.size && ps[i] == qs[j]) { o.add(p[i]); i++; j++; continue }
            val i0 = i; val j0 = j; while ((i < p.size || j < q.size) && !(i < p.size && j < q.size && ps[i] == qs[j])) if (j >= q.size || i < p.size && d[i + 1][j] >= d[i][j + 1]) i++ else j++
            if (i - i0 - (j - j0) < 2) { o.addAll(p.subList(i0, i)); continue }
            degisti = true; o.addAll(q.subList(j0, j)); val son = p[i - 1].last(); if (son in ".?!" && o.isNotEmpty() && o.last().last().isLetterOrDigit()) o[o.size - 1] = o.last() + son }
        return if (degisti && o.isNotEmpty()) o.joinToString(" ") else b }
    /** Büyük tanıma kimi sözü küçük harfle başlatıyor, sonuna nokta koymuyor; [kucuk] koyduysa o da koyar. */
    fun cerceve(b: String, kucuk: String): String { if (b.isBlank() || kucuk.isBlank()) return b; var s = b; if (kucuk.trimStart()[0].isUpperCase() && s[0].isLowerCase()) s = Noktala.buyut(s); val n = kucuk.trimEnd().last(); if (n in ".?!" && s.last().isLetterOrDigit()) s += n; return s }
    private val RAKAM = Regex("\\d")
    private fun sade(s: String) = Adlar.kucuk(s).filter { it.isLetterOrDigit() }
    /** [a]: gösterilen yazı (noktalı, adları düzeltilmiş). [b]: ikinci tanımanın ham yazısı. */
    /** [titiz]: [a] büyük tanımadansa, sözcük sayısı farklı yer ancak karşısı baştan sona bilinen tek bir adsa değiştirilir. */
    fun birles(a: String, b: String, x: Adlar, titiz: Boolean = false): String {
        if (a.isBlank() || b.isBlank()) return a
        val p = a.split(' ').filter { it.isNotEmpty() }; val q = x.duzelt(b).split(' ').filter { it.isNotEmpty() }; if (p.size > 2000 || q.size > 2000) return a
        val ps = p.map { sade(it) }; val qs = q.map { sade(it) }; val d = Array(p.size + 1) { IntArray(q.size + 1) }
        for (i in p.indices.reversed()) for (j in q.indices.reversed()) d[i][j] = if (ps[i] == qs[j]) d[i + 1][j + 1] + 1 else maxOf(d[i + 1][j], d[i][j + 1])
        val o = ArrayList<String>(); var i = 0; var j = 0
        while (i < p.size || j < q.size) {
            if (i < p.size && j < q.size && ps[i] == qs[j]) { o.add(p[i]); i++; j++; continue }
            val i0 = i; val j0 = j; while ((i < p.size || j < q.size) && !(i < p.size && j < q.size && ps[i] == qs[j])) if (j >= q.size || i < p.size && d[i + 1][j] >= d[i][j + 1]) i++ else j++
            val u = p.subList(i0, i); val v = q.subList(j0, j)
            if (u.size !in 1..4 || v.size !in 1..4 || u.any { RAKAM.containsMatchIn(it) } || !x.adVar(v) || x.adVar(u) || yakinTurkce(u, v, x) || titiz && u.size != v.size && !x.adTam(v)) { o.addAll(u); continue }
            if (u.size == v.size) { var k = 0; while (k < u.size) { val n = (minOf(3, u.size - k) downTo 1).firstOrNull { x.adTam(v.subList(k, k + it)) }; if (n == null) o.add(u[k++]) else { koy(o, u.subList(k, k + n), v.subList(k, k + n)); k += n } } } else koy(o, u, v) }
        return o.joinToString(" ") }
    private fun koy(o: ArrayList<String>, u: List<String>, v: List<String>) { val son = u.last().takeLastWhile { !it.isLetterOrDigit() }.let { if (it == "'" || it == "’") "" else it }; val y = v.toMutableList(); y[y.size - 1] = y.last() + son
        if (u[0][0].isUpperCase() && (o.isEmpty() || o.last().last() in ".?!")) y[0] = y[0].replaceFirstChar { if (it == 'i') 'İ' else it.uppercaseChar() }; o.addAll(y) }
    /** «onda» yerine «Honda»: düzgün bir Türkçe söz, bir harf farkla ada benziyorsa Türkçesi kalır. */
    private fun yakinTurkce(u: List<String>, v: List<String>, x: Adlar) = u.all { x.turkce(sade(it)) } && Adlar.fark(u.joinToString("") { sade(it) }, v.joinToString("") { sade(it) }) <= 1
}
