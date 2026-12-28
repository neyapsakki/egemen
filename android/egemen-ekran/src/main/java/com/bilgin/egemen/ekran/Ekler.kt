package com.bilgin.egemen.ekran

import android.app.Activity
import android.app.Dialog
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Matrix
import android.media.ExifInterface
import android.net.Uri
import android.os.Build
import android.provider.MediaStore
import android.view.Gravity
import android.view.MotionEvent
import android.view.ScaleGestureDetector
import android.view.View
import android.view.WindowInsets
import android.widget.FrameLayout
import android.widget.LinearLayout
import com.bilgin.defter.Defter
import com.bilgin.defter.Esitleme
import com.bilgin.defter.Satir
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.documentscanner.GmsDocumentScannerOptions
import com.google.mlkit.vision.documentscanner.GmsDocumentScanning
import com.google.mlkit.vision.documentscanner.GmsDocumentScanningResult
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import java.io.File
import java.util.concurrent.Executors

/** Nota fotoğraf, taranmış belge ya da galeriden resim ekleme. Resim telefonda durur; Wi-Fi varken Depo'ya da gider. */
object Ekler {
    private const val CEK = 62; private const val SEC = 63; private const val TARA = 64; private val hv = Executors.newSingleThreadExecutor()
    private fun p(c: Context) = c.getSharedPreferences("ekler", Context.MODE_PRIVATE)
    fun dosya(c: Context, k: String, uz: String = "jpg") = File(File(c.filesDir, "ekler").apply { mkdirs() }, k.replace(Regex("[^A-Za-z0-9-]"), "_") + "." + uz)
    /** Satırın telefondaki dosyası (resim ya da PDF). */
    fun dosya(c: Context, s: Satir) = dosya(c, s.k, if (s.mime == "application/pdf") "pdf" else "jpg")
    private fun cekim(c: Context) = File(File(c.cacheDir, "cikti").apply { mkdirs() }, "cekim.jpg")
    /** Satırın resmi: telefondaysa hemen, değilse Depo'dan bir kez iner. */
    fun resim(c: Context, s: Satir, sonra: (File?) -> Unit) { val f = dosya(c, s.k); if (f.length() > 0) sonra(f) else if (s.id > 0) Esitleme.resim(c, s.id, sonra) else sonra(null) }

