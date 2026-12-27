package com.bilgin.egemen.ekran

import android.app.job.JobInfo
import android.app.job.JobParameters
import android.app.job.JobScheduler
import android.app.job.JobService
import android.content.ComponentName
import android.content.Context
import android.net.Uri
import android.provider.DocumentsContract
import com.bilgin.cikti.Belge
import com.bilgin.cikti.Markdown
import com.bilgin.defter.Defter
import com.bilgin.defter.Metin
import com.bilgin.defter.Satir
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.InputStream
import java.io.OutputStream
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.concurrent.Executors
import java.util.zip.ZipEntry
import java.util.zip.ZipInputStream
import java.util.zip.ZipOutputStream

/**
 * Yedek: notlar, resimleri, tablolar ve hatırlatmalar tek zip dosyasında. İçinde hem herkesin açabileceği dosyalar (.md, .xlsx, resimler) hem de geri alma için egemen.json vardır.
 * Kullanıcının seçtiği klasöre haftada bir yazılır; en yeni [DURAN] yedek durur, daha eskilerden yalnız Egemen'in kendi yazdıkları silinir.
 */
object Yedek {
    const val DURAN = 6; private const val IS = 4032; private const val HAFTA = 7 * 86400_000L; private val AD = Regex("^Egemen-yedek_\\d{4}-\\d{2}-\\d{2}(?:_\\d{4})?(?: \\(\\d+\\))?\\.zip$"); private val HV = Executors.newSingleThreadExecutor()
    class Ozet(val not: Int, val tablo: Int, val hatirlatma: Int, val resim: Int) { val yazi get() = listOf(not to "not", tablo to "tablo", hatirlatma to "hatırlatma", resim to "resim").filter { it.first > 0 }.joinToString(", ") { "${it.first} ${it.second}" }.ifEmpty { "yeni bir şey yok" } }

    fun yaz(c: Context, o: OutputStream): Ozet { val d = Defter.al(c); val not = d.tumu(); val tab = d.tablolar(); val h = Hatirlat.gruplar(c); val adlar = HashSet<String>(); var rs = 0
        fun ad(k: String, m: String, uz: String): String { val a = Belge.dosyaAdi(m); var i = 1; var x = "$k/$a.$uz"; while (!adlar.add(x.lowercase(Locale.ROOT))) x = "$k/$a ${++i}.$uz"; return x }
        ZipOutputStream(o).use { z -> fun koy(ad: String, f: (OutputStream) -> Unit) { z.putNextEntry(ZipEntry(ad)); f(z); z.closeEntry() }
            val tj = JSONArray(); for (t in tab) d.tabloAl(t.k)?.let { (a, ic) -> tj.put(JSONObject().put("k", t.k).put("ad", a).put("icerik", ic).put("ozet", t.ozet).put("sabit", t.sabit)) }
            koy("egemen.json") { it.write(JSONObject().put("surum", 1).put("an", System.currentTimeMillis()).put("notlar", JSONArray(not.map { n -> JSONObject().put("k", n.k).put("baslik", n.baslik).put("sabit", n.sabit).put("renk", n.renk).put("guncelleme", n.guncelleme).put("satirlar", JSONArray(n.satirlar.map { s -> s.json() })) }))
                .put("ogrenilen", Ogrenme.yedek(c)).put("tablolar", tj).put("hatirlatmalar", JSONArray(h.map { x -> JSONObject().put("metin", x.metin).put("ms", x.ms).put("tekrar", Hatirlat.kod(c, x) ?: "") })).toString().toByteArray()) }
            for (n in not) { val b = n.baslik.ifBlank { Metin.baslikCikar(n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin ?: "Adsız not") }; koy(ad("Notlar", b, "md")) { it.write(Markdown.yaz(Belge.nottan(n, n.guncelleme.take(16))).toByteArray()) }
                for (s in n.satirlar) if (s.tur == "dosya") { val f = Ekler.dosya(c, s); if (f.length() > 0 && adlar.add("ekler/" + f.name)) { koy("Ekler/" + f.name) { y -> f.inputStream().use { it.copyTo(y) } }; rs++ } } }
            for (i in 0 until tj.length()) { val t = tj.getJSONObject(i); val x = try { val b = java.io.ByteArrayOutputStream(); com.bilgin.tablo.Xlsx.yaz(com.bilgin.tablo.Kitap.coz(t.getString("icerik")), b); b.toByteArray() } catch (_: Exception) { null }; if (x != null) koy(ad("Tablolar", t.getString("ad"), "xlsx")) { it.write(x) } }
        }; return Ozet(not.size, tab.size, h.size, rs) }

