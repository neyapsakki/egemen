package com.bilgin.egemen.ekran

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.content.res.ColorStateList
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.widget.LinearLayout
import android.widget.TextView
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min

/** Başka uygulamaların üstünde açılan pencerelerin renkleri (Egemen ekranlarıyla aynı). 1.0.52: Ayarlar'da koyu görünüm seçiliyse bunlar da koyudur; [koyu]'yu [Tema.sec] tazeler. Mikrofon düğmesi hep aynı renktedir. */
object R_ {
    @Volatile var koyu = false
    private fun r(acik: Long, k: Long) = (if (koyu) k else acik).toInt()
    val ZEMIN get() = r(0xFFFFFFFF, 0xFF1A1F26); val YUZEY get() = r(0xFFE9F0F6, 0xFF2A323C); val YAZI get() = r(0xFF1B2530, 0xFFE9ECEF); val SOLUK get() = r(0xFF5F6B78, 0xFF97A1AD); val KENAR get() = r(0xFFD3DEE8, 0xFF38424E)
    val VURGU get() = r(0xFF1668B0, 0xFF8CC8F5); val KOYU get() = r(0xFFFFFFFF, 0xFF0B1722); val TEHLIKE get() = r(0xFFB3261E, 0xFFFF8A80); val KEHRIBAR get() = r(0xFF9A6208, 0xFFEDB45C); val SOZ get() = r(0xFFDCEAF7, 0xFF24394D)
    const val MIK = 0xFF1668B0.toInt(); const val DINLE = 0xFFD5483B.toInt(); const val ASISTAN = 0xFFD9780F.toInt()
}

class Cizer(val c: Context) {
    val y = c.resources.displayMetrics.density
    fun dp(v: Int) = (v * y + .5f).toInt()
    fun kutu(renk: Int, r: Int, kenar: Int = 0): Drawable = RippleDrawable(ColorStateList.valueOf(0x1F000000), GradientDrawable().apply { setColor(renk); cornerRadius = dp(r).toFloat(); if (kenar != 0) setStroke(dp(1), kenar) }, null)
    fun yazi(m: String, boy: Float = 15f, renk: Int = R_.YAZI) = TextView(c).apply { text = m; textSize = boy; setTextColor(renk) }
    fun dugme(m: String, ana: Boolean = false, renk: Int = 0, f: (View) -> Unit) = TextView(c).apply {
        text = m; textSize = 14f; gravity = Gravity.CENTER; minHeight = dp(44); setPadding(dp(13), dp(6), dp(13), dp(6)); isClickable = true
        setTextColor(if (ana) R_.KOYU else if (renk != 0) renk else R_.YAZI); background = kutu(if (ana) R_.VURGU else R_.YUZEY, 12); contentDescription = m; setOnClickListener(f)
        typeface = android.graphics.Typeface.create("sans-serif-medium", 0); isHapticFeedbackEnabled = false
    }
    /** Büyük yazıda ve dar ekranda düğme yazısı alt satıra taşmaz, sığana kadar küçülür. */
    fun tekSatir(v: TextView) { v.maxLines = 1; v.setPadding(dp(6), v.paddingTop, dp(6), v.paddingBottom); if (android.os.Build.VERSION.SDK_INT >= 26) v.setAutoSizeTextTypeUniformWithConfiguration(9, 14, 1, android.util.TypedValue.COMPLEX_UNIT_SP) }
    fun satir(vararg v: View, bos: Int = 6) = LinearLayout(c).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; v.forEachIndexed { i, x -> addView(x, LinearLayout.LayoutParams(-2, -2).apply { if (i > 0) leftMargin = dp(bos) }) } }
    fun sutun() = LinearLayout(c).apply { orientation = LinearLayout.VERTICAL }
}

/** Klavye üstündeki mikrofon: lacivert daire; dinlerken kiremit rengine döner ve çevresindeki halka sesinizle büyür. */
@SuppressLint("ViewConstructor")
class MikDugme(c: Context, private val cz: Cizer) : View(c) {
    private val p = Paint(Paint.ANTI_ALIAS_FLAG); private var renk = R_.MIK; private var s = 0f; private val simge = c.getDrawable(R.drawable.eg_mik)!!.mutate().apply { setTint(0xFFFFFFFF.toInt()) }
    init { isHapticFeedbackEnabled = false }
    fun zemin(r: Int) { if (r != renk) { renk = r; if (r != R_.DINLE && r != R_.ASISTAN) s = 0f; invalidate() } }
    fun seviye(v: Float) { if (renk != R_.DINLE && renk != R_.ASISTAN) return; s = if (v > s) v else s * .8f + v * .2f; invalidate() }
    override fun onDraw(k: Canvas) { val m = width / 2f; val ic = m * .78f
        if (s > .02f) { p.color = renk; p.alpha = 70; k.drawCircle(m, m, ic + (m - ic) * min(1f, s), p) } else { p.color = 0x2E000000; k.drawCircle(m, m + m * .045f, ic + m * .05f, p) }
        p.color = 0xFFFFFFFF.toInt(); k.drawCircle(m, m, ic, p); p.color = renk; k.drawCircle(m, m, ic - cz.dp(2), p)
        val b = (ic * .62f).toInt(); simge.setBounds((m - b).toInt(), (m - b).toInt(), (m + b).toInt(), (m + b).toInt()); simge.draw(k) }
    companion object { /** 16 bit sesin 0-1 arası gürlüğü. */
        fun siddet(b: ByteArray): Float { var t = 0.0; var n = 0; var i = 0; while (i + 1 < b.size) { val v = (b[i].toInt() and 255) or (b[i + 1].toInt() shl 8); t += v.toDouble() * v; n++; i += 8 }; if (n == 0) return 0f; return min(1.0, Math.sqrt(t / n) / 4200).toFloat() } }
}

