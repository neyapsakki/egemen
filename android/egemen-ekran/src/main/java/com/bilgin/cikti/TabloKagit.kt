package com.bilgin.cikti

import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.graphics.Typeface
import android.graphics.pdf.PdfDocument
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import com.bilgin.tablo.Alan4
import com.bilgin.tablo.Bicim
import com.bilgin.tablo.Deger
import com.bilgin.tablo.Kitap
import com.bilgin.tablo.Sayfa
import java.io.OutputStream
import kotlin.math.max
import kotlin.math.min

/** Kâğıda basılabilen: not ya da tablo. Ölçüler nokta (1/72 inç). */
interface Basilir { val sayfaSayisi: Int; fun olcu(no: Int): Pair<Int, Int>; fun ciz(k: Canvas, no: Int); fun pdf(o: OutputStream, secili: (Int) -> Boolean = { true }) { val d = PdfDocument(); try { for (i in 0 until sayfaSayisi) if (secili(i)) { val (w, h) = olcu(i); val s = d.startPage(PdfDocument.PageInfo.Builder(w, h, i + 1).create()); ciz(s.canvas, i); d.finishPage(s) }; d.writeTo(o) } finally { d.close() } } }

/** Tablonun A4 çıktısı: sütunlar kâğıda sığdırılır, sabit başlık her sayfada yinelenir. [tek]: her sayfa tek kâğıda. */
class TabloKagit(private val kt: Kitap, private val ad: String, private val yan: Boolean?, private val cizgili: Boolean, private val adli: Boolean, private val tek: Boolean, private val baslikYazi: Typeface) : Basilir {
    private class Yer4(val sf: Sayfa, val s0: Int, val s1: Int, val o: Float, val solX: FloatArray, val yan: Boolean, val ilk: Boolean, val boy: FloatArray)
    private val l = ArrayList<Yer4>(); private val KENAR = 34f; private val ALT = 40f; private val y = TextPaint(Paint.ANTI_ALIAS_FLAG or Paint.SUBPIXEL_TEXT_FLAG); private val p = Paint(Paint.ANTI_ALIAS_FLAG); private val DUZ = Typeface.create("sans-serif", Typeface.NORMAL); private val KALIN = Typeface.create("sans-serif", Typeface.BOLD)
    /** Yazılar okunmayacak kadar küçüldü mü. */
    var kucuk = false; private set
    private fun ust(ilk: Boolean, sf: Sayfa) = if (ilk && adli) 30f else if (ilk && kt.sayfalar.count { it.sinir().first > 0 } > 1) 20f else 0f
    init { for (sf in kt.sayfalar) { var (sn, cn) = sf.sinir(); if (sn == 0) continue; for (b in sf.birlesik) if (sf.al(b.s1, b.c1)?.bosMu == false) { sn = max(sn, b.s2 + 1); cn = max(cn, b.c2 + 1) }
            val sx = FloatArray(cn + 1); for (c in 0 until cn) sx[c + 1] = sx[c] + (sf.en[c] ?: Sayfa.EN).let { if (it <= 0f) 0f else (it * 7 + 5) * .75f }; tasan(sf, sn, cn, sx); val by = FloatArray(sn) { satirBoy(sf, it, cn, sx) }; val yn = yan ?: sf.yatay; val w = if (yn) 842f else 595f; val h = if (yn) 595f else 842f
            var o = min(1f, (w - 2 * KENAR) / sx[cn]); val yer = { q: Float, ilk: Boolean -> (h - KENAR - ALT - ust(ilk, sf)) / q }; if (tek) o = min(o, (h - KENAR - ALT - ust(true, sf)) / by.sum()); if (o < .5f) kucuk = true
            val don = min(sf.donukS, sn); val donB = (0 until don).sumOf { by[it].toDouble() }.toFloat(); val tekrar = donB < yer(o, false) * .4f; var s = 0; var ilk = true; while (s < sn) { var kal = yer(o, ilk) + .5f; if (s >= don && tekrar && s > 0) kal -= donB; val bas = s; while (s < sn && (s == bas || by[s] <= kal)) { kal -= by[s]; s++ }
                val kes = sf.birlesik.firstOrNull { it.s1 < s && it.s2 >= s && it.s1 > bas }; if (kes != null && s < sn) s = kes.s1; l.add(Yer4(sf, bas, s - 1, o, sx, yn, ilk, by)); ilk = false } } }
    /** Son sütundan taşan yazı kâğıtta kesilmesin: kâğıtta yer varsa sütun genişler. */
    private fun tasan(sf: Sayfa, sn: Int, cn: Int, sx: FloatArray) { var son = sx[cn]; for (s in 0 until sn) for (c in cn - 1 downTo max(0, cn - 6)) { val h = sf.al(s, c) ?: continue; if (h.bosMu) continue; if (h.deger is Deger.Yazi && h.formul == null && !h.stil.kaydir && h.stil.hiza < 2 && sf.birlesik.none { it.icinde(s, c) }) { yazi(h.stil); son = max(son, sx[c] + y.measureText(kt.goster(sf, s, c)) + 9) }; break }; sx[cn] = min(son, max(sx[cn], if (yan ?: sf.yatay) 842f - 2 * KENAR else 595f - 2 * KENAR).coerceAtLeast(sx[cn] + 60f)).coerceAtLeast(sx[cn]) }
    private fun yazi(b: com.bilgin.tablo.Stil) { y.textSize = b.punto.toFloat(); y.typeface = if (b.kalin && b.italik) Typeface.create(DUZ, Typeface.BOLD_ITALIC) else if (b.kalin) KALIN else if (b.italik) Typeface.create(DUZ, Typeface.ITALIC) else DUZ; y.isUnderlineText = b.alti; y.textAlign = Paint.Align.LEFT }
    private fun satirBoy(sf: Sayfa, s: Int, cn: Int, sx: FloatArray): Float { sf.boy[s]?.let { return it }; var b = 17f; for (c in 0 until cn) { val h = sf.al(s, c) ?: continue; if (h.bosMu) continue; b = max(b, h.stil.punto * 1.4f + 3); if (h.stil.kaydir || (h.deger as? Deger.Yazi)?.v?.contains('\n') == true) { yazi(h.stil); val m = kt.goster(sf, s, c); b = max(b, StaticLayout.Builder.obtain(m, 0, m.length, y, max(10, (sx[c + 1] - sx[c] - 7).toInt())).build().height + 5f) } }; return b }
    override val sayfaSayisi get() = max(1, l.size)
    override fun olcu(no: Int) = if (l.getOrNull(no)?.yan == true) 842 to 595 else 595 to 842
    override fun ciz(k: Canvas, no: Int) { val z = l.getOrNull(no) ?: return; val (w, h) = olcu(no); val sf = z.sf; val u0 = KENAR + ust(z.ilk, sf)
        if (z.ilk) { val m = if (adli) ad + (if (kt.sayfalar.count { it.sinir().first > 0 } > 1) "  ·  " + sf.ad else "") else sf.ad; if (u0 > KENAR) { y.typeface = baslikYazi; y.textSize = if (adli) 17f else 12f; y.color = 0xFF1B2530.toInt(); y.textAlign = Paint.Align.LEFT; y.isUnderlineText = false; k.drawText(m, KENAR, KENAR + 12f, y) } }
        if (l.size > 1) { y.typeface = DUZ; y.textSize = 9f; y.color = 0xFF5F6B78.toInt(); y.textAlign = Paint.Align.CENTER; y.isUnderlineText = false; k.drawText("${no + 1} / ${l.size}", w / 2f, h - 20f, y) }
        k.save(); k.translate(KENAR, u0); k.scale(z.o, z.o); var ust = 0f; val don = min(sf.donukS, z.boy.size); val donB = (0 until don).sumOf { z.boy[it].toDouble() }.toFloat(); if (z.s0 >= don && z.s0 > 0 && don > 0 && donB < (h - KENAR - ALT) / z.o * .4f) ust = dilim(k, z, 0, don - 1, 0f); dilim(k, z, z.s0, z.s1, ust); k.restore() }
    private fun dilim(k: Canvas, z: Yer4, a: Int, b: Int, ust: Float): Float { val sf = z.sf; val cn = z.solX.size - 1; val yy = FloatArray(b - a + 2); yy[0] = ust; for (i in a..b) yy[i - a + 1] = yy[i - a] + z.boy[i]; val W = z.solX[cn]
        fun kutu(s: Int, c: Int): RectF { val q = sf.birlesik.firstOrNull { it.icinde(s, c) } ?: Alan4(s, c, s, c); return RectF(z.solX[min(q.c1, cn)], yy[max(0, q.s1 - a)], z.solX[min(q.c2 + 1, cn)], yy[min(q.s2 + 1 - a, b - a + 1)]) }
        p.style = Paint.Style.FILL; for (s in a..b) for (c in 0 until cn) { val r = if (sf.al(s, c) == null) -1 else kt.zemin(sf, s, c); if (r >= 0) { p.color = 0xFF000000.toInt() or r; k.drawRect(kutu(s, c), p) } }
        if (cizgili) { p.color = 0xFFC3CDD6.toInt(); p.strokeWidth = .6f; for (s in a..b + 1) k.drawLine(0f, yy[s - a], W, yy[s - a], p); for (c in 0..cn) k.drawLine(z.solX[c], yy[0], z.solX[c], yy[b - a + 1], p); for (q in sf.birlesik) if (q.s1 in a..b && q.c1 < cn) { val r = kutu(q.s1, q.c1); val zr = kt.zemin(sf, q.s1, q.c1); p.color = if (zr >= 0) 0xFF000000.toInt() or zr else -1; k.drawRect(r.left + .4f, r.top + .4f, r.right - .4f, r.bottom - .4f, p) } }
        for (s in a..b) for (c in 0 until cn) { val x = sf.al(s, c) ?: continue; val bir = sf.birlesik.firstOrNull { it.icinde(s, c) }; if (bir != null && (bir.s1 != s || bir.c1 != c)) continue; if (!x.bosMu) hucre(k, sf, s, c, kutu(s, c), z.solX, cn) }
        p.style = Paint.Style.STROKE; p.strokeWidth = .8f; p.color = 0xFF4A5662.toInt(); for (s in a..b) for (c in 0 until cn) if (sf.al(s, c)?.stil?.kenar == true) k.drawRect(kutu(s, c), p); p.style = Paint.Style.FILL; return yy[b - a + 1] }
    private fun hucre(k: Canvas, sf: Sayfa, s: Int, c: Int, q: RectF, sx: FloatArray, cn: Int) { val x = sf.al(s, c)!!; val v = kt.deger(sf, s, c); var m = kt.goster(v, x.stil.bicim); if (m.isEmpty()) return; val st = x.stil; yazi(st); y.color = if (st.yaziRenk >= 0) 0xFF000000.toInt() or st.yaziRenk else if (v is Deger.Sayi && v.v < 0 && st.bicim.contains("#,##0")) 0xFFB3261E.toInt() else 0xFF1B2530.toInt(); val ic = 3.5f; val hz = if (st.hiza > 0) st.hiza else if (v is Deger.Sayi) 3 else if (v is Deger.Yazi) 1 else 2
        if (st.kaydir || m.contains('\n')) { val g = StaticLayout.Builder.obtain(m, 0, m.length, y, max(8, (q.width() - 2 * ic).toInt())).setAlignment(if (hz == 2) Layout.Alignment.ALIGN_CENTER else if (hz == 3) Layout.Alignment.ALIGN_OPPOSITE else Layout.Alignment.ALIGN_NORMAL).build(); k.save(); k.clipRect(q); k.translate(q.left + ic, q.top + max(0f, (q.height() - g.height) / 2)); g.draw(k); k.restore(); return }
        var sol = q.left; var sag = q.right; val w = y.measureText(m); if (w > q.width() - 2 * ic) { if (v is Deger.Sayi) { if (st.bicim == Bicim.GENEL && v.v != Math.rint(v.v)) { var n = 8; while (n >= 0 && y.measureText(m) > q.width() - 2 * ic) { m = Bicim.kalip(v.v, "0." + "#".repeat(n)).trimEnd(','); n-- } }; val g = y.measureText(m); if (g > q.width() - 2) y.textSize *= max(.6f, (q.width() - 2) / g) } else if (hz != 3) { var j = c + 1; while (sag - q.left < w + 2 * ic && j < cn && sf.al(s, j)?.bosMu != false && sf.birlesik.none { it.icinde(s, j) }) { sag = sx[j + 1]; j++ } } else { var j = c - 1; while (q.right - sol < w + 2 * ic && j >= 0 && sf.al(s, j)?.bosMu != false) { sol = sx[j]; j-- } } }
        k.save(); k.clipRect(sol, q.top, sag, q.bottom); val t = q.centerY() - (y.ascent() + y.descent()) / 2; if (sag > q.right + 1 && cizgili && st.zemin < 0) { p.color = -1; k.drawRect(q.right - .5f, q.top + .5f, min(sag, q.left + ic + w + 1), q.bottom - .5f, p) }; when (hz) { 3 -> { y.textAlign = Paint.Align.RIGHT; k.drawText(m, q.right - ic, t, y) }; 2 -> { y.textAlign = Paint.Align.CENTER; k.drawText(m, q.centerX(), t, y) }; else -> k.drawText(m, q.left + ic, t, y) }; k.restore() }
}
