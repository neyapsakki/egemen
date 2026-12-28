package com.bilgin.cikti

import com.bilgin.defter.Metin
import com.bilgin.defter.Paragraf
import com.bilgin.tablo.Deger
import com.bilgin.tablo.Hucre
import com.bilgin.tablo.Kitap
import com.bilgin.tablo.Stil
import org.xml.sax.Attributes
import org.xml.sax.InputSource
import org.xml.sax.helpers.DefaultHandler
import java.io.ByteArrayInputStream
import java.io.InputStream
import java.util.zip.ZipInputStream
import javax.xml.parsers.SAXParserFactory

/** Dışarıdan gelen yazı: not paragrafları ve içindeki tablolar. */
class Gelen(val baslik: String, val paragraflar: List<Paragraf>, val tablolar: List<List<List<String>>>) {
    /** Gelen yalnızca tablodan mı ibaret. */
    val yalnizTablo get() = tablolar.isNotEmpty() && paragraflar.none { it.metin.isNotBlank() && it.bicim != TABLO }
    /** Notta gösterilecek hâli: tablo satırları «a · b · c» diye okunur. */
    val not get() = paragraflar.map { if (it.bicim == TABLO) Paragraf(it.metin, "li") else it }
    companion object { const val TABLO = "tablo" }
}

