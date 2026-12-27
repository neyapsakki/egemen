package com.bilgin.egemen.ekran

import android.content.ContentProvider
import android.content.ContentValues
import android.content.Context
import android.content.Intent
import android.database.Cursor
import android.database.MatrixCursor
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.CancellationSignal
import android.os.ParcelFileDescriptor
import android.print.PageRange
import android.print.PrintAttributes
import android.print.PrintDocumentAdapter
import android.print.PrintDocumentInfo
import android.print.PrintManager
import android.provider.MediaStore
import android.provider.OpenableColumns
import android.text.Layout
import android.text.StaticLayout
import android.text.TextPaint
import android.view.View
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import com.bilgin.cikti.Belge
import com.bilgin.cikti.Kagit
import com.bilgin.cikti.Markdown
import com.bilgin.cikti.Sunum
import com.bilgin.cikti.Word
import com.bilgin.defter.Metin
import com.bilgin.defter.Not
import java.io.File
import java.io.FileOutputStream
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.concurrent.Executors

/** Çıktı alma: üstte kâğıdın kendisi, altında biçim ve üç iş (yazdır, paylaş, telefona kaydet). */
object CiktiSayfasi {
    private val hv = Executors.newSingleThreadExecutor()
    private enum class Tur(val ad: String, val uzanti: String, val mime: String) { PDF("PDF", "pdf", "application/pdf"), WORD("Word", "docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"), SUNUM("Sunum", "pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation"), MARKDOWN("Markdown", "md", "text/markdown"), YAZI("Yazı", "txt", "text/plain"), RESIM("Resim", "jpg", "image/jpeg") }
    private fun resim(e: Context, s: com.bilgin.defter.Satir): Triple<File, Int, Int>? { val f = Ekler.dosya(e, s).takeIf { it.length() > 0 } ?: File(File(e.cacheDir, "defter"), "${s.id}.jpg"); if (f.length() == 0L) return null; val o = BitmapFactory.Options().apply { inJustDecodeBounds = true }; BitmapFactory.decodeFile(f.path, o); return if (o.outWidth > 0) Triple(f, o.outWidth, o.outHeight) else null }

