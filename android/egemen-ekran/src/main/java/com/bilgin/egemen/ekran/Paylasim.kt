package com.bilgin.egemen.ekran

import android.app.Dialog
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.pdf.PdfRenderer
import android.net.Uri
import android.os.Build
import android.os.ParcelFileDescriptor
import android.text.TextUtils
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowInsets
import android.widget.BaseAdapter
import android.widget.FrameLayout
import android.widget.HorizontalScrollView
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ListView
import com.bilgin.cikti.Belge
import com.bilgin.cikti.Gelen
import com.bilgin.cikti.Oku
import com.bilgin.defter.Defter
import com.bilgin.defter.Paragraf
import com.bilgin.defter.Satir
import java.io.File
import java.util.concurrent.Executors

/** Başka uygulamalarla alışveriş: gelen dosya doğrudan not ya da tablo olur; giden dosya seçilen uygulamada açılır. */
object Paylasim {
    // ================================================================ gelen
    private fun ad(c: Context, u: Uri) = (try { c.contentResolver.query(u, arrayOf(android.provider.OpenableColumns.DISPLAY_NAME), null, null, null)?.use { if (it.moveToFirst()) it.getString(0) else null } } catch (_: Exception) { null }) ?: Uri.decode(u.lastPathSegment ?: "Dosya").substringAfterLast('/')
    private enum class Tur { TABLO, CSV, WORD, SUNUM, PDF, RESIM, YAZI, ESKI, YOK }
    /** Uzantı yanlış ya da yoksa dosyanın kendisine bakılır. */
    private fun tur(c: Context, u: Uri, ad: String): Tur { val x = ad.substringAfterLast('.', "").lowercase(); when (x) { "xlsx", "xlsm" -> return Tur.TABLO; "csv", "tsv" -> return Tur.CSV; "docx" -> return Tur.WORD; "pptx" -> return Tur.SUNUM; "pdf" -> return Tur.PDF; "md", "markdown", "txt" -> return Tur.YAZI; "doc", "xls", "ppt" -> return Tur.ESKI; "jpg", "jpeg", "png", "webp", "heic", "heif", "gif" -> return Tur.RESIM }
        val m = c.contentResolver.getType(u) ?: ""; when { m.startsWith("image/") -> return Tur.RESIM; m == "application/pdf" -> return Tur.PDF; m.contains("spreadsheetml") -> return Tur.TABLO; m.contains("wordprocessingml") -> return Tur.WORD; m.contains("presentationml") -> return Tur.SUNUM; m == "text/csv" -> return Tur.CSV }
        val b = try { c.contentResolver.openInputStream(u)!!.use { i -> ByteArray(4096).let { it.copyOf(maxOf(0, i.read(it))) } } } catch (_: Exception) { return Tur.YOK }; val s = String(b, Charsets.ISO_8859_1); return when { s.startsWith("%PDF") -> Tur.PDF; s.startsWith("PK") -> if ("word/" in s) Tur.WORD else if ("ppt/" in s) Tur.SUNUM else if ("xl/" in s) Tur.TABLO else Tur.YOK; b.isNotEmpty() && b.none { it.toInt() == 0 } && m.startsWith("text/") -> Tur.YAZI; else -> Tur.YOK } }
    private fun oku(c: Context, u: Uri): String { val b = c.contentResolver.openInputStream(u)!!.use { it.readBytes() }; if (b.size > 8 shl 20) throw java.io.IOException("dosya çok büyük"); val m = String(b, Charsets.UTF_8); return if ('\uFFFD' in m) String(b, java.nio.charset.Charset.forName("windows-1254")) else m }