    /** Yedekten geri alır: yalnız eksik olanı ekler, var olan hiçbir şeyi değiştirmez ya da silmez. Döner: eklenenler; dosya yedek değilse null. */
    fun geriAl(c: Context, i: InputStream): Ozet? { val d = Defter.al(c); var o: JSONObject? = null; val kl = File(c.filesDir, "ekler").apply { mkdirs() }; val gecici = ArrayList<Pair<File, File>>(); var rs = 0
        try { ZipInputStream(i).use { z -> while (true) { val e = z.nextEntry ?: break; if (e.name == "egemen.json") o = JSONObject(z.readBytes().toString(Charsets.UTF_8))
            else if (e.name.startsWith("Ekler/")) { val ad = e.name.removePrefix("Ekler/"); if (!Regex("[A-Za-z0-9_-]{1,80}\\.(?:jpg|pdf)").matches(ad)) continue; val f = File(kl, ad); if (f.length() == 0L) { val g = File(kl, "$ad.gecici"); g.outputStream().use { y -> z.copyTo(y) }; gecici.add(g to f) } } } } } catch (x: Exception) { if (o == null) { gecici.forEach { it.first.delete() }; return null } }
        val j = o?.takeIf { it.optInt("surum") > 0 && it.has("notlar") } ?: run { gecici.forEach { it.first.delete() }; return null }; for ((g, f) in gecici) if (g.renameTo(f)) rs++
        val iz = { b: String, l: List<Satir> -> Metin.sade(b + "\n" + l.filter { it.tur != "dosya" }.joinToString("\n") { it.metin }).trim() }; val var_ = d.tumu().map { iz(it.baslik, it.satirlar) }.toHashSet(); var nn = 0; val nl = j.getJSONArray("notlar")
        for (q in nl.length() - 1 downTo 0) { val n = nl.getJSONObject(q); val s = Satir.liste(n.getJSONArray("satirlar")).filter { it.tur != "dosya" || Ekler.dosya(c, it).length() > 0 }; val b = n.optString("baslik"); if (b.isBlank() && s.isEmpty() || !var_.add(iz(b, s))) continue; d.yedekten(n.getString("k"), b, s, n.optInt("renk"), n.optBoolean("sabit"), n.optString("guncelleme")); nn++ }
        val tv = d.tablolar().mapNotNull { d.tabloAl(it.k) }.toHashSet(); var tn = 0; val tl = j.optJSONArray("tablolar") ?: JSONArray(); for (q in 0 until tl.length()) { val t = tl.getJSONObject(q); val a = t.getString("ad") to t.getString("icerik"); if (!tv.add(a)) continue; val kt = try { com.bilgin.tablo.Kitap.coz(a.second) } catch (_: Exception) { continue }; d.tabloYaz(null, a.first, a.second, TabloEkrani.ozetle(kt), TabloEkrani.icerik(kt)); tn++ }
        val hv = Hatirlat.gruplar(c).map { it.metin + "|" + (Hatirlat.kod(c, it) ?: "").ifEmpty { it.ms.toString() } }.toHashSet(); var hn = 0; val hl = j.optJSONArray("hatirlatmalar") ?: JSONArray(); for (q in 0 until hl.length()) { val h = hl.getJSONObject(q); val t = h.optString("tekrar"); val ms = h.getLong("ms"); if (t.isEmpty() && ms < System.currentTimeMillis() || !hv.add(h.getString("metin") + "|" + t.ifEmpty { ms.toString() })) continue; Hatirlat.ekle(c, h.getString("metin"), ms, t.ifEmpty { null }); hn++ }
        j.optJSONObject("ogrenilen")?.let { x -> android.os.Handler(android.os.Looper.getMainLooper()).post { Ogrenme.geriAl(c, x) } }
        return Ozet(nn, tn, hn, rs) }