/** Markdown, Word ve sunum okur (Android'siz). Biçim olabildiğince korunur, hiçbir yazı atılmaz. */
object Oku {
    // ================================================================ Markdown (yapay zekâların kopyalanan cevabı)
    private val AYRAC = Regex("^\\s*\\|?\\s*:?-{2,}:?\\s*(?:\\|\\s*:?-{2,}:?\\s*)*\\|?\\s*$"); private val BAS = Regex("^\\s{0,3}(#{1,6})\\s+(.+?)\\s*#*\\s*$"); private val MADDE = Regex("^\\s*[-*+•]\\s+(.*)$"); private val KUTU = Regex("^\\s*[-*+]\\s+\\[([ xX])]\\s+(.*)$"); private val CIT = Regex("^\\s*(```|~~~)"); private val YATAY = Regex("^\\s*(?:-{3,}|\\*{3,}|_{3,})\\s*$")
    /** Düz yazı mı, işaretli yazı mı? Yanlışlıkla düz yazıyı bozmasın diye açık bir iz aranır. */
    fun markdownMu(m: String): Boolean { val l = m.lines(); return l.any { BAS.matches(it) || KUTU.matches(it) } || Regex("\\*\\*[^*\\n]+\\*\\*").containsMatchIn(m) || l.zipWithNext().any { (a, b) -> '|' in a && '|' in b && AYRAC.matches(b) } || l.count { Regex("^\\s*[-*]\\s+\\S").containsMatchIn(it) } >= 2 || l.any { CIT.containsMatchIn(it) } }
    private val BAG = Regex("!?\\[([^\\]]*)]\\((<[^>]*>|[^)\\s]+)(?:\\s+\"[^\"]*\")?\\)")
    /** Satır içi işaretleri kaldırır; bağlantının adresi kalır. */
    fun sade(m0: String): String { var m = m0; val kod = ArrayList<String>(); m = Regex("(`+)(.+?)\\1").replace(m) { kod.add(it.groupValues[2].trim()); "\u0001${kod.size - 1}\u0002" }; val kac = ArrayList<String>(); m = Regex("\\\\([\\\\`*_{}\\[\\]()#+\\-.!|<>~])").replace(m) { kac.add(it.groupValues[1]); "\u0003${kac.size - 1}\u0004" }
        m = BAG.replace(m) { val a = it.groupValues[1].trim(); val u = it.groupValues[2].trim('<', '>'); if (a.isEmpty() || a == u) u else "$a ($u)" }; m = Regex("<(https?://[^>\\s]+)>").replace(m, "$1"); m = Regex("(?i)<br\\s*/?>").replace(m, "\n"); m = Regex("(\\*\\*|__)(?=\\S)(.+?)(?<=\\S)\\1").replace(m, "$2"); m = Regex("~~(?=\\S)(.+?)(?<=\\S)~~").replace(m, "$1"); m = Regex("(?<![\\w*])\\*(?=\\S)([^*\\n]+?)(?<=\\S)\\*(?![\\w*])").replace(m, "$1"); m = Regex("(?<![\\w_])_(?=\\S)([^_\\n]+?)(?<=\\S)_(?![\\w_])").replace(m, "$1")
        m = Regex("\u0003(\\d+)\u0004").replace(m) { kac[it.groupValues[1].toInt()] }; return Regex("\u0001(\\d+)\u0002").replace(m) { kod[it.groupValues[1].toInt()] } }
    private fun hucreler(s: String): List<String> { val l = ArrayList<String>(); val b = StringBuilder(); val m = s.trim().removePrefix("|").let { if (it.endsWith("|") && !it.endsWith("\\|")) it.dropLast(1) else it }; var i = 0; while (i < m.length) { val c = m[i]; if (c == '\\' && i + 1 < m.length && m[i + 1] == '|') { b.append('|'); i++ } else if (c == '|') { l.add(b.toString()); b.setLength(0) } else b.append(c); i++ }; l.add(b.toString()); return l.map { sade(it.trim()) } }
    fun markdown(m0: String, ad: String = ""): Gelen { val s = m0.removePrefix("\uFEFF").replace("\r\n", "\n").replace('\r', '\n').lines(); val p = ArrayList<Paragraf>(); val tb = ArrayList<List<List<String>>>(); var baslik = ""; var i = 0; var kod = false
        fun ekle(x: Paragraf) { p.add(x) }
        while (i < s.size) { val x = s[i]
            if (CIT.containsMatchIn(x)) { kod = !kod; i++; continue }; if (kod) { ekle(Paragraf(x)); i++; continue }
            if ('|' in x && i + 1 < s.size && '|' in s[i + 1] && AYRAC.matches(s[i + 1])) { val t = arrayListOf(hucreler(x)); i += 2; while (i < s.size && '|' in s[i] && s[i].isNotBlank()) { t.add(hucreler(s[i])); i++ }; val en = t.maxOf { it.size }; tb.add(t.map { r -> r + List(en - r.size) { "" } }); t.forEach { r -> ekle(Paragraf(r.joinToString(" · ") { it.replace('\n', ' ').ifEmpty { "–" } }, Gelen.TABLO)) }; continue }
            i++; val b = BAS.matchEntire(x); val k = KUTU.matchEntire(x); val md = MADDE.matchEntire(x)
            when { b != null -> if (baslik.isEmpty() && p.none { it.metin.isNotBlank() }) { baslik = sade(b.groupValues[2]); p.clear() } else ekle(Paragraf(sade(b.groupValues[2]), "h")); k != null -> ekle(Paragraf(sade(k.groupValues[2]), "todo", k.groupValues[1] != " ")); YATAY.matches(x) -> ekle(Paragraf("")); md != null -> ekle(Paragraf(sade(md.groupValues[1]), "li")); x.trimStart().startsWith(">") -> ekle(Paragraf(sade(x.trimStart().trimStart('>', ' ')))); else -> sade(x.trimEnd()).split('\n').forEach { ekle(Paragraf(if (x.startsWith("    ")) it else it.trimStart())) } } }
        return toparla(baslik, p, tb, ad) }
    /** Art arda boş satır teke iner; başlığın, maddelerin arasındaki boşluk kalkar. */
    private fun toparla(b0: String, p: List<Paragraf>, tb: List<List<List<String>>>, ad: String): Gelen { val l = ArrayList<Paragraf>(); for ((i, x) in p.withIndex()) { if (x.metin.isBlank()) { val o = l.lastOrNull(); val s = p.drop(i + 1).firstOrNull { it.metin.isNotBlank() }; if (o == null || s == null || o.metin.isBlank() || o.bicim == "h" || s.bicim == "h" && o.bicim != "p" || o.bicim == s.bicim && o.bicim != "p") continue; l.add(Paragraf("")) } else l.add(x) }
        var b = b0.replace('\n', ' ').trim(); if (b.isEmpty()) b = ad.trim(); if (b.isEmpty()) { val i = l.firstOrNull { it.metin.isNotBlank() && it.bicim != Gelen.TABLO }; b = Metin.baslikCikar(i?.metin ?: "Not"); if (i != null && i.metin.trim().trimEnd('.', ':') == b) l.remove(i) }; while (l.firstOrNull()?.metin?.isBlank() == true) l.removeAt(0); return Gelen(b.take(200), l, tb) }

