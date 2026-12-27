package com.bilgin.egemen.ekran

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.text.Editable
import android.text.InputType
import android.text.Layout
import android.text.Spanned
import android.text.TextWatcher
import android.text.style.AbsoluteSizeSpan
import android.text.style.ForegroundColorSpan
import android.text.style.LeadingMarginSpan
import android.text.style.ReplacementSpan
import android.text.style.StrikethroughSpan
import android.text.style.TypefaceSpan
import android.view.MotionEvent
import android.widget.EditText
import com.bilgin.defter.Metin
import com.bilgin.defter.Paragraf
import kotlin.math.abs

/** Notun yazı alanı: düz yazı, başlık, yapılacak kutusu ve madde bir arada; hepsi tek alan olduğu için seçme, kesme, yapıştırma bildiğiniz gibi çalışır. */
@SuppressLint("ViewConstructor", "AppCompatCustomView")
class NotYazi(c: Context, private val t: Tema, private val boy: Float) : EditText(c) {
    var degisti: (() -> Unit)? = null; var imlecDegisti: (() -> Unit)? = null
    private var kendim = false; private var hazir = false
    private val girinti = t.dp(30)
    private class Isaret      // başlık paragrafı
    private var basliklar = emptySet<String>()

    init { background = null; setTextColor(t.yazi); textSize = boy; typeface = android.graphics.Typeface.create("sans-serif", 0); setLineSpacing(0f, 1.32f); gravity = android.view.Gravity.TOP; includeFontPadding = true; hint = "Yazmaya başlayın"; setHintTextColor(t.soluk and 0x00FFFFFF or 0x88000000.toInt()); contentDescription = "Not yazısı"
        inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE or InputType.TYPE_TEXT_FLAG_CAP_SENTENCES or InputType.TYPE_TEXT_FLAG_AUTO_CORRECT; setHorizontallyScrolling(false); isHapticFeedbackEnabled = false; imeOptions = android.view.inputmethod.EditorInfo.IME_FLAG_NO_EXTRACT_UI
        highlightColor = t.vurgu and 0x00FFFFFF or 0x40000000; if (android.os.Build.VERSION.SDK_INT >= 29) { val i = android.graphics.drawable.GradientDrawable().apply { setColor(t.vurgu); setSize(t.dp(2), 0) }; textCursorDrawable = i }
        addTextChangedListener(object : TextWatcher { var bas = 0; var son = 0; var ekli = ""; var butun = false
            override fun beforeTextChanged(s: CharSequence, b: Int, n: Int, a: Int) { if (!kendim && hazir) { butun = b == 0 && n == s.length && n > 0; if (butun) basliklar = paragraflar().filter { it.bicim == "h" }.map { it.metin }.toSet(); anla(a - n) } }
            override fun onTextChanged(s: CharSequence, b: Int, o: Int, n: Int) { bas = b; son = b + n; ekli = if (n <= 2) s.subSequence(b, b + n).toString() else "" }
            override fun afterTextChanged(e: Editable) { if (kendim) return; kendim = true; try { if (ekli == "\n") surdur(e, bas); bicimle(e, bas, minOf(maxOf(son, bas), e.length), if (butun) basliklar else emptySet()) } finally { kendim = false; butun = false }; if (hazir) degisti?.invoke() } }) }
    override fun onSelectionChanged(a: Int, b: Int) { super.onSelectionChanged(a, b); @Suppress("UNNECESSARY_SAFE_CALL") imlecDegisti?.invoke() }

