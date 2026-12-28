package com.bilgin.egemen.ekran

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.view.View
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import com.bilgin.cikti.Belge
import com.bilgin.cikti.TabloKagit
import com.bilgin.tablo.Kitap
import com.bilgin.tablo.Xlsx
import java.io.File
import java.io.FileOutputStream

/** Tablonun çıktısı: Excel dosyası, A4 PDF, yazıcı. Açık tabloya dokunmaz, kopyasıyla çalışır. */
object TabloCikti {
    private const val XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    fun ac(e: EvActivity, ad: String, kitap: Kitap) { val t = e.t; if (kitap.sayfalar.all { it.sinir().first == 0 }) { e.bilgi("Tablo boş; önce bir şey yazın."); return }; val k = Kitap.coz(kitap.json()); val p = e.getSharedPreferences("cikti", Context.MODE_PRIVATE); var tur = p.getInt("ttur", 0); var yan: Boolean? = null; var cizgi = p.getBoolean("tcizgi", true); var adli = p.getBoolean("tad", true); var tek = false; var sira = 0; var hazir = false; var adet = 0
        val kagit = { if (!hazir) { k.hepsiniHesapla(); hazir = true }; TabloKagit(k, ad, yan, cizgi, adli, tek, t.baslikYazi) }; val on = LinearLayout(e).apply { orientation = LinearLayout.HORIZONTAL; setPadding(t.dp(22), t.dp(4), t.dp(12), t.dp(10)); clipToPadding = false }; val alt = t.sutun().apply { setPadding(t.dp(22), 0, t.dp(22), 0) }; val bilgi = t.metin("", 13f, t.soluk).apply { setPadding(t.dp(22), 0, t.dp(22), t.dp(14)); setLineSpacing(0f, 1.2f) }
        fun yap(sonra: (File) -> Unit) { val tt = tur; TabloEkrani.HV.execute { val f = try { val d = File(e.cacheDir, "cikti").apply { mkdirs() }; val g = File(d, Belge.dosyaAdi(ad) + listOf(".xlsx", ".pdf", ".csv")[tt]); FileOutputStream(g).use { o -> when (tt) { 0 -> Xlsx.yaz(k, o); 1 -> kagit().pdf(o); else -> { if (!hazir) { k.hepsiniHesapla(); hazir = true }; o.write(csv(k).toByteArray()) } } }; g } catch (x: Throwable) { null }; e.ana.post { if (e.isFinishing) return@post; if (f == null || f.length() == 0L) e.bilgi("Dosya yapılamadı. Telefonda yer kalmamış olabilir.") else sonra(f) } } }
        val mime = { listOf(XLSX, "application/pdf", "text/csv")[tur] }
        fun onizle() { val no = ++sira; TabloEkrani.HV.execute { val l = ArrayList<Bitmap>(); var n = 0; var kucuk = false; try { val g = kagit(); n = g.sayfaSayisi; kucuk = g.kucuk; for (i in 0 until minOf(n, 10)) { val (w, h) = g.olcu(i); val m = Bitmap.createBitmap((w * 1.6f).toInt(), (h * 1.6f).toInt(), Bitmap.Config.RGB_565); val c = Canvas(m); c.drawColor(-1); c.scale(1.6f, 1.6f); g.ciz(c, i); l.add(m) } } catch (_: Throwable) {}
                e.ana.post { if (no != sira || e.isFinishing) return@post; adet = n; on.removeAllViews(); for (m in l) { val yb = t.dp(if (m.width > m.height) 200 else 268); on.addView(ImageView(e).apply { setImageBitmap(m); scaleType = ImageView.ScaleType.FIT_XY; background = t.kutu(-1, 2, t.cizgi); setPadding(1, 1, 1, 1); elevation = t.dp(2).toFloat(); contentDescription = "Kâğıt önizlemesi" }, LinearLayout.LayoutParams(yb * m.width / m.height, yb).apply { rightMargin = t.dp(12) }) }
                    bilgi.text = when (tur) { 0 -> "Excel'de formülleriyle açılır, orada da değiştirilebilir."; 1 -> "A4, $n sayfa" + if (kucuk) ". Yazılar küçük kaldı; kâğıdı yan çevirmeyi deneyin." else ""; else -> "Yalnız sayılar ve yazılar; formül ve renk gitmez." } } } }
        lateinit var ciz: () -> Unit
        ciz = { alt.removeAllViews(); alt.addView(Sarmal(e, t.dp(8)).apply { listOf("Excel", "PDF", "CSV").forEachIndexed { i, m -> addView(t.cip(m, tur == i) { tur = i; p.edit().putInt("ttur", i).apply(); ciz(); onizle() }) } }); val yn = yan ?: k.sayfalar[0].yatay
            if (tur != 2) { alt.addView(t.metin("Kâğıt", 13f, t.soluk).apply { setPadding(0, t.dp(16), 0, t.dp(8)) }); alt.addView(Sarmal(e, t.dp(8)).apply { addView(t.cip("Dik", !yn) { yan = false; ciz(); onizle() }); addView(t.cip("Yan", yn) { yan = true; ciz(); onizle() }); addView(t.cip("Çizgiler", cizgi) { cizgi = !cizgi; p.edit().putBoolean("tcizgi", cizgi).apply(); ciz(); onizle() }); addView(t.cip("Tablo adı", adli) { adli = !adli; p.edit().putBoolean("tad", adli).apply(); ciz(); onizle() }); addView(t.cip("Tek sayfaya sığdır", tek) { tek = !tek; ciz(); onizle() }) }) }
            alt.addView(t.satir().apply { if (tur != 2) addView(CiktiSayfasi.genis(t, "Yazdır", R.drawable.eg_yazici) { val g = kagit(); e.sayfaKapat(); CiktiSayfasi.yazdir(e, g, Belge.dosyaAdi(ad)) }, LinearLayout.LayoutParams(0, t.dp(52), 1f).apply { rightMargin = t.dp(10) }); addView(CiktiSayfasi.genis(t, "Paylaş", R.drawable.eg_paylas) { val m = mime(); yap { f -> e.sayfaKapat(); CiktiSayfasi.paylas(e, f, m) } }, LinearLayout.LayoutParams(0, t.dp(52), 1f)) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(20) })
            Paylasim.sira(e, mime()) { f -> yap(f) }?.let { alt.addView(it) }
            alt.addView(t.dugme("Telefona kaydet") { val m = mime(); yap { f -> val u = CiktiSayfasi.kaydet(e, f, m); e.sayfaKapat(); if (u == null) e.bilgi("Kaydedilemedi.") else e.bilgi("Kaydedildi: İndirilenler / Egemen", "Aç", 7000) { CiktiSayfasi.goster(e, u, m) } } }, LinearLayout.LayoutParams(-1, t.dp(48)).apply { topMargin = t.dp(10) }) }
        val s = t.sutun().apply { setPadding(0, t.dp(20), 0, t.dp(20)) }; s.addView(t.metin("Çıktı al", 21f, tip = t.baslikYazi).apply { setPadding(t.dp(22), 0, t.dp(22), t.dp(12)) }); s.addView(HorizontalScrollView(e).apply { isHorizontalScrollBarEnabled = false; clipToPadding = false; addView(on); minimumHeight = t.dp(210) }); s.addView(bilgi); s.addView(alt); ciz(); onizle(); e.sayfaAc(s) { sira++ } }
    /** Noktalı virgülle ayrılmış; Türkçe Excel'de doğrudan sütunlara ayrılır. */
    fun csv(k: Kitap): String { val sf = k.sayfalar[0]; val (sn, cn) = sf.sinir(); val s = StringBuilder("\uFEFF"); for (r in 0 until sn) { for (c in 0 until cn) { if (c > 0) s.append(';'); val m = k.goster(sf, r, c); s.append(if (m.any { it == ';' || it == '"' || it == '\n' }) "\"" + m.replace("\"", "\"\"") + "\"" else m) }; s.append("\r\n") }; return s.toString() }
}
