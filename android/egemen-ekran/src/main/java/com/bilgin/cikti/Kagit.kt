package com.bilgin.cikti

import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.graphics.Typeface
import android.graphics.pdf.PdfDocument
import android.os.Build
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import java.io.OutputStream

/** A4 kâğıt: ekrandaki önizleme, yazıcı ve PDF aynı yerleşimi kullanır; ekranda görülen neyse kâğıtta o çıkar. Ölçüler nokta (1/72 inç). */
class Kagit(private val b: Belge, private val baslikYazi: Typeface, private val punto: Float = 11.5f, private val tarih: Boolean = true, private val sayfaNo: Boolean = true, private val KENAR: Int = 57) {
    companion object { const val EN = 595; const val BOY = 842
        /** Birkaç satır taşan belge: yazı ve kenar azar azar küçülür, okunur sınırın altına inmez. Sığmıyorsa null. */
        fun sigdir(b: Belge, baslikYazi: Typeface, punto: Float, tarih: Boolean): Kagit? { for (i in 0..12) { val p = punto - i * .25f; if (p < 9f) break; val k = Kagit(b, baslikYazi, p, tarih, false, maxOf(40, 57 - i * 2)); if (k.sayfaSayisi == 1) return k }; return null } }
    private val ALT = KENAR + 3
    private val en = EN - 2 * KENAR; private val sinir = BOY - ALT
    private class Parca(val y: Float, val ciz: (Canvas, Float) -> Unit)
    private val sayfalar = ArrayList<ArrayList<Parca>>(); private var y = 0f
    /** Yeni sayfanın başladığı yerler: (kaçıncı blok, o bloğun kaçıncı harfi). */
    val sayfaBasi = ArrayList<Pair<Int, Int>>(); private var blokNo = -1
    val sayfaSayisi get() = sayfalar.size
    private fun boya(p: Float, renk: Int, t: Typeface? = null) = TextPaint(Paint.ANTI_ALIAS_FLAG or Paint.SUBPIXEL_TEXT_FLAG).apply { textSize = p; color = renk; typeface = t ?: Typeface.create("sans-serif", Typeface.NORMAL) }
    private fun yerlesim(m: String, p: TextPaint, w: Int, aralik: Float) = StaticLayout.Builder.obtain(m, 0, m.length, p, w).setLineSpacing(0f, aralik).setIncludePad(false).setBreakStrategy(Layout.BREAK_STRATEGY_HIGH_QUALITY).setHyphenationFrequency(Layout.HYPHENATION_FREQUENCY_NONE).build()
    private fun yeni() { sayfalar.add(ArrayList()); y = KENAR.toFloat() }
    /** Yazıyı satır satır koyar; sayfa bitince sonrakine geçer. Tek satır yalnız kalmaz. */
    private fun yazi(m: String, p: TextPaint, sol: Int = 0, aralik: Float = 1.35f, once: Float = 0f, sonra: Float = 0f, birlikte: Float = 0f, isaret: ((Canvas, Float, Float) -> Unit)? = null) {
        if (y > KENAR) y += once; val l = yerlesim(m, p, en - sol, aralik); var i = 0
        while (i < l.lineCount) { val bas = l.getLineTop(i).toFloat(); var j = i; while (j < l.lineCount && y + l.getLineBottom(j) - bas <= sinir) j++
            val kalan = l.lineCount - j; if (kalan == 1 && j - i > 2) j--      // sonraki sayfaya tek satır düşmesin
            if (j == i || i == 0 && j < l.lineCount && l.lineCount <= 3 && y > KENAR + 1 || i == 0 && j < l.lineCount && j - i == 1 && y > KENAR + 1 || i == 0 && birlikte > 0 && y > KENAR + 1 && y + l.height + birlikte > sinir) { if (y <= KENAR + 1 && j == i) j = i + 1 else { yeni(); if (blokNo >= 0) sayfaBasi.add(blokNo to l.getLineStart(i)); continue } }
            val a = i; val s = j; val yy = y; val ilk = i == 0; val tam = s >= l.lineCount; val son = l.getLineBottom(s - 1).toFloat()
            sayfalar.last().add(Parca(yy) { k, _ -> k.save(); k.translate((KENAR + sol).toFloat(), yy - bas); k.clipRect(-sol.toFloat() - 4, if (ilk) bas - 6 else bas, (en - sol).toFloat() + 8, if (tam) son + 6 else son); l.draw(k); k.restore(); if (ilk && isaret != null) isaret(k, KENAR.toFloat(), yy + l.getLineBaseline(0)) })
            y += son - bas; i = j; if (i < l.lineCount) { yeni(); if (blokNo >= 0) sayfaBasi.add(blokNo to l.getLineStart(i)) } }
        y += sonra }
    init { yeni(); val SIYAH = 0xFF1B2530.toInt(); val GRI = 0xFF5F6B78.toInt(); val MAVI = 0xFF1668B0.toInt(); val govde = boya(punto, SIYAH); val gb = TextPaint(govde).apply { color = GRI; isStrikeThruText = true }; val kucuk = boya(punto - 1.8f, GRI)
        yazi(b.baslik, boya(punto + 10.5f, SIYAH, baslikYazi), aralik = 1.08f); if (tarih && b.tarih.isNotEmpty()) yazi(b.tarih, kucuk, once = 5f); y += 14f
        var onceki = ""; for ((no, x) in b.bloklar.withIndex()) { blokNo = no; val ara = if (x.tur == onceki && x.tur != "p") 5.5f else 9f
            when (x.tur) { "h" -> if (x.metin.isNotBlank()) yazi(x.metin, boya(punto + 3.5f, MAVI, baslikYazi), aralik = 1.1f, once = 12f, sonra = 1f, birlikte = punto * 2.6f)
                "a" -> yazi(x.metin, boya(punto + 1f, SIYAH, Typeface.create("sans-serif-medium", Typeface.BOLD)), aralik = 1.15f, once = 10f, birlikte = punto * 2.6f)
                "li" -> yazi(x.metin, govde, 17, once = ara) { k, sol, t -> k.drawCircle(sol + 6f, t - punto * .32f, 1.9f, Paint(Paint.ANTI_ALIAS_FLAG).apply { color = MAVI }) }
                "todo" -> yazi(x.metin, if (x.tamam) gb else govde, 20, once = ara) { k, sol, t -> kutu(k, sol + 1f, t - punto * .82f, punto * .98f, x.tamam, MAVI, GRI) }
                "resim" -> resim(x); "kaynak" -> yazi(x.metin, kucuk, once = 6f); else -> if (x.metin.isBlank()) y += punto * .8f else yazi(x.metin, govde, once = ara) }
            onceki = x.tur } }
    private fun kutu(k: Canvas, x: Float, y: Float, d: Float, dolu: Boolean, renk: Int, cizgi: Int) { val p = Paint(Paint.ANTI_ALIAS_FLAG); val r = RectF(x, y, x + d, y + d); if (dolu) { p.color = renk; k.drawRoundRect(r, 2.4f, 2.4f, p); p.style = Paint.Style.STROKE; p.strokeWidth = 1.4f; p.color = -1; p.strokeCap = Paint.Cap.ROUND; k.drawPath(Path().apply { moveTo(x + d * .25f, y + d * .53f); lineTo(x + d * .43f, y + d * .7f); lineTo(x + d * .76f, y + d * .32f) }, p) } else { p.style = Paint.Style.STROKE; p.strokeWidth = .9f; p.color = cizgi; k.drawRoundRect(r, 2.4f, 2.4f, p) } }
    private fun resim(x: Blok) { val o = minOf(1f, en / maxOf(1f, x.en * .5f), 560f / maxOf(1f, x.boy * .5f)); val w = x.en * .5f * o; val h = x.boy * .5f * o; if (y > KENAR + 1) y += 8f; if (y + h > sinir && y > KENAR + 1) { yeni(); sayfaBasi.add(blokNo to 0) }; val yy = y; sayfalar.last().add(Parca(yy) { k, _ -> try { val bm = BitmapFactory.decodeFile(x.resim!!.path); if (bm != null) k.drawBitmap(bm, null, RectF(KENAR.toFloat(), yy, KENAR + w, yy + h), Paint(Paint.FILTER_BITMAP_FLAG)) } catch (_: Throwable) {} }); y += h + 8f }
    /** Sayfayı noktalarla çizer (önizlemede tuval önceden büyütülür). */
    fun ciz(k: Canvas, no: Int) { for (p in sayfalar[no]) p.ciz(k, 0f); if (sayfaNo && sayfalar.size > 1) { val p = boya(9.5f, 0xFF5F6B78.toInt()).apply { textAlign = Paint.Align.CENTER }; k.drawText("${no + 1} / ${sayfalar.size}", EN / 2f, BOY - 30f, p) } }
    fun pdf(o: OutputStream, secili: (Int) -> Boolean = { true }) { val d = PdfDocument(); try { for (i in sayfalar.indices) if (secili(i)) { val s = d.startPage(PdfDocument.PageInfo.Builder(EN, BOY, i + 1).create()); ciz(s.canvas, i); d.finishPage(s) }; d.writeTo(o) } finally { d.close() } }
}