    // ---- paragraflar
    private fun parBas(s: CharSequence, i: Int): Int { var x = i; while (x > 0 && s[x - 1] != '\n') x--; return x }
    private fun parSon(s: CharSequence, i: Int): Int { var x = i; while (x < s.length && s[x] != '\n') x++; return x }
    private fun baslikMi(e: Spanned, a: Int, b: Int) = b > a && e.getSpans(a, b, Isaret::class.java).any { e.getSpanStart(it) == a }
    fun paragraflar(): List<Paragraf> { val e = text ?: return emptyList(); val l = ArrayList<Paragraf>(); var a = 0; while (true) { val b = parSon(e, a); l.add(Metin.paragrafOku(e.subSequence(a, b).toString(), baslikMi(e, a, b))); if (b >= e.length) break; a = b + 1 }; return l }
    fun koy(l: List<Paragraf>) { kendim = true; hazir = false; val s = StringBuilder(); val h = ArrayList<IntArray>(); l.forEachIndexed { i, p -> if (i > 0) s.append('\n'); val a = s.length; s.append(Metin.paragrafYaz(p)); if (p.bicim == "h") h.add(intArrayOf(a, s.length)) }
        setText(s); val e = text!!; for (x in h) if (x[1] > x[0]) e.setSpan(Isaret(), x[0], x[1], Spanned.SPAN_INCLUSIVE_INCLUSIVE); bicimle(e, 0, e.length, emptySet()); kendim = false; hazir = true; geri.clear(); ileri.clear() }

    /** Değişen paragrafların görünüşünü yeniler. */
    private fun bicimle(e: Editable, i: Int, j: Int, eskiBaslik: Set<String>) { var a = parBas(e, i); val son = parSon(e, j)
        while (a <= son) { val b = parSon(e, a); val h = baslikMi(e, a, b) || b > a && eskiBaslik.isNotEmpty() && e.subSequence(a, b).toString() in eskiBaslik
            for (x in e.getSpans(a, minOf(b + 1, e.length), Any::class.java)) if (x is Isaret || x is KutuCiz || x is LeadingMarginSpan || x is StrikethroughSpan || x is ForegroundColorSpan || x is AbsoluteSizeSpan || x is TypefaceSpan) { val sb = e.getSpanStart(x); if (sb in a..b) e.removeSpan(x) }
            if (b > a) { val c = e[a]; val yap = c == '☐' || c == '☑'; if (yap || c == '•') { var m = a + 1; while (m < b && e[m] == ' ') m++; e.setSpan(KutuCiz(c), a, m, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE); e.setSpan(LeadingMarginSpan.Standard(0, girinti), a, b, Spanned.SPAN_EXCLUSIVE_INCLUSIVE); if (c == '☑' && b > m) { e.setSpan(ForegroundColorSpan(t.soluk), m, b, Spanned.SPAN_EXCLUSIVE_INCLUSIVE); e.setSpan(StrikethroughSpan(), m, b, Spanned.SPAN_EXCLUSIVE_INCLUSIVE) } }
                else if (h) { e.setSpan(Isaret(), a, b, Spanned.SPAN_INCLUSIVE_INCLUSIVE); e.setSpan(AbsoluteSizeSpan((boy * 1.22f + .5f).toInt(), true), a, b, Spanned.SPAN_INCLUSIVE_INCLUSIVE); if (android.os.Build.VERSION.SDK_INT >= 28) e.setSpan(TypefaceSpan(t.baslikYazi), a, b, Spanned.SPAN_INCLUSIVE_INCLUSIVE) } }
            if (b > a) { val m = e.subSequence(a, b).toString(); if ('↗' in m || '#' in m) for (r in com.bilgin.defter.Bag.baglar(m).map { it.first } + com.bilgin.defter.Bag.etiketYerleri(m)) e.setSpan(ForegroundColorSpan(t.vurgu), a + r.first, a + r.last + 1, Spanned.SPAN_EXCLUSIVE_EXCLUSIVE) }
            if (b >= e.length) break; a = b + 1 } }
    /** Dokunulan bağın götürdüğü notun başlığı. */
    var bagAc: ((String) -> Unit)? = null
    private fun bagBul(x: Float, y: Float): String? { val l = layout ?: return null; val e = text ?: return null; if ('↗' !in e) return null; val yy = (y - totalPaddingTop + scrollY).toInt(); if (yy < 0 || yy > l.height) return null; val s = l.getLineForVertical(yy); if (x - totalPaddingLeft > l.getLineRight(s) + t.dp(6)) return null; val i = l.getOffsetForHorizontal(s, x - totalPaddingLeft); val a = parBas(e, i); return com.bilgin.defter.Bag.yerdeki(e.subSequence(a, parSon(e, a)).toString(), i - a) }
    /** Listede «Enter»: yeni satır da listededir; boş maddede «Enter» listeyi bitirir. */
    private fun surdur(e: Editable, i: Int) { val a = parBas(e, i); val on = e.subSequence(a, i).toString(); val p = Metin.paragrafOku(on); if (p.bicim != "todo" && p.bicim != "li") return
        if (p.metin.isBlank() && (i + 1 >= e.length || e[i + 1] == '\n')) e.delete(a, i + 1) else e.insert(i + 1, if (p.bicim == "todo") Metin.BOS else Metin.MADDE) }