    /** Paylaşılan ya da açılan dosyalar. Resimler tek notta toplanır; öbür dosyaların her biri kendi notu / tablosu olur. */
    fun geldi(e: EvActivity, l: List<Uri>, konu: String = "") { e.bilgi("Açılıyor…", ms = 20000); hv.execute { val resim = ArrayList<Uri>(); val hata = ArrayList<String>()
            for (u in l) { val a = ad(e, u); val y = Belge.dosyaAdi(a.substringBeforeLast('.')); try { try { e.contentResolver.openInputStream(u)?.close() } catch (x: SecurityException) { hata.add("Gönderen uygulama bu dosyayı okumama izin vermedi. Dosyayı telefona kaydedip oradan açın."); continue }; when (tur(e, u, a)) { Tur.RESIM -> resim.add(u); Tur.TABLO, Tur.CSV -> e.ana.post { e.tabloIceAl(u) }; Tur.WORD -> e.contentResolver.openInputStream(u)!!.use { Oku.docx(it, y) }.let { g -> e.ana.post { koy(e, g) } }; Tur.SUNUM -> e.contentResolver.openInputStream(u)!!.use { Oku.pptx(it, y) }.let { g -> e.ana.post { koy(e, g) } }
                        Tur.YAZI -> { val m = oku(e, u); val g = if (a.endsWith(".md", true) || a.endsWith(".markdown", true) || Oku.markdownMu(m)) Oku.markdown(m, y) else Gelen(y, m.replace("\r\n", "\n").trim().lines().map { com.bilgin.defter.Metin.paragrafOku(it) }, emptyList()); e.ana.post { koy(e, g) } }
                        Tur.PDF -> pdfKoy(e, u, y); Tur.ESKI -> hata.add("«$a» eski Office dosyası. Yeni biçimle (.docx, .xlsx, .pptx) kaydedilirse açarım."); Tur.YOK -> hata.add("«$a» bu tür dosyayı açamıyorum.") } } catch (x: Throwable) { hata.add("«$a» açılamadı" + (if (x is java.io.IOException && x.message != null && x.message!!.length < 60) ": " + x.message else "") + ".") } }
            e.ana.post { if (e.isFinishing) return@post; if (resim.isNotEmpty()) { val n = Defter.al(e).yeni(konu.ifBlank { if (resim.size == 1) "Fotoğraf" else "Fotoğraflar" }); e.notAc(n.k); Ekler.ekle(e, n.k, resim, "Fotoğraf") }; if (hata.isNotEmpty()) e.bilgi(hata.joinToString("\n"), ms = 8000) } } }
    private val hv = Executors.newSingleThreadExecutor()
    /** Okunan yazı not olur; içindeki tablolar ayrıca Tablolar bölümüne konur. Yalnız tabloysa doğrudan tablo açılır. */
    fun koy(e: EvActivity, g: Gelen, sessiz: Boolean = false) { if (e.isFinishing) return; if (g.yalnizTablo) { e.tabloYeni(g.baslik, Oku.kitap(g.tablolar)); e.bilgi("Tablo olarak açıldı."); return }; val d = Defter.al(e); val n = d.yeni(g.baslik, g.not); val tb = if (g.tablolar.isNotEmpty()) { val k = Oku.kitap(g.tablolar); k.hepsiniHesapla(); d.tabloYaz(null, g.baslik, k.json(), TabloEkrani.ozetle(k), TabloEkrani.icerik(k)) } else null; e.notAc(n.k); if (!sessiz) if (tb != null) e.bilgi("Nota alındı. İçindeki tablo Tablolar bölümüne de kondu.", "Tabloyu aç", 9000) { e.tabloAc(tb) } else e.bilgi("Nota alındı. Asıl dosyaya dokunulmadı.", ms = 3500) }
    private fun pdfKoy(e: EvActivity, u: Uri, y: String) { val k = Defter.kimlik(); val f = Ekler.dosya(e, k, "pdf"); e.contentResolver.openInputStream(u)!!.use { i -> f.outputStream().use { i.copyTo(it) } }; val n = try { ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY).use { p -> PdfRenderer(p).use { it.pageCount } } } catch (x: Throwable) { f.delete(); throw java.io.IOException("şifreli ya da bozuk PDF") }
        e.ana.post { val d = Defter.al(e); val nt = d.yeni(y); d.ekKoy(nt.k, listOf(Satir(k, 0, "dosya", dosyaAd = "$y.pdf", boyut = f.length(), mime = "application/pdf"))); e.notAc(nt.k); e.bilgi("PDF nota eklendi, $n sayfa. Okumak için dokunun.", ms = 5000) } }

    // ================================================================ PDF okuyucu
    fun pdfAc(e: EvActivity, not: String, s: Satir, f: File) { val pf: ParcelFileDescriptor; val r: PdfRenderer; try { pf = ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY); r = PdfRenderer(pf) } catch (_: Throwable) { e.bilgi("PDF açılamadı."); return }; val t = e.t; val g = Dialog(e, android.R.style.Theme_DeviceDefault_NoActionBar); val en = e.resources.displayMetrics.widthPixels; val kok = t.sutun().apply { setBackgroundColor(t.girinti) }
        fun sayfa(i: Int, w: Int): Bitmap = synchronized(r) { r.openPage(i).use { p -> val h = (w.toLong() * p.height / p.width).toInt().coerceIn(1, w * 4); val b = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888); b.eraseColor(-1); p.render(b, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY); b } }
        val l = ListView(e).apply { divider = null; dividerHeight = t.dp(10); isVerticalScrollBarEnabled = true; setSelector(android.R.color.transparent); contentDescription = "PDF sayfaları"; adapter = object : BaseAdapter() { override fun getCount() = r.pageCount; override fun getItem(i: Int) = i; override fun getItemId(i: Int) = i.toLong(); override fun getView(i: Int, v: View?, p: ViewGroup): View { val y = v as? ImageView ?: ImageView(e).apply { adjustViewBounds = true; isHapticFeedbackEnabled = false }; y.contentDescription = "Sayfa ${i + 1}"; y.setImageBitmap(try { sayfa(i, en) } catch (_: Throwable) { null }); y.setOnClickListener { try { val b = sayfa(i, minOf(en * 2, 2600)); val z = Dialog(e, android.R.style.Theme_Black_NoTitleBar); z.setContentView(Buyuten(e, b)); z.show() } catch (_: Throwable) {} }; return y } } }
        kok.addView(t.satir().apply { setBackgroundColor(t.zemin); setPadding(t.dp(6), t.dp(4), t.dp(6), t.dp(4)); addView(t.simge(R.drawable.eg_geri, t.yazi, "Geri") { g.dismiss() }); addView(t.metin(s.dosyaAd, 16.5f, tip = t.orta).apply { maxLines = 1; ellipsize = TextUtils.TruncateAt.MIDDLE }, LinearLayout.LayoutParams(0, -2, 1f)); addView(t.metin("${r.pageCount} sayfa", 13f, t.soluk).apply { setPadding(t.dp(8), 0, t.dp(12), 0) }) }); kok.addView(l, LinearLayout.LayoutParams(-1, 0, 1f)); var sor = false
        kok.addView(t.satir().apply { setBackgroundColor(t.zemin); setPadding(t.dp(12), t.dp(10), t.dp(12), t.dp(10)); addView(t.dugme("Yazısını al") { val n = minOf(r.pageCount, 30); g.dismiss(); Ekler.yaziAl(e, not, n) { i -> ParcelFileDescriptor.open(f, ParcelFileDescriptor.MODE_READ_ONLY).use { p -> PdfRenderer(p).use { q -> q.openPage(i).use { x -> val b = Bitmap.createBitmap(1600, (1600L * x.height / x.width).toInt().coerceIn(1, 6400), Bitmap.Config.ARGB_8888); b.eraseColor(-1); x.render(b, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY); b } } } } }, LinearLayout.LayoutParams(0, -2, 1.2f).apply { rightMargin = t.dp(8) })
            addView(t.dugme("Paylaş") { g.dismiss(); val y = File(File(e.cacheDir, "cikti").apply { mkdirs() }, s.dosyaAd.ifEmpty { "Belge.pdf" }); f.copyTo(y, true); CiktiSayfasi.paylas(e, y, "application/pdf") }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(8) }); addView(t.dugme("Sil", renk = t.tehlike) { y -> if (!sor) { sor = true; y.text = "Emin misiniz?" } else { g.dismiss(); Defter.al(e).ekSil(not, s.k); e.ekGeldi(not); e.bilgi("PDF nottan çıkarıldı.") } }, LinearLayout.LayoutParams(0, -2, 1f)) })
        kok.setOnApplyWindowInsetsListener { v, i -> if (Build.VERSION.SDK_INT >= 30) { val z = i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout()); v.setPadding(z.left, z.top, z.right, z.bottom) }; i }; g.setContentView(kok); if (Build.VERSION.SDK_INT >= 30) { val m = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS; g.window?.insetsController?.setSystemBarsAppearance(if (t.koyu) 0 else m, m) }; g.setOnDismissListener { synchronized(r) { try { r.close(); pf.close() } catch (_: Exception) {} } }; g.show() }

    // ================================================================ giden
    private val HEDEF = listOf("com.google.android.gm", "com.whatsapp", "com.whatsapp.w4b", "com.anthropic.claude", "com.openai.chatgpt", "com.google.android.apps.bard", "com.google.android.apps.docs", "org.telegram.messenger", "com.deepseek.chat", "ai.perplexity.app.android", "com.microsoft.copilot", "ai.x.grok", "com.microsoft.office.outlook")
    class Yer(val pk: String, val sinif: String, val ad: String, val simge: android.graphics.drawable.Drawable?)
    /** Telefonda kurulu olup bu tür dosyayı alan uygulamalar; Gmail, WhatsApp ve yapay zekâlar önde. */
    fun hedefler(c: Context, mime: String): List<Yer> = try { val m = c.packageManager; @Suppress("DEPRECATION") val l = m.queryIntentActivities(Intent(Intent.ACTION_SEND).setType(mime), 0).map { it.activityInfo }.filter { it.packageName in HEDEF && it.exported }.distinctBy { it.packageName }.sortedBy { HEDEF.indexOf(it.packageName) }; l.map { Yer(it.packageName, it.name, m.getApplicationLabel(it.applicationInfo).toString(), try { m.getApplicationIcon(it.applicationInfo) } catch (_: Exception) { null }) } } catch (_: Exception) { emptyList() }
    fun gonder(e: EvActivity, y: Yer, f: File, mime: String) { try { e.startActivity(CiktiSayfasi.gonderi(e, f, mime).setComponent(ComponentName(y.pk, y.sinif))) } catch (_: Exception) { CiktiSayfasi.paylas(e, f, mime) } }
    /** «Doğrudan gönder» sırası; uygulama yoksa boş döner. [yap]: dosyayı hazırlar. */
    fun sira(e: EvActivity, mime: String, yap: ((File) -> Unit) -> Unit): View? = siraYap(e, mime) { y -> yap { f -> e.sayfaKapat(); gonder(e, y, f, mime) } }
    /** Yazıyı seçilen uygulamaya verir; [yazi]: uygulamaya göre yazının hâli. */
    fun yaziSira(e: EvActivity, konu: String, yazi: (String) -> String): View? = siraYap(e, "text/plain") { y -> e.sayfaKapat(); try { e.startActivity(Intent(Intent.ACTION_SEND).setType("text/plain").setComponent(ComponentName(y.pk, y.sinif)).putExtra(Intent.EXTRA_SUBJECT, konu).putExtra(Intent.EXTRA_TEXT, yazi(y.pk))) } catch (_: Exception) { e.bilgi("${y.ad} açılamadı.") } }
    private fun siraYap(e: EvActivity, mime: String, sec: (Yer) -> Unit): View? { val t = e.t; val l = hedefler(e, mime); if (l.isEmpty()) return null; val s = t.satir().apply { gravity = Gravity.TOP }
        for (y in l) s.addView(t.sutun().apply { gravity = Gravity.CENTER_HORIZONTAL; background = t.basilir(0, 14); setPadding(t.dp(4), t.dp(8), t.dp(4), t.dp(8)); isHapticFeedbackEnabled = false; contentDescription = "${y.ad} ile gönder"; addView(ImageView(e).apply { setImageDrawable(y.simge) }, LinearLayout.LayoutParams(t.dp(44), t.dp(44))); addView(t.metin(y.ad, 12f, t.soluk).apply { gravity = Gravity.CENTER; maxLines = 1; ellipsize = TextUtils.TruncateAt.END; setPadding(0, t.dp(6), 0, 0) }, LinearLayout.LayoutParams(-1, -2)); setOnClickListener { sec(y) } }, LinearLayout.LayoutParams(t.dp(76), -2))
        return t.sutun().apply { addView(t.metin("Doğrudan gönder", 13f, t.soluk).apply { setPadding(0, t.dp(18), 0, t.dp(4)) }); addView(HorizontalScrollView(e).apply { isHorizontalScrollBarEnabled = false; addView(s) }) } }
}