    fun ac(e: EvActivity, not: String) { val t = e.t; val s = t.sutun().apply { setPadding(t.dp(10), t.dp(18), t.dp(10), t.dp(18)) }; s.addView(t.metin("Nota ekle", 21f, tip = t.baslikYazi).apply { setPadding(t.dp(14), 0, t.dp(14), t.dp(8)) }); p(e).edit().putString("not", not).commit()
        fun ek(r: Int, m: String, ac: String, f: () -> Unit) = s.addView(t.satir().apply { background = t.basilir(0, 14); setPadding(t.dp(4), t.dp(6), t.dp(14), t.dp(6)); minimumHeight = t.dp(60); isHapticFeedbackEnabled = false; contentDescription = m; addView(t.simge(r, t.vurgu, boy = 46, ic = 11)); addView(t.sutun().apply { addView(t.metin(m, 16f)); addView(t.metin(ac, 13f, t.soluk).apply { setPadding(0, t.dp(4), 0, 0) }) }, LinearLayout.LayoutParams(0, -2, 1f)); setOnClickListener { e.sayfaKapat(); f() } })
        ek(R.drawable.eg_tara, "Belge ya da fiş tara", "Kenarları bulur, düzeltir; birkaç sayfa olur") { tara(e) }; ek(R.drawable.eg_foto, "Fotoğraf çek", "Kamera açılır") { cek(e) }; ek(R.drawable.eg_resim, "Galeriden seç", "Birden çok resim seçilebilir") { sec(e) }; e.sayfaAc(s) }
    /** 1.0.39 — Not açmadan kâğıt tarama: sayfalar yeni nota konur, istenirse hemen PDF gönderilir ya da yazısı alınır. */
    fun kagit(e: EvActivity) { p(e).edit().putString("not", KAGIT).commit(); tara(e) }
    private const val KAGIT = "+kagit"
    private fun kagitSonra(e: EvActivity, not: String, s: List<Satir>) { val t = e.t; val k = t.sutun().apply { setPadding(t.dp(10), t.dp(18), t.dp(10), t.dp(18)) }; k.addView(t.metin(if (s.size == 1) "Kâğıt tarandı" else "${s.size} sayfa tarandı", 21f, tip = t.baslikYazi).apply { setPadding(t.dp(14), 0, t.dp(14), t.dp(12)) }); val f = s.map { dosya(e, it) }
        fun d(m: String, on: Boolean, r: Int, f: () -> Unit) = k.addView(t.dugme(m, on, simge = r) { e.sayfaKapat(); f() }, LinearLayout.LayoutParams(-1, -2).apply { setMargins(t.dp(14), 0, t.dp(14), t.dp(10)) })
        d("PDF olarak gönder", true, R.drawable.eg_paylas) { e.bilgi("PDF hazırlanıyor…", ms = 15000); hv.execute { val g = File(File(e.cacheDir, "cikti").apply { mkdirs() }, "Belge " + java.text.SimpleDateFormat("dd-MM-yyyy HH-mm", java.util.Locale.ROOT).format(java.util.Date()) + ".pdf"); val oldu = try { pdf(f, g); true } catch (_: Throwable) { false }; e.ana.post { if (!e.isFinishing) if (oldu) { e.bilgi("Hazır.", ms = 800); CiktiSayfasi.paylas(e, g, "application/pdf") } else e.bilgi("PDF yapılamadı.") } } }
        d("Yazısını al", false, R.drawable.eg_tara) { yaziAl(e, not, f.size) { i -> BitmapFactory.decodeFile(f[i].path) } }; d("Notta dursun", false, R.drawable.eg_not) { e.notAc(not) }; e.sayfaAc(k) }
    /** Her resim bir A4 sayfası; yan duran resmin sayfası da yan olur. */
    fun pdf(l: List<File>, h: File) { val d = android.graphics.pdf.PdfDocument(); try { for ((i, f) in l.withIndex()) { val b = BitmapFactory.decodeFile(f.path) ?: continue; val yan = b.width > b.height; val g = if (yan) 842 else 595; val y = if (yan) 595 else 842; val s = d.startPage(android.graphics.pdf.PdfDocument.PageInfo.Builder(g, y, i + 1).create()); val q = minOf(g / b.width.toFloat(), y / b.height.toFloat()); val en = b.width * q; val bo = b.height * q
            s.canvas.drawColor(-1); s.canvas.drawBitmap(b, null, android.graphics.RectF((g - en) / 2, (y - bo) / 2, (g + en) / 2, (y + bo) / 2), android.graphics.Paint(android.graphics.Paint.FILTER_BITMAP_FLAG)); d.finishPage(s); b.recycle() }; h.outputStream().use { d.writeTo(it) } } finally { d.close() } }
    private fun dene(e: EvActivity, i: Intent, no: Int, hata: String) { try { @Suppress("DEPRECATION") e.startActivityForResult(i, no) } catch (_: Exception) { e.bilgi(hata) } }
    private fun cek(e: EvActivity) { val f = cekim(e); f.delete(); f.createNewFile(); val u = CiktiSayfasi.adres(e, f); dene(e, Intent(MediaStore.ACTION_IMAGE_CAPTURE).putExtra(MediaStore.EXTRA_OUTPUT, u).addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION or Intent.FLAG_GRANT_READ_URI_PERMISSION).apply { clipData = android.content.ClipData.newRawUri("", u) }, CEK, "Kamera açılamadı.") }
    private fun sec(e: EvActivity) = dene(e, if (Build.VERSION.SDK_INT >= 33) Intent(MediaStore.ACTION_PICK_IMAGES).setType("image/*").putExtra(MediaStore.EXTRA_PICK_IMAGES_MAX, 20) else Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*").putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true), SEC, "Galeri açılamadı.")
    /** Google'ın telefondaki belge tarayıcısı; ilk seferinde bir kez iner. Yoksa kamera açılır. */
    private fun tara(e: EvActivity) { val o = GmsDocumentScannerOptions.Builder().setGalleryImportAllowed(true).setPageLimit(20).setResultFormats(GmsDocumentScannerOptions.RESULT_FORMAT_JPEG).setScannerMode(GmsDocumentScannerOptions.SCANNER_MODE_FULL).build()
        try { GmsDocumentScanning.getClient(o).getStartScanIntent(e).addOnSuccessListener { try { @Suppress("DEPRECATION") e.startIntentSenderForResult(it, TARA, null, 0, 0, 0) } catch (_: Exception) { cek(e) } }.addOnFailureListener { e.bilgi("Tarayıcı bu telefonda hazır değil; kamera açılıyor.", ms = 3000); cek(e) } } catch (_: Throwable) { cek(e) } }

    /** Seçilen / çekilen resimler küçültülüp notun sonuna eklenir. */
    fun geldi(e: EvActivity, no: Int, sonuc: Int, i: Intent?): Boolean { if (no !in CEK..TARA) return false; val not0 = p(e).getString("not", null) ?: return true; if (sonuc != Activity.RESULT_OK) return true; val not = if (not0 != KAGIT) not0 else Defter.al(e).yeni("Belge, " + java.text.SimpleDateFormat("d MMMM HH:mm", java.util.Locale("tr")).format(java.util.Date())).k
        val l = when (no) { CEK -> listOf(Uri.fromFile(cekim(e))); TARA -> GmsDocumentScanningResult.fromActivityResultIntent(i)?.pages?.map { it.imageUri } ?: emptyList(); else -> i?.clipData?.let { c -> (0 until c.itemCount).map { c.getItemAt(it).uri } } ?: listOfNotNull(i?.data) }; if (l.isEmpty()) return true; ekle(e, not, l, if (no == TARA) "Belge" else "Fotoğraf", if (not0 == KAGIT) { s -> kagitSonra(e, not, s) } else null); return true }
    fun ekle(e: EvActivity, not: String, l: List<Uri>, ad: String, sonra: ((List<Satir>) -> Unit)? = null) { e.bilgi(if (l.size == 1) "Ekleniyor…" else "${l.size} resim ekleniyor…", ms = 15000); val d = Defter.al(e)
        hv.execute { val s = ArrayList<Satir>(); for ((n, u) in l.withIndex()) try { val k = Defter.kimlik(); val f = dosya(e, k); if (kucult(e, u, f)) s.add(Satir(k, 0, "dosya", dosyaAd = ad + (if (l.size > 1) " ${n + 1}" else "") + ".jpg", boyut = f.length(), mime = "image/jpeg")) } catch (_: Throwable) {}
            cekim(e).delete(); e.ana.post { if (s.isNotEmpty()) d.ekKoy(not, s); if (e.isFinishing) return@post; e.ekGeldi(not); if (sonra != null && s.isNotEmpty()) { e.bilgi("Tarandı.", ms = 800); sonra(s) } else e.bilgi(if (s.isEmpty()) "Resim açılamadı." else if (s.size == 1) "Nota eklendi." else "${s.size} resim nota eklendi.", ms = 2500) } } }
    /** En çok 2200 nokta, dik çevrilmiş JPEG. */
    fun kucult(c: Context, u: Uri, h: File): Boolean { val ac = { c.contentResolver.openInputStream(u)!! }; val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }; ac().use { BitmapFactory.decodeStream(it, null, o) }; if (o.outWidth <= 0) return false; var n = 1; while (maxOf(o.outWidth, o.outHeight) / (n * 2) >= 2200) n *= 2
        var b = ac().use { BitmapFactory.decodeStream(it, null, BitmapFactory.Options().apply { inSampleSize = n }) } ?: return false; val y = try { ac().use { ExifInterface(it).getAttributeInt(ExifInterface.TAG_ORIENTATION, 1) } } catch (_: Exception) { 1 }; val m = Matrix(); val q = 2200f / maxOf(b.width, b.height); if (q < 1) m.postScale(q, q); when (y) { 3 -> m.postRotate(180f); 6 -> m.postRotate(90f); 8 -> m.postRotate(270f) }
        if (!m.isIdentity) b = Bitmap.createBitmap(b, 0, 0, b.width, b.height, m, true); if (b.hasAlpha()) { val z = Bitmap.createBitmap(b.width, b.height, Bitmap.Config.RGB_565); Canvas(z).apply { drawColor(-1); drawBitmap(b, 0f, 0f, null) }; b = z }; val g = File(h.path + ".y"); g.outputStream().use { b.compress(Bitmap.CompressFormat.JPEG, 88, it) }; return g.renameTo(h) }

    /** Resmin tam ekranı: iki parmakla büyür. Altında paylaş, yazısını al, sil. */
    fun goster(e: EvActivity, not: String, s: Satir, f: File) { val b = try { BitmapFactory.decodeFile(f.path) } catch (_: Throwable) { null } ?: return; val g = Dialog(e, android.R.style.Theme_Black_NoTitleBar); val t = Tema(e, true); val kok = FrameLayout(e).apply { setBackgroundColor(0xFF000000.toInt()) }; kok.addView(Buyuten(e, b), FrameLayout.LayoutParams(-1, -1))
        kok.addView(t.simge(R.drawable.eg_geri, -1, "Geri") { g.dismiss() }.apply { background = t.basilir(0x66000000, 24) }, FrameLayout.LayoutParams(t.dp(48), t.dp(48), Gravity.TOP or Gravity.START).apply { setMargins(t.dp(12), t.dp(12), 0, 0) }); var sor = false
        val alt2 = t.sutun().apply { setBackgroundColor(0x99000000.toInt()); setPadding(t.dp(12), t.dp(10), t.dp(12), t.dp(12)); addView(t.dugme("Fişse masrafa yaz", simge = R.drawable.eg_tablo) { g.dismiss(); fisAl(e, f) }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = t.dp(8) }) }; val alt = t.satir(); alt.addView(t.dugme("Yazısını al", simge = R.drawable.eg_tara) { g.dismiss(); yaziAl(e, not, f) }, LinearLayout.LayoutParams(0, -2, 1.3f).apply { rightMargin = t.dp(8) }); alt.addView(t.dugme("Paylaş") { g.dismiss(); val y = File(File(e.cacheDir, "cikti").apply { mkdirs() }, s.dosyaAd.ifEmpty { "Resim.jpg" }); f.copyTo(y, true); CiktiSayfasi.paylas(e, y, "image/jpeg") }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(8) })
        alt.addView(t.dugme("Sil", renk = t.tehlike) { y -> if (!sor) { sor = true; y.text = "Emin misiniz?" } else { g.dismiss(); Defter.al(e).ekSil(not, s.k); e.ekGeldi(not); e.bilgi("Resim nottan çıkarıldı.", "Geri al", 6000) { Defter.al(e).ekKoy(not, listOf(s.copy(id = 0, k = Defter.kimlik().also { k -> f.copyTo(dosya(e, k), true) }))); e.ekGeldi(not) } } }, LinearLayout.LayoutParams(0, -2, 1f)); alt2.addView(alt); kok.addView(alt2, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM))
        kok.setOnApplyWindowInsetsListener { v, i -> if (Build.VERSION.SDK_INT >= 30) { val z = i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout()); v.setPadding(z.left, z.top, z.right, z.bottom) }; i }; g.setContentView(kok); g.show() }
    /** Birkaç sayfanın (PDF) yazısı sırayla okunur, tek seferde nota eklenir. */
    fun yaziAl(e: EvActivity, not: String, n: Int, sayfa: (Int) -> Bitmap) { val c = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS); val s = ArrayList<String>(); fun git(i: Int) { if (e.isFinishing) { c.close(); return }; if (i >= n) { c.close(); yaziKoy(e, not, s.filter { it.isNotBlank() }.joinToString("\n\n")); return }; e.bilgi("Yazı okunuyor… ${i + 1} / $n", ms = 30000)
            hv.execute { val b = try { sayfa(i) } catch (_: Throwable) { null }; e.ana.post { if (b == null) git(i + 1) else c.process(InputImage.fromBitmap(b, 0)).addOnCompleteListener { r -> if (r.isSuccessful) s.add(satirla(r.result!!.textBlocks.flatMap { it.lines }.filter { it.boundingBox != null }.map { Triple(it.text, it.boundingBox!!.left, android.graphics.Point(it.boundingBox!!.top, it.boundingBox!!.bottom)) })); b.recycle(); git(i + 1) } } } }; git(0) }
    private fun yaziKoy(e: EvActivity, not: String, m: String) { if (m.isBlank()) { e.bilgi("Okunur yazı bulamadım."); return }; e.notAc(not); val d = Defter.al(e); val n = d.al(not) ?: return; val eski = com.bilgin.defter.Metin.paragraflar(n.satirlar); d.kaydet(not, n.baslik, eski + (if (eski.any { it.metin.isNotBlank() }) listOf(com.bilgin.defter.Paragraf("")) else emptyList()) + m.lines().map { com.bilgin.defter.Paragraf(it) }); e.ekGeldi(not); e.bilgi("Yazı nota eklendi. Rakamları bir kez gözden geçirin.", "Geri al", 8000) { d.al(not)?.let { d.kaydet(not, it.baslik, eski) }; e.ekGeldi(not) } }
    /** Fişteki, belgedeki yazı telefonda okunur, notun altına eklenir. */
    private fun yaziAl(e: EvActivity, not: String, f: File) { e.bilgi("Yazı okunuyor…", ms = 15000); val c = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS); val b = BitmapFactory.decodeFile(f.path) ?: return; c.process(InputImage.fromBitmap(b, 0)).addOnSuccessListener { r -> c.close(); val m = satirla(r.textBlocks.flatMap { it.lines }.filter { it.boundingBox != null }.map { Triple(it.text, it.boundingBox!!.left, android.graphics.Point(it.boundingBox!!.top, it.boundingBox!!.bottom)) })
            yaziKoy(e, not, m) }.addOnFailureListener { c.close(); e.bilgi("Yazı okunamadı.") } }
    /** Fişin tutarı, tarihi ve iş yeri okunur; yazılmadan önce gösterilir. */
    private fun fisAl(e: EvActivity, f: File) { e.bilgi("Fiş okunuyor…", ms = 15000); val c = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS); val b = BitmapFactory.decodeFile(f.path) ?: return; c.process(InputImage.fromBitmap(b, 0)).addOnCompleteListener { r -> c.close(); if (e.isFinishing) return@addOnCompleteListener
            val s = if (r.isSuccessful) com.bilgin.soz.Fis.coz(satirla(r.result!!.textBlocks.flatMap { it.lines }.filter { it.boundingBox != null }.map { Triple(it.text, it.boundingBox!!.left, android.graphics.Point(it.boundingBox!!.top, it.boundingBox!!.bottom)) })) else null; if (s == null) e.bilgi("Bu resimde tutar bulamadım.") else { e.bilgi("Okundu.", ms = 800); Masraf.fisSor(e, s) } } }
    /** Aynı hizadaki parçalar tek satır olur (fişte ürün solda, tutar sağdadır). (yazı, sol, üst–alt) */
    fun satirla(l: List<Triple<String, Int, android.graphics.Point>>): String { val s = ArrayList<ArrayList<Triple<String, Int, android.graphics.Point>>>(); for (x in l.sortedBy { (it.third.x + it.third.y) / 2 }) { val o = (x.third.x + x.third.y) / 2; val g = s.lastOrNull()?.takeIf { y -> val a = y[0].third; o in (a.x + (a.y - a.x) / 5)..(a.y - (a.y - a.x) / 5) }; if (g != null) g.add(x) else s.add(arrayListOf(x)) }; return s.joinToString("\n") { y -> y.sortedBy { it.second }.joinToString("  ") { it.first.trim() } } }
}