/** Kenardaki küçük düğme: Egemen halkası. */
@SuppressLint("ViewConstructor")
/** Kenarda duran ince çizgi: dokunma yeri geniştir, görünen kısmı ince. */
class KenarGorunum(c: Context, private val cz: Cizer, private val sagda: Boolean) : View(c) {
    private val p = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG); init { isHapticFeedbackEnabled = false }
    override fun onLayout(d: Boolean, l: Int, t: Int, r: Int, b: Int) { super.onLayout(d, l, t, r, b); if (android.os.Build.VERSION.SDK_INT >= 29) systemGestureExclusionRects = listOf(android.graphics.Rect(0, 0, width, height)) }      // içeri çekmek telefonun «geri» hareketi sayılmasın
    override fun onDraw(k: android.graphics.Canvas) { val en = cz.dp(if (isPressed) 9 else 6).toFloat(); val x = if (sagda) width - en else 0f; val r = en / 2; val u = cz.dp(6).toFloat(); p.color = 0x55FFFFFF; val e = cz.y; k.drawRoundRect(x - e, u - e, x + en + e, height - u + e, r + e, r + e, p); p.color = if (isPressed) R_.MIK else 0xB31668B0.toInt(); k.drawRoundRect(x, u, x + en, height - u, r, r, p) }
    override fun setPressed(v: Boolean) { super.setPressed(v); invalidate() }
}
class HalkaGorunum(c: Context, private val cz: Cizer) : View(c) {
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    init { contentDescription = "Egemen"; isHapticFeedbackEnabled = false }
    override fun onDraw(k: Canvas) {
        val m = width / 2f; val r = m - cz.dp(3)
        p.style = Paint.Style.FILL; p.color = 0x33000000; k.drawCircle(m, m + cz.dp(1), r + cz.dp(1), p); p.color = 0xFFFFFFFF.toInt(); k.drawCircle(m, m, r, p)
        p.style = Paint.Style.STROKE; p.strokeWidth = cz.dp(2).toFloat() * 1.2f; p.color = R_.MIK; k.drawCircle(m, m, r * .62f, p)
        p.style = Paint.Style.FILL; p.color = 0xFFF2B65A.toInt(); k.drawCircle(m, m, r * .22f, p)
    }
}

/** Ekranın üstüne çizim. «Kaydır» açıkken pencere dokunmayı alttaki uygulamaya bırakır (EkranServisi ayarlar). */
@SuppressLint("ViewConstructor")
class KalemGorunum(c: Context, private val cz: Cizer) : View(c) {
    class Cizgi(val yol: Path, val renk: Int, val kalin: Float)
    val cizgiler = ArrayList<Cizgi>()
    var renk = RENK[0]
    private var y0 = 0f; private var x0 = 0f
    private val p = Paint(Paint.ANTI_ALIAS_FLAG).apply { style = Paint.Style.STROKE; strokeCap = Paint.Cap.ROUND; strokeJoin = Paint.Join.ROUND }
    var degisti: () -> Unit = {}
    init { contentDescription = "Çizim alanı" }
    override fun onDraw(k: Canvas) { for (c in cizgiler) { p.color = c.renk; p.strokeWidth = c.kalin; k.drawPath(c.yol, p) } }
    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(e: MotionEvent): Boolean {
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> { x0 = e.x; y0 = e.y; cizgiler.add(Cizgi(Path().apply { moveTo(e.x, e.y); lineTo(e.x + .1f, e.y) }, renk, cz.dp(4).toFloat())) }
            MotionEvent.ACTION_MOVE -> cizgiler.lastOrNull()?.let { c ->
                for (h in 0 until e.historySize) ekle(c, e.getHistoricalX(h), e.getHistoricalY(h)); ekle(c, e.x, e.y)
            }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> degisti()
        }
        invalidate(); return true
    }
    private fun ekle(c: Cizgi, x: Float, y: Float) { if (abs(x - x0) + abs(y - y0) < 2) return; c.yol.quadTo(x0, y0, (x + x0) / 2, (y + y0) / 2); x0 = x; y0 = y }
    fun geri() { if (cizgiler.isNotEmpty()) cizgiler.removeAt(cizgiler.size - 1); invalidate(); degisti() }
    fun temizle() { cizgiler.clear(); invalidate(); degisti() }
    companion object { val RENK = intArrayOf(0xFFFF3B30.toInt(), 0xFF1E88FF.toInt(), 0xFFFFD60A.toInt(), 0xFF111111.toInt()) }
}