    // ---- seçilen klasöre
    fun ad(z: Long = System.currentTimeMillis()) = "Egemen-yedek_" + SimpleDateFormat("yyyy-MM-dd_HHmm", Locale.US).format(Date(z)) + ".zip"
    /** Döner: hata yazısı ya da null (oldu). Yazılan dosya geri okunup sağlam mı bakılır; eskiler ancak ondan sonra silinir. */
    fun klasore(c: Context): String? { val a = Ayar(c); val k = a.yedekYeri; if (k.isEmpty()) return "Klasör seçilmemiş."; val r = c.contentResolver; val g = File(c.cacheDir, "yedek.zip")
        try { val u = Uri.parse(k); val oz = g.outputStream().use { yaz(c, it) }; val kok = DocumentsContract.getTreeDocumentId(u); val yeni = DocumentsContract.createDocument(r, DocumentsContract.buildDocumentUriUsingTree(u, kok), "application/zip", ad()) ?: return "Klasöre yazılamadı."
            r.openOutputStream(yeni, "w")!!.use { y -> g.inputStream().use { it.copyTo(y) } }
            if (!saglam { r.openInputStream(yeni)!! }) { try { DocumentsContract.deleteDocument(r, yeni) } catch (_: Exception) {}; return "Yazılan yedek bozuk çıktı." }
            a.yedekSon = System.currentTimeMillis(); a.yedekOzet = oz.yazi; a.yedekHata = ""
            try { val l = ArrayList<Pair<String, String>>(); r.query(DocumentsContract.buildChildDocumentsUriUsingTree(u, kok), arrayOf(DocumentsContract.Document.COLUMN_DOCUMENT_ID, DocumentsContract.Document.COLUMN_DISPLAY_NAME), null, null, null)?.use { q -> while (q.moveToNext()) if (AD.matches(q.getString(1))) l.add(q.getString(1) to q.getString(0)) }
                for ((_, id) in l.sortedByDescending { it.first }.drop(DURAN)) DocumentsContract.deleteDocument(r, DocumentsContract.buildDocumentUriUsingTree(u, id)) } catch (_: Exception) {}
            return null
        } catch (_: SecurityException) { return "Klasöre izin kalmamış; yeniden seçin." } catch (x: Exception) { return "Yedek alınamadı. Klasör silinmiş ya da yer kalmamış olabilir." } finally { g.delete() } }
    fun saglam(ac: () -> InputStream): Boolean = try { ZipInputStream(ac()).use { z -> var v = false; while (true) { val e = z.nextEntry ?: break; val b = z.readBytes(); if (e.name == "egemen.json") v = JSONObject(b.toString(Charsets.UTF_8)).has("notlar") }; v } } catch (_: Exception) { false }
    fun simdi(c: Context, kendiliginden: Boolean = false, sonra: (String?) -> Unit) { val m = android.os.Handler(android.os.Looper.getMainLooper()); HV.execute { val h = if (kendiliginden && !gunuGeldi(Ayar(c).yedekSon, System.currentTimeMillis())) null else klasore(c.applicationContext);      // klasör seçilince hem düğme hem haftalık iş aynı anda uyanıyor: ikinci yedek alınmaz
        if (h != null) Ayar(c).yedekHata = h; m.post { sonra(h) } } }
    /** Haftalık iş; klasör yoksa kaldırılır. */
    fun kur(c: Context) { val s = c.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler; try { if (Ayar(c).yedekYeri.isEmpty()) s.cancel(IS) else if (s.allPendingJobs.none { it.id == IS }) s.schedule(JobInfo.Builder(IS, ComponentName(c, YedekServisi::class.java)).setPeriodic(86400_000L).setPersisted(true).build()) } catch (_: Exception) {} }
    fun gunuGeldi(son: Long, simdi: Long) = simdi - son > HAFTA - 6 * 3600_000L || son > simdi
}
class YedekServisi : JobService() {
    override fun onStartJob(p: JobParameters): Boolean { val a = Ayar(this); if (a.yedekYeri.isEmpty() || !Yedek.gunuGeldi(a.yedekSon, System.currentTimeMillis())) return false; Yedek.simdi(this, true) { jobFinished(p, false) }; return true }
    override fun onStopJob(p: JobParameters) = false
}
