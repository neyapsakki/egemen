package com.bilgin.defter

import org.json.JSONArray
import org.json.JSONObject

/** Depo'daki satırın telefondaki karşılığı. [d]: telefonda değişti, daha gönderilmedi. [taban]: Depo'nun bildiği son hâli. */
data class Satir(val k: String, val id: Int = 0, val tur: String = "yazi", val metin: String = "", val bicim: String = "p", val tamam: Boolean = false, val taban: String? = null,
                 val neden: String = "", val dosyaAd: String = "", val boyut: Long = 0, val mime: String = "", val d: Boolean = false) {
    /** Yazı alanında düzenlenen satır; Depo'da sesle yazılmış satırın yazısı da öyledir (ses kaydı Depo'da kalır). */
    val yaziMi get() = (tur == "yazi" || tur == "ses") && bicim != "kaynak"
    fun json(): JSONObject = JSONObject().put("k", k).put("id", id).put("tur", tur).put("metin", metin).put("bicim", bicim).put("tamam", tamam).apply { if (taban != null) put("taban", taban) }.put("neden", neden).put("dosya_ad", dosyaAd).put("boyut", boyut).put("mime", mime).put("d", d)
    companion object {
        /** Hem telefonda saklanan hem Depo'dan gelen biçim (Depo boş alanları göndermez). */
        fun coz(o: JSONObject) = Satir(o.optString("k"), o.optInt("id"), o.optString("tur", "yazi"), o.optString("metin"), o.optString("bicim", "p").ifEmpty { "p" }, o.optBoolean("tamam") || o.optInt("tamam") == 1, if (o.has("taban")) o.getString("taban") else null, o.optString("neden"), o.optString("dosya_ad"), o.optLong("boyut"), o.optString("mime"), o.optBoolean("d"))
        fun liste(a: JSONArray) = (0 until a.length()).map { coz(a.getJSONObject(it)) }
    }
}
/** Yazı alanındaki bir paragraf. */
data class Paragraf(val metin: String, val bicim: String = "p", val tamam: Boolean = false)

/**
 * Yazı alanı ↔ Depo satırları (Android'siz; DefterTest dener).
 * Not telefonda tek yazı gibi düzenlenir; kaydederken her paragrafın hangi satır olduğu bulunur, böylece yalnız değişen satır gönderilir ve
 * Depo'daki sıra, resim, dosya yerinden oynamaz.
 */
object Metin {
    const val BOS = "☐ "; const val DOLU = "☑ "; const val MADDE = "•  "
    fun paragrafYaz(p: Paragraf) = when (p.bicim) { "todo" -> (if (p.tamam) DOLU else BOS) + p.metin; "li" -> MADDE + p.metin; else -> p.metin }
    fun paragrafOku(s: String, baslik: Boolean = false): Paragraf = when {
        s.startsWith("☐") || s.startsWith("☑") -> Paragraf(s.substring(1).trimStart(' '), "todo", s[0] == '☑')
        s.startsWith("•") -> Paragraf(s.substring(1).trimStart(' '), "li")
        baslik && s.isNotBlank() -> Paragraf(s, "h"); else -> Paragraf(s) }
    /** Satırların yazı alanındaki paragrafları; içinde satır sonu olan Depo satırı birkaç paragraf olur. */
    fun paragraflar(l: List<Satir>): List<Paragraf> = l.filter { it.yaziMi }.flatMap { s -> s.metin.split('\n').map { Paragraf(it, s.bicim, s.tamam) } }

    data class Sonuc(val satirlar: List<Satir>, val silinen: List<Pair<Int, String>>, val degisti: Boolean)