    // ================================================================ Word ve sunum
    private fun ac(i: InputStream, gerek: (String) -> Boolean): Map<String, ByteArray> { val m = LinkedHashMap<String, ByteArray>(); var top = 0L; ZipInputStream(i).use { z -> while (true) { val e = z.nextEntry ?: break; val ad = e.name.removePrefix("/"); if (!gerek(ad)) continue; val o = java.io.ByteArrayOutputStream(); val b = ByteArray(65536); while (true) { val n = z.read(b); if (n < 0) break; top += n; if (top > 80L shl 20) throw java.io.IOException("dosya çok büyük"); o.write(b, 0, n) }; m[ad] = o.toByteArray() } }; return m }
    private fun coz(b: ByteArray, ac: (String, Attributes) -> Unit, kapat: (String) -> Unit, yazi: (String) -> Unit) { val f = SAXParserFactory.newInstance().apply { isNamespaceAware = true; try { setFeature("http://xml.org/sax/features/external-general-entities", false) } catch (_: Exception) {} }
        f.newSAXParser().xmlReader.apply { contentHandler = object : DefaultHandler() { override fun startElement(u: String?, l: String, q: String?, a: Attributes) = ac(l.ifEmpty { q!!.substringAfter(':') }, a); override fun endElement(u: String?, l: String, q: String?) = kapat(l.ifEmpty { q!!.substringAfter(':') }); override fun characters(c: CharArray, s: Int, n: Int) = yazi(String(c, s, n)) }; entityResolver = org.xml.sax.EntityResolver { _, _ -> InputSource(java.io.StringReader("")) }; parse(InputSource(ByteArrayInputStream(b))) } }
    private fun Attributes.v(ad: String): String? { for (i in 0 until length) if (getLocalName(i) == ad || getQName(i).substringAfter(':') == ad) return getValue(i); return null }

    fun docx(i: InputStream, ad: String): Gelen { val d = ac(i) { it == "word/document.xml" || it == "word/styles.xml" }; val belge = d["word/document.xml"] ?: throw java.io.IOException("Word dosyası değil")
        val baslikSt = HashMap<String, Int>(); val maddeSt = HashSet<String>(); d["word/styles.xml"]?.let { b -> var id = ""; coz(b, { n, a -> if (n == "style") id = a.v("styleId") ?: "" else if (n == "numPr") maddeSt.add(id) else if (n == "name") { val v = (a.v("val") ?: "").lowercase(java.util.Locale.ROOT); if (v == "title") baslikSt[id] = 0 else Regex("^heading (\\d)").find(v)?.let { baslikSt[id] = it.groupValues[1].toInt() } } }, {}, {}) }
        val p = ArrayList<Paragraf>(); val tb = ArrayList<List<List<String>>>(); var baslik = ""; val s = StringBuilder(); var t = false; var st = -1; var li = false; var derin = 0; var tablo = ArrayList<List<String>>(); var satir = ArrayList<String>(); val huc = StringBuilder(); var atla = 0
        coz(belge, { n, a -> when (n) { "Fallback", "del", "moveFrom" -> atla++; "p" -> { s.setLength(0); st = -1; li = false }; "pStyle" -> { st = baslikSt[a.v("val") ?: ""] ?: -1; if ((a.v("val") ?: "") in maddeSt) li = true }; "numPr" -> li = true; "t" -> t = true; "tab" -> if (s.isNotEmpty()) s.append(' '); "br", "cr" -> s.append('\n'); "tbl" -> { derin++; if (derin == 1) tablo = ArrayList() }; "tr" -> if (derin == 1) satir = ArrayList(); "tc" -> if (derin == 1) huc.setLength(0) } },
            { n -> when (n) { "Fallback", "del", "moveFrom" -> atla--; "t" -> t = false
                "p" -> { val m = s.toString().trim(); if (derin > 0) { if (m.isNotEmpty()) { if (huc.isNotEmpty()) huc.append(' '); huc.append(m.replace('\n', ' ')) } } else if (st in 0..1 && baslik.isEmpty() && p.none { it.metin.isNotBlank() } && m.isNotEmpty()) baslik = m else m.split('\n').forEach { x -> p.add(if (st >= 0) Paragraf(x, "h") else if (li) Paragraf(x, "li") else Metin.paragrafOku(x)) }; s.setLength(0) }
                "tc" -> if (derin == 1) satir.add(huc.toString()); "tr" -> if (derin == 1 && satir.any { it.isNotBlank() }) tablo.add(satir)
                "tbl" -> { derin--; if (derin == 0 && tablo.isNotEmpty()) { val en = tablo.maxOf { it.size }; tb.add(tablo.map { r -> r + List(en - r.size) { "" } }); tablo.forEach { r -> p.add(Paragraf(r.joinToString(" · ") { it.ifEmpty { "–" } }, Gelen.TABLO)) } } } } }, { if (t && atla == 0) s.append(it) })
        return toparla(baslik, p, tb, ad) }

