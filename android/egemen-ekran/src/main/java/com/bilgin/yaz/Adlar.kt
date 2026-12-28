package com.bilgin.yaz

import java.io.InputStream

/**
 * Yabancı adlar: ses tanıma «şaomi», «Shao mi», «yugrin» yazdığında adın kendisi («Xiaomi», «UGREEN») konur; Türkçe ek korunur («şaominin» → «Xiaomi'nin»).
 * Ada okunuşundan gidilir: iki taraf da aynı sadeleştirmeden geçer ([anahtar]). Türkçe bir sözle çakışan okunuşlar listeye hiç girmez;
 * liste kurulurken 2,2 milyon Türkçe biçim ve 65.900 cümleyle denendi. Listede olmayan ama ekranda yazan adlar da ([ekran]) aynı yoldan tanınır.
 * Android'e bağımlı değildir.
 */
class Adlar(liste: InputStream, sozluk: InputStream) {
    private val serbest = HashMap<String, String>(2048); private val siki = HashMap<String, String>(); private val cok = HashSet<String>(); val ipuclari = ArrayList<String>()
    private val yakin = HashMap<Int, ArrayList<Pair<String, String>>>(); private val adlar = HashMap<String, String>()
    private val bit: ByteArray = sozluk.use { it.readBytes() }; private val m = bit.size * 8L
    init { liste.use { i -> i.bufferedReader(Charsets.UTF_8).forEachLine { s -> val p = s.split('\t'); when (p[0]) { "T" -> { serbest[p[1]] = p[2]; adlar[kucuk(p[2])] = p[2]; if (p[1].length >= 6 && p[2] != p[2].lowercase()) yakin.getOrPut(p[1].length) { ArrayList() }.add(p[1] to p[2]) }; "S" -> { siki[p[1]] = p[2]; adlar[kucuk(p[2])] = p[2] }; "C" -> cok.add(p[1]); "I" -> ipuclari.add(p[1]) } } } }

    /** 1.0.40: kişisel sözlük. [l]: doğru yazılış ve mikrofonun yazdığı yanlış hâller; hazır listeden önce gelir. Kurulduktan sonra bir kez çağrılır. */
    fun kisisel(l: List<Pair<String, List<String>>>) { for ((a, d) in l) { val k = kucuk(a); if (siki[k]?.let { kucuk(it) != k } == true) continue      // «Cemini» yanlışlıkla öğrenilmiş olabilir: bilinen bir adın yanlış yazılışı ad sayılmaz
            adlar[k] = a; siki[k] = a; if (' ' in k) cok.add(k); for (o in if (' ' in k) emptySet() else okunus(a)) anahtar(o).let { if (it.length >= 4) { serbest[it] = a; if (it.length >= 6) yakin.getOrPut(it.length) { ArrayList() }.add(it to a) } }
        for (y in d) { siki[y] = a; if (' ' in y) cok.add(y) }; if (ipuclari.none { it == "$k*" }) ipuclari.add("$k*") }; bellek.clear() }
    /** Bu sözcüklerin içinde bilinen bir yabancı ad yazıyor mu. */
    fun adVar(l: List<String>): Boolean { val w = l.map { kucuk(it).substringBefore('\'').substringBefore('’').trim { c -> !c.isLetterOrDigit() } }; for (n in 1..3) for (i in 0..w.size - n) w.subList(i, i + n).joinToString(" ").let { if (it.length > 2 && it in adlar) return true }; return false }
    /** Sözcüklerin tamamı tek bir ad mı. */
    fun adTam(l: List<String>) = l.joinToString(" ") { kucuk(it).substringBefore('\'').substringBefore('’').trim { c -> !c.isLetterOrDigit() } }.let { it.length > 2 && it in adlar }
    /** Sözcük Türkçede var mı (Bloom süzgeci). */
    fun turkce(s: String): Boolean { var h = -3750763034362895579L; for (b in s.toByteArray(Charsets.UTF_8)) { h = h xor (b.toLong() and 255); h *= 1099511628211L }; val a = h and 0xffffffffL; val b = (h ushr 32) or 1L; for (i in 0 until 7) { val x = (a + i * b) % m; if (bit[(x shr 3).toInt()].toInt() and (1 shl (x and 7).toInt()) == 0) return false }; return true }