    /** Eski satırlar + alandaki yeni paragraflar → yeni satırlar. [kimlik] yeni satıra ad verir. */
    fun kaydet(eski: List<Satir>, yeni0: List<Paragraf>, kimlik: () -> String): Sonuc {
        val yeni = yeni0.dropLastWhile { it.metin.isBlank() && it.bicim == "p" }
        val y = eski.filter { it.yaziMi }; val p = ArrayList<Pair<Int, String>>(); y.forEachIndexed { i, s -> s.metin.split('\n').forEach { p.add(i to it) } }
        // aynı kalan paragraflar (en uzun ortak dizi)
        val es = IntArray(yeni.size) { -1 }; var a = 0; while (a < p.size && a < yeni.size && p[a].second == yeni[a].metin) { es[a] = a; a++ }
        var b = 0; while (b < p.size - a && b < yeni.size - a && p[p.size - 1 - b].second == yeni[yeni.size - 1 - b].metin) { es[yeni.size - 1 - b] = p.size - 1 - b; b++ }
        val n = p.size - a - b; val m = yeni.size - a - b
        if (n > 0 && m > 0 && n.toLong() * m <= 4_000_000) { val t = Array(n + 1) { ShortArray(m + 1) }
            for (i in n - 1 downTo 0) for (j in m - 1 downTo 0) t[i][j] = if (p[a + i].second == yeni[a + j].metin) (t[i + 1][j + 1] + 1).toShort() else maxOf(t[i + 1][j], t[i][j + 1])
            var i = 0; var j = 0; while (i < n && j < m) if (p[a + i].second == yeni[a + j].metin) { es[a + j] = a + i; i++; j++ } else if (t[i + 1][j] >= t[i][j + 1]) i++ else j++ }
        // her eski satırın yeni yazıdaki yeri: ilk ve son eşleşen paragrafı arası
        val ilk = IntArray(y.size) { -1 }; val son = IntArray(y.size) { -1 }; for (j in yeni.indices) if (es[j] >= 0) { val s = p[es[j]].first; if (ilk[s] < 0) ilk[s] = j; son[s] = j }
        val sahip = IntArray(yeni.size) { -1 }; for (s in y.indices) if (ilk[s] >= 0) for (j in ilk[s]..son[s]) sahip[j] = s
        // eşleşmeyenler: aynı aralıktaki eşleşmeyen satırlarla sırayla eşlenir (yazı düzeltilmiş demektir)
        var j = 0; var onceki = -1; while (j < yeni.size) { if (sahip[j] >= 0) { onceki = sahip[j]; j++; continue }
            var e = j; while (e < yeni.size && sahip[e] < 0) e++; val sonraki = if (e < yeni.size) sahip[e] else y.size; var s = onceki + 1; var q = j
            // satır sayısı tutmuyorsa en çok benzeyenler eşlenir
            val bosSatir = (s until sonraki).filter { ilk[it] < 0 }; if (bosSatir.size == e - j) for (x in bosSatir) { sahip[q] = x; ilk[x] = q; son[x] = q; q++ }
            else { for (x in bosSatir) { var en = -1; var ep = 0; for (z in q until e) { val b0 = benzer(y[x].metin, yeni[z].metin); if (b0 > ep) { ep = b0; en = z } }; if (en >= 0 && ep >= 40) { sahip[en] = x; ilk[x] = en; son[x] = en; q = en + 1 } } }
            for (z in j until e) if (sahip[z] >= 0) onceki = maxOf(onceki, sahip[z]); s = 0; j = e }
        var degisti = false; val l = ArrayList<Satir>(); j = 0; val kalan = HashSet<Int>()
        while (j < yeni.size) { val s = sahip[j]
            if (s < 0) { val x = yeni[j]; l.add(Satir(kimlik(), 0, "yazi", x.metin, x.bicim, x.tamam, null, d = true)); degisti = true; j++; continue }
            var e = j; while (e < yeni.size && sahip[e] == s) e++; val metin = yeni.subList(j, e).joinToString("\n") { it.metin }; val x = yeni[j]; val o = y[s]; kalan.add(s)
            if (metin == o.metin && x.bicim == o.bicim && x.tamam == o.tamam) l.add(o) else { l.add(o.copy(metin = metin, bicim = x.bicim, tamam = x.tamam, taban = if (o.d) o.taban else o.metin, d = true)); degisti = true }
            j = e }
        val sil = y.indices.filter { it !in kalan }; if (sil.isNotEmpty()) degisti = true
        // resim, dosya, kaynak: önündeki yazı satırının ardında kalır
        val c = ArrayList<Satir>(); val yer = HashMap<String, MutableList<Satir>>(); var onc = ""; for (s in eski) if (s.yaziMi) { if (y.indexOf(s) in kalan) onc = s.k } else yer.getOrPut(onc) { ArrayList() }.add(s)
        yer[""]?.let { c.addAll(it) }; for (s in l) { c.add(s); yer[s.k]?.let { c.addAll(it) } }
        return Sonuc(c, sil.filter { y[it].id > 0 }.map { y[it].id to (if (y[it].d) y[it].taban ?: "" else y[it].metin) }, degisti)
    }
    /** 0-100: iki satır aynı satırın düzeltilmişi mi (ortak baş + son). */
    private fun benzer(a: String, b: String): Int { if (a.isEmpty() || b.isEmpty()) return 0; val n = minOf(a.length, b.length); var i = 0; while (i < n && a[i] == b[i]) i++; var j = 0; while (j < n - i && a[a.length - 1 - j] == b[b.length - 1 - j]) j++; return if (i + j >= n && n > 1) 90 else (i + j) * 100 / maxOf(a.length, b.length) }

    /** Söylenen sözden başlık: kısa ise sözün kendisi, uzunsa ilk birkaç sözcük. */
    fun baslikCikar(m: String): String { val s = m.trim().replace(Regex("\\s+"), " "); if (s.length <= 60) return s.trimEnd('.', ',', ';', ':'); val c = Regex("^.{8,60}?[.!?:](?=\\s)").find(s)?.value; if (c != null) return c.trimEnd('.', ':'); return s.take(48).substringBeforeLast(' ').trimEnd('.', ',', ';', ':') + "…" }
    private val TR = java.util.Locale("tr"); private val AKS = Regex("\\p{Mn}+")
    fun sade(s: String) = java.text.Normalizer.normalize(s.lowercase(TR).replace('ı', 'i'), java.text.Normalizer.Form.NFD).replace(AKS, "").replace(Regex("['’]"), "")
    private val LISTE = Regex("\\blistesi?\\b")
    /** «Alışveriş listesi» gibi bir nota eklenen «süt, yumurta ve peynir» ayrı ayrı yapılacak olur. */
    fun ekParagraflar(baslik: String, metin: String, sonBicim: String): List<Paragraf> { val yap = sonBicim == "todo" || LISTE.containsMatchIn(sade(baslik)); if (!yap) return listOf(Paragraf(ilkBuyuk(metin), if (sonBicim == "li") "li" else "p"))
        val l = metin.split(Regex("\\s*,\\s*|\\s+ve\\s+")).map { it.trim().trimEnd('.') }.filter { it.isNotEmpty() }; return (if (l.size > 1 && l.all { it.split(' ').size <= 4 }) l else listOf(metin.trimEnd('.'))).map { Paragraf(ilkBuyuk(it), "todo") } }
    fun ilkBuyuk(s: String) = s.trim().let { if (it.isEmpty()) it else it.substring(0, 1).uppercase(TR) + it.substring(1) }
}