/** İki parmakla büyüyen, sürüklenen resim. */
@android.annotation.SuppressLint("ViewConstructor", "ClickableViewAccessibility")
class Buyuten(c: Context, private val b: Bitmap) : View(c) {
    private var o = 1f; private var x = 0f; private var y = 0f; private var sx = 0f; private var sy = 0f; private var ilk = 0L; private val p = android.graphics.Paint(android.graphics.Paint.FILTER_BITMAP_FLAG)
    private val taban get() = minOf(width / b.width.toFloat(), height / b.height.toFloat())
    private val el = ScaleGestureDetector(c, object : ScaleGestureDetector.SimpleOnScaleGestureListener() { override fun onScale(d: ScaleGestureDetector): Boolean { val e = o; o = (o * d.scaleFactor).coerceIn(1f, 6f); val q = o / e; x = (x - (d.focusX - width / 2f)) * q + (d.focusX - width / 2f); y = (y - (d.focusY - height / 2f)) * q + (d.focusY - height / 2f); sinir(); return true } })
    private fun sinir() { val g = maxOf(0f, (b.width * taban * o - width) / 2); val h = maxOf(0f, (b.height * taban * o - height) / 2); x = x.coerceIn(-g, g); y = y.coerceIn(-h, h); invalidate() }
    init { contentDescription = "Resim"; isHapticFeedbackEnabled = false }
    override fun onDraw(k: Canvas) { val q = taban * o; k.save(); k.translate(width / 2f + x, height / 2f + y); k.scale(q, q); k.drawBitmap(b, -b.width / 2f, -b.height / 2f, p); k.restore() }
    override fun onTouchEvent(e: MotionEvent): Boolean { el.onTouchEvent(e); when (e.actionMasked) { MotionEvent.ACTION_DOWN -> { if (e.eventTime - ilk < 300) { o = if (o > 1.2f) 1f else 2.5f; sinir() }; ilk = e.eventTime }; MotionEvent.ACTION_MOVE -> if (!el.isInProgress && e.pointerCount == 1) { x += e.x - sx; y += e.y - sy; sinir() } }; sx = e.x; sy = e.y; return true }
}