    // ---------------------------------------------------------------- ekranda yazan adlar
    private var ekranT: Map<String, String> = emptyMap(); private var ekranY: List<Pair<String, String>> = emptyList()
    /** Ekrandaki yazılardan yabancı adları seçer: içinde büyük harf olan, Türkçede bulunmayan sözcükler. */
    fun sec(yazilar: Collection<String>, en: Int = 14): List<String> { val l = LinkedHashMap<String, String>()
        for (y in yazilar) for (x in SOZ.findAll(y)) { val s = x.value; if (s.length !in 4..18 || s.none { it.isUpperCase() } || s.any { it.isDigit() || it == '_' } || s.any { it in "ğşıİüöçĞŞÜÖÇ" }) continue; val k = kucuk(s); if (turkce(k) || turkce(k.replace('ı', 'i')) || Companion.ekler(k).any { it.second.isNotEmpty() && it.first.length > 3 && turkce(it.first) }) continue; val b = k.replace('ı', 'i'); if (b !in l) l[b] = adlar[b] ?: adlar[k] ?: s; if (l.size >= en) return l.values.toList() }
        return l.values.toList() }
    fun ekran(l: List<String>) { ekranT = l.flatMap { a -> okunus(a).map { anahtar(it) to a } }.toMap().filterKeys { it.length >= 4 }; ekranY = ekranT.toList().filter { it.first.length >= 5 }; bellek.clear() }

    // ---------------------------------------------------------------- düzeltme
    private class Sonuc(val ad: String, val ek: String); private val YOK = Sonuc("", ""); private val bellek = HashMap<String, Sonuc>()
    private fun bul(w: List<String>): Sonuc? { val a = w.joinToString(" "); if (bellek.size > 4000) bellek.clear(); return bellek.getOrPut(a) { ara(w) ?: YOK }.takeIf { it !== YOK } }
    private fun ara(w: List<String>): Sonuc? {
        val son = w.last(); val on = w.dropLast(1); val ek = ekler(son)
        if (w.size > 1) { if (w.all { turkce(it) } && ek.none { (on + it.first).joinToString(" ") in cok }) return null; if (w.drop(1).any { it.length < 2 } && w.joinToString(" ") !in cok) return null }
        for ((g, e) in ek) { siki[(on + g).joinToString(" ")]?.let { return Sonuc(it, e) }; val k = anahtar(on.joinToString("") + g); if (k.length < 4) continue; val a = serbest[k] ?: ekranT[k] ?: continue
            if (!(w.size == 1 && e.isNotEmpty() && son != kucuk(a) && kucuk(a) != g && turkce(son))) return Sonuc(a, e) }
        if (w.size > 1 || son.length < 6 || turkce(son)) return null
        var en: Sonuc? = null; var enU = 9
        for ((g, e) in ek) { if (turkce(g)) return null; val k = anahtar(g); val h = if (k.length >= 10) 2 else if (k.length >= 7 || k.length == 6 && k.last() in "aeiou") 1 else 0; val he = if (k.length >= 5) maxOf(1, h) else 0; if (he == 0) continue      // ekranda yazan ad için daha hoşgörülü
            for ((q, a) in (if (h == 0) emptyList() else (k.length - h..k.length + h).flatMap { yakin[it] ?: emptyList<Pair<String, String>>() }) + ekranY) { if (q[0] != k[0] && q.substring(1, 3) != k.substring(1, 3)) continue; val u = uzak(k, q, he); if (u <= he && (en == null || u < enU || u == enU && e.length < en!!.ek.length)) { en = Sonuc(a, e); enU = u } } }
        return en
    }
    /** Türkçe bir sözle aynı okunan markalar yalnız yanlarındaki söz ne olduklarını söylüyorsa düzeltilir: «onur telefon» → «Honor telefon», «Onur geldi» olduğu gibi kalır. */
    private fun yanindan(m: String): String { if (!ESLI.containsMatchIn(m)) return m; return ESLI.replace(m) { x -> ES_AD[kucuk(x.groupValues[1])]!! + x.groupValues[2] } }
    fun duzelt(m0: String): String {
        val m = yanindan(m0); if (m.isBlank()) return m
        val p = PARCA.findAll(m).map { it.value }.toList(); val o = StringBuilder(); var i = 0
        dis@ while (i < p.size) {
            if (!p[i][0].isLetterOrDigit() && p[i][0] != '_') { o.append(p[i++]); continue }
            for (n in 3 downTo 1) {
                val s = 2 * n - 1; if (i + s > p.size) continue; val q = p.subList(i, i + s)
                if ((1 until s step 2).any { q[it] != " " } || (0 until s - 1 step 2).any { x -> q[x].any { it.isDigit() || it == '\'' || it == '’' } }) continue
                val w = (0 until s step 2).map { kucuk(q[it]) }.toMutableList(); var kes = ""; val t = w.last().indexOfFirst { it == '\'' || it == '’' }; if (t > 0) { kes = w.last().substring(t + 1); w[w.size - 1] = w.last().substring(0, t) }
                val r = bul(w) ?: continue; if (kes.isNotEmpty() && r.ek.isNotEmpty()) continue
                val h = w.joinToString(" "); if (q[0].length > 1 && q[0].all { !it.isLetter() || it.isUpperCase() } && (h == kucuk(r.ad) || h.replace('ı', 'i') == kucuk(r.ad).replace('ı', 'i'))) continue
                val e = kes.ifEmpty { r.ek }.let { if (it == "n") "" else it };      // «ceminin nedir»: ardından gelen sözün başı eke yapışmış; «Gemini'n» diye bir yazılış yok
                val genel = r.ad == r.ad.lowercase(); o.append(if (genel && q[0][0].isUpperCase()) r.ad.replaceFirstChar { if (it == 'i') 'İ' else it.uppercaseChar() } else r.ad); if (e.isNotEmpty()) { if (!genel) o.append('\''); o.append(e) }
                i += s; continue@dis
            }
            o.append(p[i++])
        }
        return o.toString()
    }

