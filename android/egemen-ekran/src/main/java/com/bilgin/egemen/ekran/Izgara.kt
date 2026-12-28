package com.bilgin.egemen.ekran

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Typeface
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import android.text.TextUtils
import android.view.GestureDetector
import android.view.InputDevice
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import android.widget.OverScroller
import com.bilgin.tablo.Alan4
import com.bilgin.tablo.Deger
import com.bilgin.tablo.Hucre
import com.bilgin.tablo.Kitap
import com.bilgin.tablo.Sayfa
import com.bilgin.tablo.Yer
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min

/** Tablonun kendisi: parmakla kayar, iki parmakla büyür, donuk satır / sütun yerinde kalır. Yalnız çizer ve dokunuşu bildirir; değişikliği [TabloSayfasi] yapar. */
@SuppressLint("ViewConstructor")
class Izgara(c: Context, private val t: Tema, val kitap: Kitap) : View(c) {
    interface Olay { fun secildi(); fun duzenle(); fun menu(x: Float, y: Float); fun bas(s: Int, c: Int): Boolean; fun surukle(a: Alan4): Boolean; fun enDegisti(c: Int, en: Float) }
    var olay: Olay? = null; var sf: Sayfa = kitap.sayfalar[0]; private set
    /** Seçili alan; ([as_], [ac]) seçimin başladığı, yazılan hücre. */
    var secim = Alan4(0, 0, 0, 0); private set; var as_ = 0; private set; var ac = 0; private set
    var olcek = 1f; private var kx = 0f; private var ky = 0f
    /** Formül yazarken renklendirilen adresler. */
    var vurgular: List<Pair<Alan4, Int>> = emptyList(); set(v) { field = v; invalidate() }
    private val yog = resources.displayMetrics.density; private val olcY = min(1.35f, resources.configuration.fontScale)
    private val basB get() = 26 * yog * min(1.3f, max(.85f, olcek)); private val basE: Float get() = 38 * yog * min(1.3f, max(.85f, olcek))
    private var satirSay = 0; private var sutunSay = 0; private var solX = FloatArray(1); private var ustY = FloatArray(1)
    private val y = TextPaint(Paint.ANTI_ALIAS_FLAG); private val p = Paint(); private val kydr = OverScroller(c); private val DUZ = Typeface.create("sans-serif", Typeface.NORMAL)
    private val yaziOn = HashMap<Long, String>()

    init { contentDescription = "Tablo alanı"; isFocusable = true; isFocusableInTouchMode = true; isHapticFeedbackEnabled = false; if (android.os.Build.VERSION.SDK_INT >= 26) defaultFocusHighlightEnabled = false; olcule() }
    fun sayfa(x: Sayfa) { sf = x; kx = 0f; ky = 0f; as_ = 0; ac = 0; secim = Alan4(0, 0, 0, 0); olcule(); invalidate(); olay?.secildi() }
    /** İçerik ya da ölçü değişti. */
    fun tazele() { if (sf !in kitap.sayfalar) sf = kitap.sayfalar.firstOrNull { it.ad == sf.ad } ?: kitap.sayfalar[0]; yaziOn.clear(); olcule(); sinirla(); invalidate() }
    private fun olcule() { val (s, c) = sf.sinir(); satirSay = max(100, max(s + 40, secim.s2 + 30)); sutunSay = max(26, max(c + 8, secim.c2 + 6)).coerceAtMost(500); solX = FloatArray(sutunSay + 1); for (i in 0 until sutunSay) solX[i + 1] = solX[i] + enPx(i); ustY = FloatArray(satirSay + 1); for (i in 0 until satirSay) ustY[i + 1] = ustY[i] + boyPx(i) }
    private fun enPx(c: Int) = ((sf.en[c] ?: Sayfa.EN).let { if (it <= 0f) 0f else it * 7 + 5 }) * yog * olcek * (1 + (olcY - 1) * .7f)
    private fun boyPx(s: Int): Float { val b = sf.boy[s]; return if (b != null) b * 4 / 3 * yog * olcek * olcY else { var n = 1; var pn = 11; for (c in 0 until min(sutunSay, 40)) { val h = sf.al(s, c) ?: continue; if (h.stil.punto > pn) pn = h.stil.punto; if (h.stil.kaydir) { val m = kitap.goster(sf, s, c); if (m.length > 8) { y.textSize = h.stil.punto * 1.25f * yog * olcek * olcY; y.typeface = if (h.stil.kalin) Typeface.DEFAULT_BOLD else DUZ; n = max(n, StaticLayout.Builder.obtain(m, 0, m.length, y, max(20, (enPx(c) - 10 * yog * olcek).toInt())).build().lineCount) } } }; max(30f, pn * 1.9f + 9) * yog * olcek * olcY + (n - 1) * pn * 1.55f * yog * olcek * olcY } }
    private val donX get() = solX[min(sf.donukC, sutunSay)]; private val donY get() = ustY[min(sf.donukS, satirSay)]
    private fun sinirla() { if (width == 0) return; kx = kx.coerceIn(0f, max(0f, solX[sutunSay] - (width - basE))); ky = ky.coerceIn(0f, max(0f, ustY[satirSay] - (height - basB))) }
    override fun onSizeChanged(w: Int, h: Int, a: Int, b: Int) { sinirla(); post { goster(as_, ac) } }