    fun ac(e: EvActivity, notlar: List<Not>) { if (notlar.isEmpty()) return; val t = e.t; val p = e.getSharedPreferences("cikti", Context.MODE_PRIVATE); val tarih = SimpleDateFormat("d MMMM yyyy, EEEE", Locale("tr")).format(Date())
        val b = Belge.birlestir(notlar.map { n -> Belge.nottan(n, tarih) { resim(e, it) } }, "Notlar"); var tur = Tur.values().getOrElse(p.getInt("tur", 0)) { Tur.PDF }; var tarihli = p.getBoolean("tarih", true); var nolu = p.getBoolean("no", true); var boy = p.getInt("boy", 1)
        val punto = { listOf(10.5f, 11.5f, 13.5f)[boy.coerceIn(0, 2)] }; var sigdir = false; var sigar = false; fun kagit() = (if (sigdir) Kagit.sigdir(b, t.baslikYazi, punto(), tarihli) else null) ?: Kagit(b, t.baslikYazi, punto(), tarihli, nolu)
        val s = t.sutun().apply { setPadding(0, t.dp(20), 0, t.dp(20)) }; val on = LinearLayout(e).apply { orientation = LinearLayout.HORIZONTAL; setPadding(t.dp(22), t.dp(4), t.dp(12), t.dp(10)); clipToPadding = false }; val alt = t.sutun().apply { setPadding(t.dp(22), 0, t.dp(22), 0) }; val bilgi = t.metin("", 13f, t.soluk).apply { setPadding(t.dp(22), 0, t.dp(22), t.dp(14)) }; var sira = 0
        fun yaz(f: File) = FileOutputStream(f).use { o -> when (tur) { Tur.PDF -> kagit().pdf(o); Tur.WORD -> Word.yaz(b, o, tarihli, nolu, punto()); Tur.SUNUM -> Sunum.yaz(b, o, tarihli); Tur.MARKDOWN -> o.write(Markdown.yaz(b, tarihli).toByteArray()); Tur.YAZI -> o.write(duzYazi(b).toByteArray()); Tur.RESIM -> resimYaz(kagit(), f, o) } }
        fun yap(sonra: (File) -> Unit) { val tt = tur; hv.execute { val f = try { val k = File(e.cacheDir, "cikti").apply { mkdirs(); listFiles()?.forEach { if (it.lastModified() < System.currentTimeMillis() - 86400_000) it.delete() } }; File(k, Belge.dosyaAdi(b.baslik) + "." + tt.uzanti).also { yaz(it) } } catch (x: Exception) { null }; e.ana.post { if (e.isFinishing) return@post; if (f == null || f.length() == 0L) e.bilgi("Dosya yapılamadı. Telefonda yer kalmamış olabilir.") else sonra(f) } } }
        lateinit var ciz: () -> Unit
        fun onizle() { val no = ++sira; val tt = tur; hv.execute { val l = ArrayList<Bitmap>(); var n = 0; val q = 1.6f
                try { if (tt == Tur.SUNUM) { val sl = Sunum.bol(b); n = sl.size + 1; val w = 480; val h = 270; for (i in 0 until minOf(n, 12)) { val m = Bitmap.createBitmap(w, h, Bitmap.Config.RGB_565); slayt(Canvas(m), t, if (i == 0) null else sl[i - 1], b, tarihli); l.add(m) } }
                    else if (tt == Tur.PDF || tt == Tur.WORD || tt == Tur.RESIM) { val k = kagit(); n = k.sayfaSayisi; val s0 = sigar; sigar = tt == Tur.PDF && (sigdir || n in 2..3 && Kagit.sigdir(b, t.baslikYazi, punto(), tarihli) != null); if (s0 != sigar) e.ana.post { if (no == sira) ciz() }; for (i in 0 until minOf(n, 12)) { val m = Bitmap.createBitmap((Kagit.EN * q).toInt(), (Kagit.BOY * q).toInt(), Bitmap.Config.RGB_565); val c = Canvas(m); c.drawColor(-1); c.scale(q, q); k.ciz(c, i); l.add(m) } } } catch (_: Throwable) {}
                e.ana.post { if (no != sira || e.isFinishing) return@post; on.removeAllViews(); val yb = t.dp(if (tt == Tur.SUNUM) 150 else 268)
                    if (l.isEmpty()) on.addView(t.metin((if (tt == Tur.MARKDOWN) Markdown.yaz(b, tarihli) else duzYazi(b)).take(900), 12.5f, t.soluk).apply { background = t.kutu(t.girinti, 12); setPadding(t.dp(16), t.dp(14), t.dp(16), t.dp(14)); setLineSpacing(0f, 1.25f); typeface = if (tt == Tur.MARKDOWN) android.graphics.Typeface.MONOSPACE else null; maxLines = 11; width = t.dp(320) })
                    for (m in l) on.addView(ImageView(e).apply { setImageBitmap(m); scaleType = ImageView.ScaleType.FIT_XY; background = t.kutu(-1, 2, t.cizgi); setPadding(1, 1, 1, 1); elevation = t.dp(2).toFloat() }, LinearLayout.LayoutParams(yb * m.width / m.height, yb).apply { rightMargin = t.dp(12) })
                    bilgi.text = when (tt) { Tur.SUNUM -> "$n slayt. Her ara başlık yeni slayt olur."; Tur.PDF -> "A4, $n sayfa"; Tur.WORD -> "A4, yaklaşık $n sayfa. Word'de değiştirilebilir."; Tur.MARKDOWN -> "Yazı ve işaretler, başka uygulamalara aktarmak için"; Tur.RESIM -> if (n == 1) "Tek resim. Sohbette açmadan okunur." else "$n resim, her sayfa ayrı"; else -> "Yalnız yazı" } } } }
        ciz = { alt.removeAllViews(); val c = Sarmal(e, t.dp(8)); for (x in Tur.values()) c.addView(t.cip(x.ad, x == tur) { tur = x; p.edit().putInt("tur", x.ordinal).apply(); ciz(); onizle() }); alt.addView(c)
            if (tur == Tur.PDF || tur == Tur.WORD || tur == Tur.RESIM) { alt.addView(t.metin("Kâğıt", 13f, t.soluk).apply { setPadding(0, t.dp(16), 0, t.dp(8)) }); val o = Sarmal(e, t.dp(8)); listOf("Küçük yazı", "Orta", "Büyük").forEachIndexed { i, m -> o.addView(t.cip(m, boy == i) { boy = i; p.edit().putInt("boy", i).apply(); ciz(); onizle() }) }; o.addView(t.cip("Sayfa numarası", nolu) { nolu = !nolu; p.edit().putBoolean("no", nolu).apply(); ciz(); onizle() }); o.addView(t.cip("Tarih", tarihli) { tarihli = !tarihli; p.edit().putBoolean("tarih", tarihli).apply(); ciz(); onizle() }); if (sigar && tur == Tur.PDF) o.addView(t.cip("Tek sayfaya sığdır", sigdir) { sigdir = !sigdir; ciz(); onizle() }); alt.addView(o) }
            alt.addView(t.satir().apply { if (tur == Tur.PDF || tur == Tur.WORD) addView(genis(t, "Yazdır", R.drawable.eg_yazici) { e.sayfaKapat(); yazdir(e, kagit(), Belge.dosyaAdi(b.baslik)) }, LinearLayout.LayoutParams(0, t.dp(52), 1f).apply { rightMargin = t.dp(10) }); addView(genis(t, "Paylaş", R.drawable.eg_paylas) { if (tur == Tur.YAZI) { e.sayfaKapat(); e.startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_SUBJECT, b.baslik).putExtra(Intent.EXTRA_TEXT, duzYazi(b).trim()), "Paylaş")) } else yap { f -> e.sayfaKapat(); paylas(e, f, tur.mime) } }, LinearLayout.LayoutParams(0, t.dp(52), 1f)) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(20) })
            (if (tur != Tur.YAZI) Paylasim.sira(e, tur.mime) { f -> yap(f) } else Paylasim.yaziSira(e, b.baslik) { pk -> if (pk.startsWith("com.whatsapp")) sohbetYazisi(b) else duzYazi(b).trim() })?.let { alt.addView(it) }
            alt.addView(t.dugme("Telefona kaydet") { yap { f -> val y = esler(f).map { kaydet(e, it, tur.mime) }.let { l -> if (null in l) null else l[0] }; e.sayfaKapat(); if (y == null) e.bilgi("Kaydedilemedi.") else e.bilgi("Kaydedildi: İndirilenler / Egemen", "Aç", 7000) { goster(e, y, tur.mime) } } }, LinearLayout.LayoutParams(-1, t.dp(48)).apply { topMargin = t.dp(10) }) }
        s.addView(t.metin(if (notlar.size == 1) "Çıktı al" else "${notlar.size} notun çıktısı", 21f, tip = t.baslikYazi).apply { setPadding(t.dp(22), 0, t.dp(22), t.dp(12)) }); s.addView(HorizontalScrollView(e).apply { isHorizontalScrollBarEnabled = false; clipToPadding = false; addView(on); minimumHeight = t.dp(150) }); s.addView(bilgi); s.addView(alt); ciz(); onizle(); e.sayfaAc(s) { sira++ } }

    fun genis(t: Tema, m: String, simge: Int, f: () -> Unit) = t.satir().apply { gravity = android.view.Gravity.CENTER; background = t.basilir(t.vurgu, 26); isHapticFeedbackEnabled = false; contentDescription = m; addView(t.simge(simge, t.vurguUstu, boy = 24, ic = 1)); addView(t.metin(m, 16f, t.vurguUstu, t.orta).apply { setPadding(t.dp(10), 0, 0, 0) }); setOnClickListener { f() } }
    private fun duzYazi(b: Belge) = (b.baslik + "\n\n" + b.bloklar.joinToString("\n") { if (it.tur == "li" || it.tur == "todo") Metin.paragrafYaz(com.bilgin.defter.Paragraf(it.metin, it.tur, it.tamam)) else it.metin }).trim() + "\n"
    /** WhatsApp'ın kendi işaretleriyle: başlıklar kalın, yapılmış işler çizili. */
    fun sohbetYazisi(b: Belge): String { fun s(m: String, c: Char): String { val x = m.trim().replace(c.toString(), ""); return if (x.isEmpty()) "" else "$c$x$c" }; val l = arrayListOf(s(b.baslik, '*'), ""); var o = ""
        for (x in b.bloklar) { if (x.tur == "resim") continue; if ((x.tur == "h" || x.tur == "a") && l.last().isNotEmpty()) l.add(""); l.add(when (x.tur) { "h", "a" -> s(x.metin, '*'); "li" -> "- " + x.metin; "todo" -> if (x.tamam) "☑ " + s(x.metin, '~') else "☐ " + x.metin; "kaynak" -> s(x.metin, '_'); else -> x.metin }); o = x.tur }
        return l.joinToString("\n").replace(Regex("\n{3,}"), "\n\n").trim() }
    /** Kâğıdın her sayfası bir resim; ilki [f], öbürleri yanına «… 2.jpg» diye yazılır. Son sayfanın boş altı kesilir. */
    private fun resimYaz(k: Kagit, f: File, o: java.io.OutputStream) { val q = 2f; f.parentFile?.listFiles()?.forEach { if (it.name.startsWith(f.nameWithoutExtension + " ") && it.extension == "jpg") it.delete() }
        for (i in 0 until minOf(k.sayfaSayisi, 20)) { val m = Bitmap.createBitmap((Kagit.EN * q).toInt(), (Kagit.BOY * q).toInt(), Bitmap.Config.ARGB_8888); val c = Canvas(m); c.drawColor(-1); c.scale(q, q); k.ciz(c, i); var son = m.height
            if (i == k.sayfaSayisi - 1) { val sira = IntArray(m.width); var y = m.height - 1; while (y > m.width / 2) { m.getPixels(sira, 0, m.width, 0, y, m.width, 1); if (sira.any { it != -1 }) break; y-- }; son = minOf(m.height, y + (48 * q).toInt()) }
            val r = if (son < m.height) Bitmap.createBitmap(m, 0, 0, m.width, son) else m; if (i == 0) r.compress(Bitmap.CompressFormat.JPEG, 92, o) else FileOutputStream(File(f.parentFile, "${f.nameWithoutExtension} ${i + 1}.jpg")).use { r.compress(Bitmap.CompressFormat.JPEG, 92, it) } } }
    /** Bir işte birlikte giden dosyalar: çok sayfalı resimde bütün sayfalar, öbürlerinde yalnız kendisi. */
    fun esler(f: File): List<File> = if (f.extension != "jpg") listOf(f) else listOf(f) + (2..20).map { File(f.parentFile, "${f.nameWithoutExtension} $it.jpg") }.takeWhile { it.length() > 0 }
    /** Gönderme isteğine dosyaları koyar. */
    fun gonderi(c: Context, f: File, mime: String): Intent { val u = esler(f).map { adres(c, it) }; return (if (u.size == 1) Intent(Intent.ACTION_SEND).putExtra(Intent.EXTRA_STREAM, u[0]) else Intent(Intent.ACTION_SEND_MULTIPLE).putParcelableArrayListExtra(Intent.EXTRA_STREAM, ArrayList(u))).setType(mime).putExtra(Intent.EXTRA_SUBJECT, f.nameWithoutExtension).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION).apply { clipData = android.content.ClipData.newRawUri(f.name, u[0]).also { d -> u.drop(1).forEach { d.addItem(android.content.ClipData.Item(it)) } } } }
    private fun slayt(k: Canvas, t: Tema, s: Sunum.Slayt?, b: Belge, tarih: Boolean) { k.drawColor(-1); k.save(); val o = k.width / 960f; k.scale(o, o); val p = Paint().apply { color = 0xFF1668B0.toInt() }; k.drawRect(0f, 0f, 12f, 540f, p)
        fun yazi(m: String, x: Float, y: Float, boy: Float, renk: Int, baslik: Boolean, satir: Int = 4): Float { val l = StaticLayout.Builder.obtain(m, 0, m.length, TextPaint(Paint.ANTI_ALIAS_FLAG).apply { textSize = boy; color = renk; if (baslik) typeface = t.baslikYazi }, (840 - (x - 60)).toInt()).setIncludePad(false).setMaxLines(satir).build(); k.save(); k.translate(x, y); l.draw(k); k.restore(); return l.height.toFloat() }
        if (s == null) { k.drawRect(60f, 156f, 132f, 162f, p); val h = yazi(b.baslik, 60f, 190f, 44f, 0xFF1B2530.toInt(), true); if (tarih) yazi(b.tarih, 60f, 214f + h, 20f, 0xFF5F6B78.toInt(), false) }
        else { yazi(s.baslik, 60f, 50f, 32f, 0xFF1B2530.toInt(), true, 2); var y = 122f; if (s.resim != null) { val bm = BitmapFactory.decodeFile(s.resim.resim!!.path, BitmapFactory.Options().apply { inSampleSize = 2 }); if (bm != null) { val q = minOf(840f / bm.width, 370f / bm.height); val w = bm.width * q; k.drawBitmap(bm, null, android.graphics.RectF((960 - w) / 2, 122f, (960 + w) / 2, 122f + bm.height * q), Paint(Paint.FILTER_BITMAP_FLAG)) } }
            for (x in s.satirlar) { val is_ = if (x.tur == "li") "•" else if (x.tur == "todo") (if (x.tamam) "☑" else "☐") else ""; if (is_.isNotEmpty()) yazi(is_, 60f, y, 22f, 0xFF1668B0.toInt(), false); y += yazi(x.metin, if (is_.isEmpty()) 60f else 90f, y, 22f, 0xFF1B2530.toInt(), false, 11) + 10f } }
        k.restore() }

    // ================================================================ yazıcı, paylaşma, kaydetme
    fun yazdir(e: EvActivity, k: com.bilgin.cikti.Basilir, ad: String) { (e.getSystemService(Context.PRINT_SERVICE) as PrintManager).print(ad, object : PrintDocumentAdapter() {
        override fun onLayout(o: PrintAttributes?, y: PrintAttributes?, c: CancellationSignal?, g: LayoutResultCallback, x: Bundle?) { if (c?.isCanceled == true) g.onLayoutCancelled() else g.onLayoutFinished(PrintDocumentInfo.Builder("$ad.pdf").setContentType(PrintDocumentInfo.CONTENT_TYPE_DOCUMENT).setPageCount(k.sayfaSayisi).build(), o != y) }
        override fun onWrite(l: Array<out PageRange>, d: ParcelFileDescriptor, c: CancellationSignal?, g: WriteResultCallback) { try { FileOutputStream(d.fileDescriptor).use { o -> k.pdf(o) { i -> l.any { i in it.start..it.end } } }; if (c?.isCanceled == true) g.onWriteCancelled() else g.onWriteFinished(l) } catch (x: Exception) { g.onWriteFailed("Yazdırılamadı") } }
    }, PrintAttributes.Builder().setMediaSize(PrintAttributes.MediaSize.ISO_A4.let { if (k.olcu(0).first > k.olcu(0).second) it.asLandscape() else it }).setMinMargins(PrintAttributes.Margins.NO_MARGINS).build()) }
    fun adres(c: Context, f: File): Uri = Uri.Builder().scheme("content").authority(c.packageName + ".dosya").appendPath(f.name).build()
    fun paylas(e: EvActivity, f: File, mime: String) { e.startActivity(Intent.createChooser(gonderi(e, f, mime), f.name).putExtra(Intent.EXTRA_EXCLUDE_COMPONENTS, arrayOf(android.content.ComponentName(e, NotaActivity::class.java), android.content.ComponentName(e, EvActivity::class.java)))) }
    fun kaydet(c: Context, f: File, mime: String): Uri? = try { if (Build.VERSION.SDK_INT >= 29) { val r = c.contentResolver; val u = r.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, ContentValues().apply { put(MediaStore.MediaColumns.DISPLAY_NAME, f.name); put(MediaStore.MediaColumns.MIME_TYPE, mime); put(MediaStore.MediaColumns.RELATIVE_PATH, "Download/Egemen"); put(MediaStore.MediaColumns.IS_PENDING, 1) })!!; r.openOutputStream(u)!!.use { o -> f.inputStream().use { it.copyTo(o) } }; r.update(u, ContentValues().apply { put(MediaStore.MediaColumns.IS_PENDING, 0) }, null, null); u } else adres(c, f) } catch (_: Exception) { null }
    fun goster(e: EvActivity, u: Uri, mime: String) { try { e.startActivity(Intent(Intent.ACTION_VIEW).setDataAndType(u, mime).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)) } catch (_: Exception) { e.bilgi("Bu dosyayı açan uygulama yok. Dosya İndirilenler / Egemen klasöründe duruyor.") } }
}