/** Donmuş ekran resmi üstünde yazı seçme: parmakla sürükleyince altındaki kelimeler, dokununca o kelime seçilir. */
@SuppressLint("ViewConstructor")
class SecGorunum(c: Context, private val cz: Cizer, private val resim: Bitmap) : View(c) {
    class Kelime(val yazi: String, val yer: Rect, val satir: Int)
    var kelimeler: List<Kelime> = emptyList(); set(v) { field = v; invalidate() }
    val secili = LinkedHashSet<Int>()
    var alan: RectF? = null; private set
    var degisti: () -> Unit = {}
    private val p = Paint(Paint.ANTI_ALIAS_FLAG or Paint.FILTER_BITMAP_FLAG)
    private var x0 = 0f; private var y0 = 0f; private var surukle = false
    private var once: Set<Int> = emptySet()
    init { contentDescription = "Yazı seçme alanı" }
    private fun ol() = width / resim.width.toFloat()      // resim ve görünüm aynı orandadır; döndürmede kapanır

    override fun onDraw(k: Canvas) {
        val s = ol()
        k.drawBitmap(resim, null, RectF(0f, 0f, resim.width * s, resim.height * s), p); k.drawColor(0x40000000)
        p.style = Paint.Style.FILL
        for ((i, w) in kelimeler.withIndex()) { p.color = if (i in secili) 0x806FC3FF.toInt() else 0x33FFFFFF; val m = cz.dp(1); k.drawRoundRect(w.yer.left * s - m, w.yer.top * s - m, w.yer.right * s + m, w.yer.bottom * s + m, cz.dp(3).toFloat(), cz.dp(3).toFloat(), p) }
        alan?.let { p.style = Paint.Style.STROKE; p.strokeWidth = cz.dp(2).toFloat(); p.color = R_.MIK; k.drawRoundRect(it, cz.dp(6).toFloat(), cz.dp(6).toFloat(), p) }
    }

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(e: MotionEvent): Boolean {
        val s = ol()
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> { x0 = e.x; y0 = e.y; surukle = false; once = secili.toSet() }
            MotionEvent.ACTION_MOVE -> if (surukle || abs(e.x - x0) + abs(e.y - y0) > cz.dp(12)) {
                surukle = true
                val a = RectF(min(x0, e.x), min(y0, e.y), max(x0, e.x), max(y0, e.y)); alan = a; secili.clear()
                kelimeler.forEachIndexed { i, w -> if (RectF.intersects(a, RectF(w.yer.left * s, w.yer.top * s, w.yer.right * s, w.yer.bottom * s))) secili.add(i) }
                degisti()
            }
            MotionEvent.ACTION_UP -> if (!surukle) {
                alan = null; val pay = cz.dp(6)
                val i = kelimeler.indices.filter { val r = kelimeler[it].yer; e.x >= r.left * s - pay && e.x <= r.right * s + pay && e.y >= r.top * s - pay && e.y <= r.bottom * s + pay }.minByOrNull { abs(kelimeler[it].yer.exactCenterY() * s - e.y) }
                if (i != null) { if (i in secili) secili.remove(i) else secili.add(i) } else secili.clear()
                degisti()
            }
        }
        invalidate(); return true
    }
    fun hepsi() { alan = null; if (secili.size == kelimeler.size) secili.clear() else kelimeler.indices.forEach { secili.add(it) }; invalidate(); degisti() }
    fun yazi(): String {
        val b = StringBuilder(); var o = -1
        for (i in secili.sorted()) { val w = kelimeler[i]; if (o >= 0) b.append(if (w.satir == o) " " else "\n"); b.append(w.yazi); o = w.satir }
        return b.toString()
    }
    /** Seçilen dikdörtgenin resmi (yoksa bütün ekran). */
    fun kirp(): Bitmap {
        val a = alan ?: return resim; val s = ol()
        val l = (a.left / s).toInt().coerceIn(0, resim.width - 2); val t = (a.top / s).toInt().coerceIn(0, resim.height - 2)
        val w = (a.width() / s).toInt().coerceIn(1, resim.width - l); val h = (a.height() / s).toInt().coerceIn(1, resim.height - t)
        return if (w < 24 || h < 24) resim else Bitmap.createBitmap(resim, l, t, w, h)
    }
}