    private fun x(c: Int) = basE + solX[c] - if (c < sf.donukC) 0f else kx; private fun yy(s: Int) = basB + ustY[s] - if (s < sf.donukS) 0f else ky
    private fun bul(d: FloatArray, n: Int, v: Float): Int { var a = 0; var b = n - 1; while (a < b) { val o = (a + b + 1) / 2; if (d[o] <= v) a = o else b = o - 1 }; return a }
    fun sutunda(px: Float): Int { val v = px - basE; return bul(solX, sutunSay, if (v < donX) v else v + kx) }
    fun satirda(py: Float): Int { val v = py - basB; return bul(ustY, satirSay, if (v < donY) v else v + ky) }
    fun kutu(s: Int, c: Int): RectF { val b = sf.birlesik.firstOrNull { it.icinde(s, c) } ?: Alan4(s, c, s, c); return RectF(x(b.c1), yy(b.s1), x(b.c1) + solX[min(b.c2 + 1, sutunSay)] - solX[b.c1], yy(b.s1) + ustY[min(b.s2 + 1, satirSay)] - ustY[b.s1]) }

    // ================================================================ çizim
    override fun onDraw(k: Canvas) { k.drawColor(t.yuzey); if (width == 0) return; val W = width.toFloat(); val H = height.toFloat(); val dx = basE + donX; val dy = basB + donY
        val c0 = max(sf.donukC, sutunda(dx + 1)); val s0 = max(sf.donukS, satirda(dy + 1)); val c1 = sutunda(W); val s1 = satirda(H)
        bolge(k, s0, s1, c0, c1, dx, dy, W, H); if (sf.donukS > 0) bolge(k, 0, sf.donukS - 1, c0, c1, dx, basB, W, dy); if (sf.donukC > 0) bolge(k, s0, s1, 0, sf.donukC - 1, basE, dy, dx, H); if (sf.donukS > 0 && sf.donukC > 0) bolge(k, 0, sf.donukS - 1, 0, sf.donukC - 1, basE, basB, dx, dy)
        // başlıklar
        p.style = Paint.Style.FILL; p.color = t.girinti; k.drawRect(0f, 0f, W, basB, p); k.drawRect(0f, 0f, basE, H, p); y.typeface = DUZ; y.isFakeBoldText = false; y.textAlign = Paint.Align.CENTER; y.isUnderlineText = false; y.textSkewX = 0f
        val sb = y; fun sutunBas(a: Int, b: Int, sol: Float) { k.save(); k.clipRect(sol, 0f, W, basB); for (c in a..b) { val q = x(c); val e = solX[c + 1] - solX[c]; if (e <= 0) continue; val s = c in secim.c1..secim.c2; if (s) { p.color = t.vurgu; k.drawRect(q, 0f, q + e, basB, p) }; sb.color = if (s) t.vurguUstu else t.soluk; sb.textSize = 12f * yog * min(1.2f, max(.85f, olcek)); k.drawText(Yer.harf(c), q + e / 2, basB / 2 + sb.textSize * .36f, sb); p.color = t.cizgi; k.drawRect(q + e - 1, 0f, q + e, basB, p) }; k.restore() }
        fun satirBas(a: Int, b: Int, ust: Float) { k.save(); k.clipRect(0f, ust, basE, H); for (s in a..b) { val q = yy(s); val e = ustY[s + 1] - ustY[s]; if (e <= 0) continue; val z = s in secim.s1..secim.s2; if (z) { p.color = t.vurgu; k.drawRect(0f, q, basE, q + e, p) }; sb.color = if (z) t.vurguUstu else t.soluk; sb.textSize = 12f * yog * min(1.2f, max(.85f, olcek)) * if (s >= 999) .85f else 1f; k.drawText((s + 1).toString(), basE / 2, q + e / 2 + sb.textSize * .36f, sb); p.color = t.cizgi; k.drawRect(0f, q + e - 1, basE, q + e, p) }; k.restore() }
        sutunBas(c0, c1, dx); if (sf.donukC > 0) sutunBas(0, sf.donukC - 1, basE); satirBas(s0, s1, dy); if (sf.donukS > 0) satirBas(0, sf.donukS - 1, basB); p.color = t.girinti; k.drawRect(0f, 0f, basE, basB, p); p.color = t.cizgi; k.drawRect(basE - 1, 0f, basE, H, p); k.drawRect(0f, basB - 1, W, basB, p); if (sf.donukS > 0) { p.color = t.soluk; k.drawRect(0f, dy - yog, W, dy, p) }; if (sf.donukC > 0) { p.color = t.soluk; k.drawRect(dx - yog, 0f, dx, H, p) } }
    private fun bolge(k: Canvas, s0: Int, s1: Int, c0: Int, c1: Int, l: Float, u: Float, r: Float, a: Float) { if (r <= l || a <= u) return; k.save(); k.clipRect(l, u, r, a); p.style = Paint.Style.FILL
        for (s in s0..s1) for (c in c0..c1) { if (sf.al(s, c) == null) continue; val r = kitap.zemin(sf, s, c); if (r >= 0) { val q = kutu(s, c); p.color = zeminRenk(r); k.drawRect(q, p) } }
        p.color = t.cizgi; for (c in c0..c1) { val q = x(c + 1) - 1; k.drawRect(q, u, q + 1, a, p) }; for (s in s0..s1) { val q = yy(s + 1) - 1; k.drawRect(l, q, r, q + 1, p) }
        for (b in sf.birlesik) if (b.s1 <= s1 && b.s2 >= s0 && b.c1 <= c1 && b.c2 >= c0) { val q = kutu(b.s1, b.c1); p.color = kitap.zemin(sf, b.s1, b.c1).takeIf { it >= 0 }?.let { zeminRenk(it) } ?: t.yuzey; k.drawRect(q.left, q.top, q.right - 1, q.bottom - 1, p); hucre(k, b.s1, b.c1, q) }
        for (s in s0..s1) { var c = max(0, c0 - 6); while (c <= c1) { val h = sf.al(s, c); if (h != null && !h.bosMu && (c >= c0 || h.deger is Deger.Yazi) && sf.birlesik.none { it.icinde(s, c) }) hucre(k, s, c, kutu(s, c)); c++ } }
        for (s in s0..s1) for (c in c0..c1) { val h = sf.al(s, c) ?: continue; if (h.stil.kenar) { val q = kutu(s, c); p.style = Paint.Style.STROKE; p.strokeWidth = max(1f, yog); p.color = if (t.koyu) 0xFF8593A1.toInt() else 0xFF7C8996.toInt(); k.drawRect(q.left - 1, q.top - 1, q.right - 1, q.bottom - 1, p); p.style = Paint.Style.FILL } }
        for ((b, rn) in vurgular) if (b.s1 < satirSay && b.c1 < sutunSay) { val q = alanKutu(b); p.color = rn and 0x00FFFFFF or 0x22000000; k.drawRect(q, p); p.style = Paint.Style.STROKE; p.strokeWidth = 2 * yog; p.color = rn; k.drawRect(q, p); p.style = Paint.Style.FILL }
        val q = alanKutu(secim); if (!secim.tek) { p.color = t.vurgu and 0x00FFFFFF or 0x1E000000; k.drawRect(q, p) }; p.style = Paint.Style.STROKE; p.strokeWidth = 2 * yog; p.color = t.vurgu; k.drawRect(q.left, q.top, q.right - 1, q.bottom - 1, p); if (!secim.tek) { val z = kutu(as_, ac); p.strokeWidth = yog; k.drawRect(z.left + yog, z.top + yog, z.right - 2 * yog, z.bottom - 2 * yog, p) }; p.style = Paint.Style.FILL
        p.isAntiAlias = true; p.color = t.yuzey; k.drawCircle(q.right - 1, q.bottom - 1, 6.5f * yog, p); p.color = t.vurgu; k.drawCircle(q.right - 1, q.bottom - 1, 5 * yog, p); p.isAntiAlias = false; k.restore() }
    private fun alanKutu(b: Alan4): RectF { val c2 = min(b.c2, sutunSay - 1); val s2 = min(b.s2, satirSay - 1); return RectF(x(b.c1), yy(b.s1), x(c2) + solX[c2 + 1] - solX[c2], yy(s2) + ustY[s2 + 1] - ustY[s2]) }
    private fun zeminRenk(r: Int): Int { if (!t.koyu) return 0xFF000000.toInt() or r; val q = { x: Int -> (x * .32f + 14).toInt() }; return 0xFF000000.toInt() or (q(r shr 16 and 255) shl 16) or (q(r shr 8 and 255) shl 8) or q(r and 255) }
    private fun hucre(k: Canvas, s: Int, c: Int, q: RectF) { val h = sf.al(s, c) ?: return; if (h.bosMu) return; val v = kitap.deger(sf, s, c); val st = h.stil; var m = yaziOn.getOrPut(Sayfa.k(s, c)) { kitap.goster(v, st.bicim) }; if (m.isEmpty()) return; val ic = 6 * yog * olcek; y.textSize = st.punto * 1.25f * yog * olcek * olcY; y.typeface = if (st.kalin && st.italik) Typeface.create(DUZ, Typeface.BOLD_ITALIC) else if (st.kalin) Typeface.DEFAULT_BOLD else if (st.italik) Typeface.create(DUZ, Typeface.ITALIC) else DUZ; y.isUnderlineText = st.alti
        val eksi = v is Deger.Sayi && v.v < 0 && st.bicim.contains("#,##0"); y.color = if (v is Deger.Hata) t.tehlike else if (st.yaziRenk >= 0) yaziRenk(st.yaziRenk) else if (eksi) t.tehlike else t.yazi; val hz = if (st.hiza > 0) st.hiza else if (v is Deger.Sayi) 3 else if (v is Deger.Yazi) 1 else 2
        if (st.kaydir || m.contains('\n')) { y.textAlign = Paint.Align.LEFT; val l = StaticLayout.Builder.obtain(m, 0, m.length, y, max(10, (q.width() - 2 * ic).toInt())).setAlignment(if (hz == 2) Layout.Alignment.ALIGN_CENTER else if (hz == 3) Layout.Alignment.ALIGN_OPPOSITE else Layout.Alignment.ALIGN_NORMAL).setMaxLines(max(1, (q.height() / (y.textSize * 1.2f)).toInt())).setEllipsize(TextUtils.TruncateAt.END).build(); k.save(); k.clipRect(q); k.translate(q.left + ic, q.top + max(0f, (q.height() - l.height) / 2)); l.draw(k); k.restore(); return }
        var sol = q.left; var sag = q.right; val w = y.measureText(m); if (w > q.width() - 2 * ic) { if (v is Deger.Sayi) { if (st.bicim == com.bilgin.tablo.Bicim.GENEL && v.v != Math.rint(v.v)) { var n = 8; while (n >= 0 && y.measureText(m) > q.width() - 2 * ic) { m = com.bilgin.tablo.Bicim.kalip(v.v, "0." + "#".repeat(n)).trimEnd(','); n-- } }; if (y.measureText(m) > q.width() - ic) m = "#".repeat(max(1, ((q.width() - 2 * ic) / y.measureText("#")).toInt())) }
            else { var j = c + 1; if (hz != 3) while (sag - q.left < w + 2 * ic && j < sutunSay && sf.al(s, j)?.bosMu != false && sf.birlesik.none { it.icinde(s, j) }) { sag += solX[j + 1] - solX[j]; j++ } else { j = c - 1; while (q.right - sol < w + 2 * ic && j >= 0 && sf.al(s, j)?.bosMu != false) { sol -= solX[j + 1] - solX[j]; j-- } } } }
        k.save(); k.clipRect(sol, q.top, sag - 1, q.bottom); val by = q.centerY() - (y.ascent() + y.descent()) / 2; if (sag - q.right > 1 && st.zemin < 0) { p.color = t.yuzey; k.drawRect(q.right - 1, q.top + 1, min(sag, q.left + ic + w) - 1, q.bottom - 1, p) }; if (hz == 3) { y.textAlign = Paint.Align.RIGHT; k.drawText(m, q.right - ic, by, y) } else if (hz == 2) { y.textAlign = Paint.Align.CENTER; k.drawText(m, q.centerX(), by, y) } else { y.textAlign = Paint.Align.LEFT; k.drawText(m, q.left + ic, by, y) }; k.restore() }
    private fun yaziRenk(r: Int): Int { if (!t.koyu) return 0xFF000000.toInt() or r; val pr = (r shr 16 and 255) * .3 + (r shr 8 and 255) * .59 + (r and 255) * .11; return if (pr > 110) 0xFF000000.toInt() or r else 0xFF000000.toInt() or ((((r shr 16 and 255) + 510) / 3) shl 16) or ((((r shr 8 and 255) + 510) / 3) shl 8) or (((r and 255) + 510) / 3) }