/** Paylaşılan çıktı dosyalarını öbür uygulamaya okutur; yalnız izin verilen dosya, yalnız okuma. */
class DosyaVer : ContentProvider() {
    private fun dosya(u: Uri): File? { val ad = u.lastPathSegment ?: return null; val k = File(context!!.cacheDir, "cikti").canonicalFile; val f = File(k, ad).canonicalFile; return if (f.parentFile == k && f.isFile) f else null }
    override fun onCreate() = true
    override fun openFile(u: Uri, m: String): ParcelFileDescriptor? = if (m.contains('w') && u.lastPathSegment == "cekim.jpg") ParcelFileDescriptor.open(dosya(u) ?: throw java.io.FileNotFoundException(), ParcelFileDescriptor.parseMode(m)) else dosya(u)?.let { ParcelFileDescriptor.open(it, ParcelFileDescriptor.MODE_READ_ONLY) } ?: throw java.io.FileNotFoundException()
    override fun getType(u: Uri): String { val x = (u.lastPathSegment ?: "").substringAfterLast('.'); return when (x) { "pdf" -> "application/pdf"; "docx" -> "application/vnd.openxmlformats-officedocument.wordprocessingml.document"; "pptx" -> "application/vnd.openxmlformats-officedocument.presentationml.presentation"; "xlsx" -> "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"; "md" -> "text/markdown"; "csv" -> "text/csv"; "jpg" -> "image/jpeg"; else -> "text/plain" } }
    override fun query(u: Uri, p: Array<out String>?, s: String?, a: Array<out String>?, o: String?): Cursor? { val f = dosya(u) ?: return null; val k = p ?: arrayOf(OpenableColumns.DISPLAY_NAME, OpenableColumns.SIZE); return MatrixCursor(k).apply { addRow(k.map { if (it == OpenableColumns.DISPLAY_NAME) f.name else if (it == OpenableColumns.SIZE) f.length() else null }) } }
    override fun insert(u: Uri, v: ContentValues?): Uri? = null
    override fun delete(u: Uri, s: String?, a: Array<out String>?) = 0
    override fun update(u: Uri, v: ContentValues?, s: String?, a: Array<out String>?) = 0
}