    fun pptx(i: InputStream, ad: String): Gelen { val d = ac(i) { Regex("ppt/slides/slide\\d+\\.xml").matches(it) }; if (d.isEmpty()) throw java.io.IOException("sunum dosyası değil"); val p = ArrayList<Paragraf>(); val tb = ArrayList<List<List<String>>>(); var baslik = ""
        for ((_, b) in d.entries.sortedBy { Regex("\\d+").find(it.key)!!.value.toInt() }) { val s = StringBuilder(); var t = false; var bas = false; var tablo = ArrayList<List<String>>(); var satir = ArrayList<String>(); var huc: StringBuilder? = null; if (p.isNotEmpty()) p.add(Paragraf(""))
            coz(b, { n, a -> when (n) { "sp" -> bas = false; "ph" -> { val y = a.v("type") ?: ""; bas = y == "title" || y == "ctrTitle" }; "p" -> s.setLength(0); "t" -> t = true; "br" -> s.append(' '); "tbl" -> tablo = ArrayList(); "tr" -> satir = ArrayList(); "tc" -> huc = StringBuilder() } },
                { n -> when (n) { "t" -> t = false; "p" -> { val m = s.toString().trim(); val h = huc; if (h != null) { if (h.isNotEmpty() && m.isNotEmpty()) h.append(' '); h.append(m) } else if (m.isNotEmpty()) { if (bas && baslik.isEmpty() && p.isEmpty()) baslik = m else p.add(if (bas) Paragraf(m, "h") else Metin.paragrafOku(m).let { if (it.bicim == "p") Paragraf(m, "li") else it }) }; s.setLength(0) }
                    "tc" -> { satir.add(huc.toString()); huc = null }; "tr" -> tablo.add(satir); "tbl" -> if (tablo.isNotEmpty()) { tb.add(tablo); tablo.forEach { r -> p.add(Paragraf(r.joinToString(" · ") { it.ifEmpty { "–" } }, Gelen.TABLO)) } } } }, { if (t) s.append(it) }) }
        return toparla(baslik, p, tb, ad) }

    // ================================================================ tablo
    /** Satırlardan tablo dosyası: ilk satır başlık, sütunlar yazıya göre, sayılar sayı olur. */
    fun kitap(l: List<List<List<String>>>): Kitap { val k = Kitap(); l.forEachIndexed { n, t -> val s = if (n == 0) k.sayfalar[0] else k.sayfaEkle(); val sayili = t.drop(1).any { r -> r.any { com.bilgin.tablo.Bicim.sayiOku(it) != null } }; t.forEachIndexed { r, x -> x.forEachIndexed { c, m -> val st = if (r == 0) Stil(kalin = true, zemin = 0xDAEAFB, kenar = true) else Stil(kenar = true, kaydir = m.length > 40); if (r == 0) s.koy(r, c, Hucre(null, Deger.Yazi(m), st)) else s.koy(r, c, try { k.oku(if (m.startsWith("=")) "'$m" else m, st) } catch (_: Exception) { Hucre(null, Deger.Yazi(m), st) }) } }
            for (c in 0 until (t.maxOfOrNull { it.size } ?: 0)) s.en[c] = (t.maxOf { (it.getOrNull(c) ?: "").length } * 1.05f + 3).coerceIn(8f, 34f); s.donukS = 1; if (!sayili && t.size == 1) s.donukS = 0 }; return Kitap.coz(k.json()) }
    /** Panodaki yazı tabloysa satırları: Markdown tablosu ya da Excel'den kopyalanan (sekmeli) hücreler. */
    fun panodan(m: String): List<List<List<String>>>? { if (markdownMu(m)) markdown(m).tablolar.takeIf { it.isNotEmpty() }?.let { return it }; val l = m.trim('\n', '\r').lines(); return if (l.count { '\t' in it } >= maxOf(1, l.size / 2)) listOf(Kitap.ayirSekme(m)) else null }
}