    companion object {
        private val ES_AD = mapOf("onur" to "Honor", "honur" to "Honor", "tekno" to "Tecno", "kasper" to "Casper")
        private val ESLI = Regex("(?iu)(?<!\\p{L})(onur|honur|tekno|kasper)(\\s+(?:telefon(?!u\\s+(?:aç|kapat|çal))|tablet|laptop|bilgisayar|marka|magic|x\\d|\\d{2,3}(?!\\p{L}|['’\\d])|spark|camon|pova|nirvana|via|kulaklık|şarj))")
        private val SOZ = Regex("[\\p{L}\\p{N}_]+"); private val PARCA = Regex("[\\p{L}\\p{N}_]+(?:['’][\\p{L}\\p{N}_]+)?|[^\\p{L}\\p{N}_]+")
        private val EK = Regex("(?:l[ae]r)?(?:[ıiuü]?m(?:[ıiuü]z)?|[ıiuü]?n(?:[ıiuü]z)?|s?[ıiuü])?(?:n?[ıiuü]n|[yn]?[ıiuü]|[yn]?[ae]|n?[dt][ae]n?|n?[dt][ae]ki(?:l[ae]r)?|[yn]?l[ae]|c[ae]|l[ıiuü]|s[ıiuü]z)?")
        fun kucuk(s: String) = s.replace('I', 'ı').replace('İ', 'i').lowercase(java.util.Locale.ROOT).replace('â', 'a').replace('î', 'i').replace('û', 'u')
        private val COK = listOf("sch" to "ş", "sh" to "ş", "ch" to "ç", "ph" to "f", "th" to "t", "ck" to "k", "w" to "v", "x" to "ks", "q" to "k", "ğ" to "", "j" to "c")
        /** Okunuşun sade hâli: benzer sesler birleşir, çift harf teke iner. */
        fun anahtar(s0: String): String { var s = kucuk(s0).filter { it in 'a'..'z' || it in '0'..'9' || it in "çğıöşü" }; for ((a, b) in COK) s = s.replace(a, b); s = s.replace('ı', 'i').replace('ü', 'u').replace('ö', 'o')
            val b = StringBuilder(); for (i in s.indices) if (!(s[i] == 'y' && i > 0 && s[i - 1] == 'i' && i + 1 < s.length && s[i + 1] in "aeiou")) b.append(s[i]); val c = StringBuilder(); for (x in b) if (c.isEmpty() || c.last() != x) c.append(x)
            if (c.isNotEmpty()) "bdgc".indexOf(c.last()).let { if (it >= 0) c.setCharAt(c.length - 1, "ptkç"[it]) }; return c.toString() }
        /** (gövde, ek): önce eksiz, sonra kısa ekten uzuna. */
        fun ekler(w: String): List<Pair<String, String>> { val l = arrayListOf(w to ""); for (i in w.length - 1 downTo maxOf(3, w.length - 8)) if (EK.matches(w.substring(i))) l.add(w.substring(0, i) to w.substring(i)); return l }
        /** Listede olmayan adın olası okunuşları: yazıldığı gibi ve İngilizce alışkanlığıyla. */
        private fun okunus(a: String): Set<String> { val k = a.lowercase(java.util.Locale.ROOT); val l = linkedSetOf(k); l.add(k.replace("ee", "i").replace("ea", "i").replace("oo", "u")); for (x in l.toList()) if (x.length > 4 && x.last() == 'e' && x[x.length - 2] !in "aeiou") l.add(x.dropLast(1)); return l }
        fun fark(a: String, b: String) = uzak(a, b, 3)
        private fun uzak(a: String, b: String, en: Int): Int { if (kotlin.math.abs(a.length - b.length) > en) return 9; var o = IntArray(b.length + 1) { it }; for (i in 1..a.length) { val d = IntArray(b.length + 1); d[0] = i; var k = i; for (j in 1..b.length) { d[j] = minOf(o[j] + 1, d[j - 1] + 1, o[j - 1] + if (a[i - 1] == b[j - 1]) 0 else 1); k = minOf(k, d[j]) }; if (k > en) return 9; o = d }; return o[b.length] }
    }
}