    // ================================================================ seçim
    fun sec(s: Int, c: Int) { val b = sf.birlesik.firstOrNull { it.icinde(s, c) }; as_ = b?.s1 ?: s.coerceIn(0, 1048575); ac = b?.c1 ?: c.coerceIn(0, 499); secim = b ?: Alan4(as_, ac, as_, ac); if (secim.s2 + 20 > satirSay || secim.c2 + 3 > sutunSay) olcule(); goster(s, c); invalidate(); olay?.secildi() }
    fun uzat(s: Int, c: Int) { secim = Alan4(min(as_, s), min(ac, c), max(as_, s), max(ac, c)); if (secim.s2 + 20 > satirSay || secim.c2 + 3 > sutunSay) olcule(); goster(s, c); invalidate(); olay?.secildi() }
    fun secAlan(a: Alan4) { as_ = a.s1; ac = a.c1; secim = a; invalidate(); olay?.secildi() }
    /** Uzatılan köşe (klavyeyle Shift + ok). */
    val uc: Pair<Int, Int> get() = (if (secim.s1 < as_) secim.s1 else secim.s2) to (if (secim.c1 < ac) secim.c1 else secim.c2)
    fun goster(s: Int, c: Int) { if (width == 0 || s >= satirSay || c >= sutunSay) return; if (c >= sf.donukC) { val g = width - basE - donX; val a = solX[c] - donX; val b = min(solX[c + 1], solX[c] + g) - donX; if (a < kx) kx = a else if (b > kx + g) kx = b - g }; if (s >= sf.donukS) { val g = height - basB - donY; val a = ustY[s] - donY; val b = ustY[s + 1] - donY; if (a < ky) ky = a else if (b > ky + g) ky = b - g }; sinirla(); invalidate() }
    val gorunenSatir get() = max(1, ((height - basB) / (30 * yog * olcek)).toInt() - 1)