    /** Seçili paragraflar bu biçime geçer; hepsi zaten öyleyse düz yazıya döner. */
    fun bicim(b: String) { val e = text ?: return; anla(99); kendim = true; try { val s = selectionStart.coerceAtLeast(0); val z = selectionEnd.coerceAtLeast(s); val yer = ArrayList<Int>(); var a = parBas(e, s); while (true) { yer.add(a); val x = parSon(e, a); if (x >= z || x >= e.length) break; a = x + 1 }
            val hepsi = yer.all { val x = parSon(e, it); Metin.paragrafOku(e.subSequence(it, x).toString(), baslikMi(e, it, x)).bicim == b }
            for (q in yer.reversed()) { val x = parSon(e, q); val p = Metin.paragrafOku(e.subSequence(q, x).toString(), baslikMi(e, q, x)); e.getSpans(q, x, Isaret::class.java).forEach { e.removeSpan(it) }; val yeni = Metin.paragrafYaz(Paragraf(p.metin, if (hepsi) "p" else b, false)); val on = Metin.paragrafYaz(p).length - p.metin.length; val yon = yeni.length - p.metin.length
                val eskiOn = (x - q) - p.metin.length; if (eskiOn > 0 || yon > 0 || on > 0) e.replace(q, q + eskiOn, yeni.substring(0, yon)); val x2 = parSon(e, q); if (!hepsi && b == "h" && x2 > q) e.setSpan(Isaret(), q, x2, Spanned.SPAN_INCLUSIVE_INCLUSIVE); bicimle(e, q, q, emptySet()) } } finally { kendim = false }; degisti?.invoke(); imlecDegisti?.invoke() }
    fun simdikiBicim(): String { val e = text ?: return "p"; val a = parBas(e, selectionStart.coerceAtLeast(0)); val b = parSon(e, a); return Metin.paragrafOku(e.subSequence(a, b).toString(), baslikMi(e, a, b)).bicim }
    /** A4 çıktıda yeni sayfanın başlayacağı yerler: (paragraf, harf). Kesik çizgiyle gösterilir. */
    var sayfaBasi: List<Pair<Int, Int>> = emptyList(); set(v) { if (v != field) { field = v; invalidate() } }
    private val kesik = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeWidth = t.dp(1).toFloat(); color = t.soluk; alpha = 110; pathEffect = android.graphics.DashPathEffect(floatArrayOf(t.dp(5).toFloat(), t.dp(5).toFloat()), 0f) }
    override fun onDraw(k: Canvas) { super.onDraw(k); val l = layout ?: return; val e = text ?: return; if (sayfaBasi.isEmpty()) return
        for ((no, s) in sayfaBasi.withIndex()) { var a = 0; var i = 0; while (i < s.first) { val x = e.indexOf('\n', a); if (x < 0) return; a = x + 1; i++ }; val on = Metin.paragrafOku(e.subSequence(a, parSon(e, a)).toString()).let { p -> (parSon(e, a) - a) - p.metin.length }
            val y = l.getLineTop(l.getLineForOffset((a + on + s.second).coerceAtMost(e.length))).toFloat() + totalPaddingTop; val m = "${no + 2}. sayfa"; val yz = Paint(Paint.ANTI_ALIAS_FLAG).apply { textSize = t.dp(11).toFloat(); color = t.soluk }; val w = yz.measureText(m); k.drawLine(0f, y, width - w - t.dp(8), y, kesik); k.drawText(m, width - w, y + t.dp(4), yz) } }
    /** İmlecin bulunduğu satırın yazısı (kutucuk / madde işareti olmadan); işaretlenmiş yapılacaksa boş. */
    fun simdikiYazi(): String { val e = text ?: return ""; val a = parBas(e, selectionStart.coerceAtLeast(0)); val b = parSon(e, a); val p = Metin.paragrafOku(e.subSequence(a, b).toString(), baslikMi(e, a, b)); return if (p.tamam) "" else p.metin }
    /** İmlecin bulunduğu paragrafın bütün yazısı ve imlecin oradaki yeri. */
    fun satirVeImlec(): Pair<String, Int> { val e = text ?: return "" to 0; val i = selectionStart.coerceAtLeast(0); val a = parBas(e, i); return e.subSequence(a, parSon(e, a)).toString() to i - a }
    /** İmlecin olduğu yere yazar (tek «Geri al»). */
    fun ekle(m: String) { val e = text ?: return; anla(99); val i = selectionStart.coerceAtLeast(0); e.insert(i, m); setSelection((i + m.length).coerceAtMost(e.length)) }
    /** İmlecin önündeki «>>» yerine (yoksa imlecin olduğu yere) bağ yazar. */
    fun bagKoy(m: String) { val e = text ?: return; anla(99); var i = selectionStart.coerceIn(0, e.length); if (i >= 2 && e.subSequence(i - 2, i).toString() == ">>") { e.delete(i - 2, i); i -= 2 }; val x = (if (i > 0 && !e[i - 1].isWhitespace()) " " else "") + m + " "; e.insert(i, x); setSelection((i + x.length).coerceAtMost(e.length)) }
    /** Ctrl+Enter: bulunulan satır yapılacaksa işareti değişir, değilse yapılacak olur. */
    fun isaretDegis() { val e = text ?: return; val a = parBas(e, selectionStart.coerceAtLeast(0)); if (a < e.length && (e[a] == '☐' || e[a] == '☑')) isaretle(a) else bicim("todo") }
    private fun isaretle(a: Int) { val e = text ?: return; anla(99); kendim = true; try { val s = selectionStart; val z = selectionEnd; e.replace(a, a + 1, if (e[a] == '☐') "☑" else "☐"); bicimle(e, a, a, emptySet()); if (s in 0..e.length && z in 0..e.length) setSelection(s, z) } finally { kendim = false }; degisti?.invoke() }

    /** Yapay zekâdan kopyalanan yazı başlıkları, maddeleri ve kutucuklarıyla yapışır. [yapisti]: (yazının başlığı, okunan) → başlık nota ad oldu mu. */
    var yapisti: ((String, com.bilgin.cikti.Gelen) -> Boolean)? = null
    override fun onTextContextMenuItem(id: Int): Boolean { if (id != android.R.id.paste) return super.onTextContextMenuItem(id); val m = try { (context.getSystemService(Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager).primaryClip?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.coerceToText(context)?.toString() } catch (_: Exception) { null }; if (m == null || !com.bilgin.cikti.Oku.markdownMu(m)) return super.onTextContextMenuItem(if (android.os.Build.VERSION.SDK_INT >= 23) android.R.id.pasteAsPlainText else id); yapistir(m); return true }
    fun yapistir(m: String) { val e = text ?: return; val g = com.bilgin.cikti.Oku.markdown(m, "\u0000"); val ad = if (g.baslik == "\u0000") "" else g.baslik; anla(99); val l = ArrayList(g.not); if (yapisti?.invoke(ad, g) != true && ad.isNotEmpty()) l.add(0, Paragraf(ad, "h")); if (l.isEmpty()) return
        kendim = true; try { val s = selectionStart.coerceAtLeast(0); val z = selectionEnd.coerceAtLeast(s); val on = e.subSequence(parBas(e, s), s).isNotBlank(); val son = z < e.length && e[z] != '\n'; val b = StringBuilder(if (on) "\n" else ""); val h = ArrayList<IntArray>(); val bas = if (on) s else parBas(e, s); l.forEachIndexed { i, p -> if (i > 0) b.append('\n'); val a = bas + b.length; b.append(Metin.paragrafYaz(p)); if (p.bicim == "h") h.add(intArrayOf(a, bas + b.length)) }; if (son) b.append('\n')
            e.replace(bas, z, b); for (x in h) if (x[1] > x[0]) e.setSpan(Isaret(), x[0], x[1], Spanned.SPAN_INCLUSIVE_INCLUSIVE); bicimle(e, bas, bas + b.length, emptySet()); setSelection((bas + b.length - (if (son) 1 else 0)).coerceIn(0, e.length)) } finally { kendim = false }; degisti?.invoke(); imlecDegisti?.invoke() }

    // ---- kutucuğa dokununca klavye açılmadan işaretlenir
    private var bx = 0f; private var by = 0f; private var kutuda = -1; private var bagda: String? = null
    private fun kutuBul(x: Float, y: Float): Int { val l = layout ?: return -1; val e = text ?: return -1; if (x - totalPaddingLeft > girinti + t.dp(4)) return -1; val s = l.getLineForVertical((y - totalPaddingTop + scrollY).toInt()); if (y - totalPaddingTop + scrollY > l.height) return -1; val a = l.getLineStart(s); return if (a < e.length && (e[a] == '☐' || e[a] == '☑') && (a == 0 || e[a - 1] == '\n')) a else -1 }
    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(o: MotionEvent): Boolean { when (o.actionMasked) { MotionEvent.ACTION_DOWN -> { bx = o.x; by = o.y; kutuda = kutuBul(o.x, o.y); if (kutuda >= 0) return true; bagda = if (bagAc == null) null else bagBul(o.x, o.y); if (bagda != null) return true }
            MotionEvent.ACTION_MOVE -> if (bagda != null) { if (abs(o.x - bx) + abs(o.y - by) > t.dp(14)) bagda = null; return true } else if (kutuda >= 0) { if (abs(o.x - bx) + abs(o.y - by) > t.dp(14)) kutuda = -1; return true }
            MotionEvent.ACTION_UP -> if (bagda != null) { val m = bagda!!; bagda = null; bagAc?.invoke(m); return true } else if (kutuda >= 0) { val k = kutuda; kutuda = -1; if (k == kutuBul(o.x, o.y)) isaretle(k); return true }; MotionEvent.ACTION_CANCEL -> { kutuda = -1; bagda = null } }
        val s = super.onTouchEvent(o); if (o.actionMasked == MotionEvent.ACTION_UP && abs(o.x - bx) + abs(o.y - by) <= t.dp(14) && o.eventTime - o.downTime < android.view.ViewConfiguration.getLongPressTimeout()) altaIn(o.y); return s }
    /** Yazının altındaki boş yere dokununca imleç dokunulan satıra gelir; aradaki boş satırlar kendiliğinden açılır. Bir şey yazılmazsa kaydedilirken atılır. */
    private fun altaIn(y: Float) { val l = layout ?: return; val e = text ?: return; if (e.isEmpty()) return; val alt = totalPaddingTop + l.getLineBottom(l.lineCount - 1) - scrollY; if (y <= alt) return
        val n = ((y - alt) / maxOf(1, lineHeight)).toInt().coerceIn(0, 60) + 1; anla(99); kendim = true; try { e.append("\n".repeat(n)); bicimle(e, e.length, e.length, emptySet()); setSelection(e.length) } finally { kendim = false }; degisti?.invoke(); imlecDegisti?.invoke() }

    // ---- geri al / yinele
    /** Yazının o anki hâli: düz yazı ve başlık paragraflarının yerleri (uzun notta da çabuk alınır). */
    private class An(val m: String, val h: IntArray, val imlec: Int); private val geri = ArrayList<An>(); private val ileri = ArrayList<An>(); private var sonAn = 0L
    private var dikte = false; private var sonDikte = -100000L
    /** Konuşarak yazılan söz: cümle uzadıkça değişen yazı tek «Geri al» ile gider. */
    fun dikteYaz(f: () -> Unit) { dikte = true; try { f() } finally { dikte = false } }
    private fun an(): An { val e = text ?: return An("", IntArray(0), 0); return An(e.toString(), e.getSpans(0, e.length, Isaret::class.java).map { e.getSpanStart(it) }.sorted().toIntArray(), selectionStart) }
    private fun koyYazi(m: String, h: IntArray) { kendim = true; hazir = false; setText(m); val e = text!!; for (a in h) if (a < e.length) { val b = parSon(e, a); if (b > a) e.setSpan(Isaret(), a, b, Spanned.SPAN_INCLUSIVE_INCLUSIVE) }; bicimle(e, 0, e.length, emptySet()); kendim = false; hazir = true; geri.clear(); ileri.clear() }
    private fun anla(fark: Int) { val z = android.os.SystemClock.uptimeMillis(); if (dikte) { val surer = z - sonDikte < 20000; sonDikte = z; if (surer) return } else sonDikte = -100000L; if (z - sonAn > 900 || abs(fark) > 1) { geri.add(an()); if (geri.size > 120) geri.removeAt(0) }; sonAn = z; ileri.clear() }
    val geriVar get() = geri.isNotEmpty(); val ileriVar get() = ileri.isNotEmpty()
    private fun don(al: ArrayList<An>, ver: ArrayList<An>) { val x = al.removeLastOrNull() ?: return; val simdi = an(); val g = ArrayList(geri); val i = ArrayList(ileri); koyYazi(x.m, x.h); geri.addAll(g); ileri.addAll(i); ver.add(simdi); setSelection(x.imlec.coerceIn(0, text!!.length)); sonAn = 0; degisti?.invoke(); imlecDegisti?.invoke() }
    fun geriAl() = don(geri, ileri); fun yinele() = don(ileri, geri)

    /** «☐», «☑», «•» yerine çizilen kutu / nokta. */
    private inner class KutuCiz(val ne: Char) : ReplacementSpan() {
        override fun getSize(p: Paint, s: CharSequence?, a: Int, b: Int, f: Paint.FontMetricsInt?) = girinti
        override fun draw(k: Canvas, s: CharSequence?, a: Int, b: Int, x: Float, ust: Int, y: Int, alt: Int, p0: Paint) { val p = Paint(Paint.ANTI_ALIAS_FLAG); val o = y + (p0.ascent() + p0.descent()) / 2 + t.dp(1) / 2f
            if (ne == '•') { p.color = t.vurgu; k.drawCircle(x + t.dp(9), o, t.dp(3) * .95f, p); return }
            val b0 = t.dp(19).toFloat(); val r = RectF(x + t.dp(1), o - b0 / 2, x + t.dp(1) + b0, o + b0 / 2); val c = t.dp(5.5f).toFloat()
            if (ne == '☑') { p.color = t.vurgu; k.drawRoundRect(r, c, c, p); p.style = Paint.Style.STROKE; p.strokeWidth = t.dp(2).toFloat(); p.strokeCap = Paint.Cap.ROUND; p.strokeJoin = Paint.Join.ROUND; p.color = t.vurguUstu; k.drawPath(Path().apply { moveTo(r.left + b0 * .26f, o + b0 * .02f); lineTo(r.left + b0 * .43f, o + b0 * .2f); lineTo(r.left + b0 * .75f, o - b0 * .19f) }, p) }
            else { p.style = Paint.Style.STROKE; p.strokeWidth = t.dp(1.6f).toFloat(); p.color = t.soluk; r.inset(t.dp(1).toFloat(), t.dp(1).toFloat()); k.drawRoundRect(r, c, c, p) } }
    }
}
