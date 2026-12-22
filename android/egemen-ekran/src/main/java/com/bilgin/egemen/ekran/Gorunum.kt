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

/** Egemen renkleri: kömür zemin, buz mavisi vurgu. */
object R_ {
    const val ZEMIN = 0xF2141A22.toInt(); const val YUZEY = 0xFF1F2833.toInt(); const val YAZI = 0xFFEAF1F8.toInt(); const val SOLUK = 0xFF9FB0C2.toInt()
    const val VURGU = 0xFF6FC3FF.toInt(); const val KOYU = 0xFF08131F.toInt(); const val TEHLIKE = 0xFFFF7A70.toInt(); const val KEHRIBAR = 0xFFFFC46B.toInt()
}

class Cizer(val c: Context) {
    val y = c.resources.displayMetrics.density
    fun dp(v: Int) = (v * y + .5f).toInt()
    fun kutu(renk: Int, r: Int, kenar: Int = 0): Drawable = RippleDrawable(ColorStateList.valueOf(0x33FFFFFF), GradientDrawable().apply { setColor(renk); cornerRadius = dp(r).toFloat(); if (kenar != 0) setStroke(dp(1), kenar) }, null)
    fun yazi(m: String, boy: Float = 15f, renk: Int = R_.YAZI) = TextView(c).apply { text = m; textSize = boy; setTextColor(renk) }
    fun dugme(m: String, ana: Boolean = false, renk: Int = 0, f: (View) -> Unit) = TextView(c).apply {
        text = m; textSize = 14f; gravity = Gravity.CENTER; minHeight = dp(44); setPadding(dp(13), dp(6), dp(13), dp(6)); isClickable = true
        setTextColor(if (ana) R_.KOYU else if (renk != 0) renk else R_.YAZI); background = kutu(if (ana) R_.VURGU else R_.YUZEY, 12); contentDescription = m; setOnClickListener(f)
        typeface = android.graphics.Typeface.create("sans-serif-medium", 0); isHapticFeedbackEnabled = false
    }
    fun satir(vararg v: View, bos: Int = 6) = LinearLayout(c).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL; v.forEachIndexed { i, x -> addView(x, LinearLayout.LayoutParams(-2, -2).apply { if (i > 0) leftMargin = dp(bos) }) } }
    fun sutun() = LinearLayout(c).apply { orientation = LinearLayout.VERTICAL }
}

/** Kenardaki küçük düğme: Egemen halkası. */
@SuppressLint("ViewConstructor")
class HalkaGorunum(c: Context, private val cz: Cizer) : View(c) {
    private val p = Paint(Paint.ANTI_ALIAS_FLAG)
    init { contentDescription = "Egemen"; isHapticFeedbackEnabled = false }
    override fun onDraw(k: Canvas) {
        val m = width / 2f; val r = m - cz.dp(3)
        p.style = Paint.Style.FILL; p.color = 0xD9141A22.toInt(); k.drawCircle(m, m, r, p)
        p.style = Paint.Style.STROKE; p.strokeWidth = cz.dp(2).toFloat() * 1.2f; p.color = R_.VURGU; k.drawCircle(m, m, r * .62f, p)
        p.style = Paint.Style.FILL; p.color = R_.KEHRIBAR; k.drawCircle(m, m, r * .2f, p)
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
        for ((i, w) in kelimeler.withIndex()) { p.color = if (i in secili) 0x806FC3FF.toInt() else 0x22FFFFFF; val m = cz.dp(1); k.drawRoundRect(w.yer.left * s - m, w.yer.top * s - m, w.yer.right * s + m, w.yer.bottom * s + m, cz.dp(3).toFloat(), cz.dp(3).toFloat(), p) }
        alan?.let { p.style = Paint.Style.STROKE; p.strokeWidth = cz.dp(2).toFloat(); p.color = R_.VURGU; k.drawRoundRect(it, cz.dp(6).toFloat(), cz.dp(6).toFloat(), p) }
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