    // ================================================================ dokunma
    private var is_ = 0; private var bc = 0; private var bEn = 0f; private var bx = 0f; private var kay: Runnable? = null; private var sonX = 0f; private var sonY = 0f      // 1: seçimi uzat, 2: sütun eni, 3: formül aralığı, 4: fareyle seçim
    private val el = GestureDetector(c, object : GestureDetector.SimpleOnGestureListener() {
        override fun onDown(e: MotionEvent): Boolean { kydr.forceFinished(true); return true }
        override fun onScroll(a: MotionEvent?, b: MotionEvent, x: Float, y: Float): Boolean { kx += x; ky += y; sinirla(); invalidate(); return true }
        override fun onFling(a: MotionEvent?, b: MotionEvent, x: Float, y: Float): Boolean { kydr.fling(kx.toInt(), ky.toInt(), -x.toInt(), -y.toInt(), 0, max(0f, solX[sutunSay] - (width - basE)).toInt(), 0, max(0f, ustY[satirSay] - (height - basB)).toInt()); postInvalidateOnAnimation(); return true }
        override fun onSingleTapUp(e: MotionEvent): Boolean { val s = satirda(e.y); val c = sutunda(e.x); if (e.y < basB && e.x < basE) { val (a, b) = sf.sinir(); secAlan(Alan4(0, 0, max(0, a - 1), max(0, b - 1))) } else if (e.y < basB) { if (olay?.bas(-1, c) != true) secAlan(Alan4(0, c, max(sf.sinir().first - 1, 0).coerceAtLeast(99), c)) } else if (e.x < basE) secAlan(Alan4(s, 0, s, max(sf.sinir().second - 1, 0).coerceAtLeast(25))) else if (olay?.bas(s, c) == true) {} else if (secim.tek && as_ == s && ac == c || sf.birlesik.any { it == secim && it.icinde(s, c) }) olay?.duzenle() else sec(s, c); return true }
        override fun onLongPress(e: MotionEvent) { if (is_ != 0) return; val s = satirda(e.y); val c = sutunda(e.x); if (e.y < basB) { if (c !in secim.c1..secim.c2 || secim.s2 - secim.s1 < 90) secAlan(Alan4(0, c, max(sf.sinir().first - 1, 99), c)) } else if (e.x < basE) { if (s !in secim.s1..secim.s2 || secim.c2 - secim.c1 < 25) secAlan(Alan4(s, 0, s, max(sf.sinir().second - 1, 25))) } else if (!secim.icinde(s, c)) sec(s, c); olay?.menu(e.x, e.y) }
    })
    private val buyut = ScaleGestureDetector(c, object : ScaleGestureDetector.SimpleOnScaleGestureListener() { override fun onScale(d: ScaleGestureDetector): Boolean { val e = olcek; olcek = (olcek * d.scaleFactor).coerceIn(.5f, 2.5f); val o = olcek / e; if (o != 1f) { kx = (kx + d.focusX - basE) * o - (d.focusX - basE); ky = (ky + d.focusY - basB) * o - (d.focusY - basB); yaziOn.clear(); olcule(); sinirla(); invalidate() }; return true } }).apply { isQuickScaleEnabled = false }
    override fun computeScroll() { if (kydr.computeScrollOffset()) { kx = kydr.currX.toFloat(); ky = kydr.currY.toFloat(); sinirla(); postInvalidateOnAnimation() } }
    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(e: MotionEvent): Boolean { val fare = e.isFromSource(InputDevice.SOURCE_MOUSE); sonX = e.x; sonY = e.y
        when (e.actionMasked) {
            MotionEvent.ACTION_DOWN -> { if (!hasFocus()) requestFocus(); is_ = 0; val q = alanKutu(secim); val yk = 22 * yog
                if (fare && e.buttonState and MotionEvent.BUTTON_SECONDARY != 0) { val s = satirda(e.y); val c = sutunda(e.x); if (e.y > basB && e.x > basE && !secim.icinde(s, c)) sec(s, c); olay?.menu(e.x, e.y); return true }
                if (e.y < basB && e.x > basE) { for (c in sutunda(e.x).let { listOf(it, it - 1) }) if (c >= 0 && abs(x(c + 1) - e.x) < (if (fare) 6 else 14) * yog) { is_ = 2; bc = c; bx = e.x; bEn = sf.en[c] ?: Sayfa.EN; parent.requestDisallowInterceptTouchEvent(true); return true } }
                if (e.y > basB && e.x > basE && abs(e.x - q.right) < yk && abs(e.y - q.bottom) < yk && olay?.surukle(secim) != true && !(fare && abs(e.x - q.right) > 8 * yog)) { is_ = 1; return true }
                if (e.y > basB && e.x > basE) { val s = satirda(e.y); val c = sutunda(e.x); if (olay?.surukle(Alan4(s, c, s, c)) == true) { is_ = 3; bs3 = s; bc = c; return true }; if (fare) { if (e.metaState and android.view.KeyEvent.META_SHIFT_ON != 0) uzat(s, c) else { val ayni = secim.tek && as_ == s && ac == c && e.eventTime - sonBas < 400; sonBas = e.eventTime; if (ayni) { olay?.duzenle(); return true }; sec(s, c) }; is_ = 4; return true } } }
            MotionEvent.ACTION_MOVE -> when (is_) { 1, 4 -> { uzatKay(e.x, e.y); return true }; 2 -> { val en = (bEn + (e.x - bx) / (7 * yog * olcek)).coerceIn(2f, 80f); sf.en[bc] = en; olcule(); invalidate(); return true }; 3 -> { val s = satirda(e.y); val c = sutunda(e.x); olay?.surukle(Alan4(min(bs3, s), min(bc, c), max(bs3, s), max(bc, c))); return true } }
            MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> { kay?.let { removeCallbacks(it) }; kay = null; if (is_ == 2) { val en = sf.en[bc] ?: Sayfa.EN; val cift = abs(e.x - bx) < 3 * yog && e.eventTime - sonBas < 450; sonBas = e.eventTime; olay?.enDegisti(bc, if (cift) sigan(bc) else en) }; val i = is_; is_ = 0; if (i != 0) return true } }
        if (is_ != 0) return true; buyut.onTouchEvent(e); if (!buyut.isInProgress) el.onTouchEvent(e); return true }
    private var bs3 = 0; private var sonBas = 0L
    private fun uzatKay(px: Float, py: Float) { uzatSade(px, py); val kn = 28 * yog; val dx = if (px > width - kn) 1 else if (px < basE + donX + kn && kx > 0) -1 else 0; val dy = if (py > height - kn) 1 else if (py < basB + donY + kn && ky > 0) -1 else 0; kay?.let { removeCallbacks(it) }; kay = null; if (dx != 0 || dy != 0) { val r = object : Runnable { override fun run() { kx += dx * 14 * yog; ky += dy * 14 * yog; sinirla(); uzatSade(sonX, sonY); postDelayed(this, 30) } }; kay = r; postDelayed(r, 60) } }
    private fun uzatSade(px: Float, py: Float) { val s = satirda(py.coerceIn(basB + 1, height - 1f)); val c = sutunda(px.coerceIn(basE + 1, width - 1f)); secim = Alan4(min(as_, s), min(ac, c), max(as_, s), max(ac, c)); if (secim.s2 + 5 > satirSay) olcule(); invalidate(); olay?.secildi() }
    /** Sütundaki en uzun yazıya yeten en. */
    fun sigan(c: Int): Float { var w = 0f; for ((k, h) in sf.h) if (Sayfa.c(k) == c && !h.bosMu && sf.birlesik.none { it.icinde(Sayfa.s(k), c) }) { y.textSize = h.stil.punto * 1.25f; y.typeface = if (h.stil.kalin) Typeface.DEFAULT_BOLD else DUZ; w = max(w, y.measureText(kitap.goster(sf, Sayfa.s(k), c).lines().maxByOrNull { it.length } ?: "")) }; return if (w == 0f) Sayfa.EN else ((w + 14) / 7).coerceIn(4f, 60f) }
    override fun onGenericMotionEvent(e: MotionEvent): Boolean { if (e.actionMasked == MotionEvent.ACTION_SCROLL) { val v = e.getAxisValue(MotionEvent.AXIS_VSCROLL); val h = e.getAxisValue(MotionEvent.AXIS_HSCROLL); if (e.metaState and android.view.KeyEvent.META_CTRL_ON != 0) { olcek = (olcek * if (v > 0) 1.1f else .9f).coerceIn(.5f, 2.5f); tazele() } else { val yan = e.metaState and android.view.KeyEvent.META_SHIFT_ON != 0; ky -= (if (yan) 0f else v) * 70 * yog; kx += (if (yan) -v else h) * 70 * yog; sinirla(); invalidate() }; return true }; return super.onGenericMotionEvent(e) }
}
