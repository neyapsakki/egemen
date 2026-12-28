package com.bilgin.egemen.ekran

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import android.os.Handler
import android.os.Looper
import com.bilgin.defter.Defter
import com.bilgin.defter.Kilit
import com.bilgin.defter.Metin
import com.bilgin.defter.Not
import com.bilgin.yaz.AnlamMotor
import java.nio.ByteBuffer
import java.util.concurrent.Executors

/** 1.0.39 — Notu anlamından bulma: «wifi kutusu nerede» → «modemin kutusu balkonda». Not değişince yalnız o not yeniden okunur; kilitli nota bakılmaz. */
object Anlam {
    val paket = Paket("anlam-1", "https://huggingface.co/onnx-community/embeddinggemma-300m-ONNX/resolve/5090578d9565bb06545b4552f76e6bc2c93e4a66/onnx/", listOf(
        Paket.D("https://raw.githubusercontent.com/neyapsakki/egemen/60048901c55419efc419509796b5c0fb69058d36/anlamheceler.txt", 2580150, "f7e62461df84fdabb13d6dd7c52bfcd0c397c9125840f3d76fac2bf873bd98ef"),
        Paket.D("model_q4.onnx", 519322, "ad1dfee81a70f7944b9b9d1cc6e48075b832881cf33fab2f2b248be78f3f0043"), Paket.D("model_q4.onnx_data", 196725760, "599962c3143b040de2dd05e5975be3e9091dd067cacc6a8f7186e3203bab9e02")))
    fun acik(c: Context) = Ayar(c).anlamAra && paket.hazirMi(c)
    /** Ölçüldü: doğru notun ortalaması 0,39, yanlışların en iyisi 0,30. */
    const val ESIK = .32f
    class Bulunan(val k: String, val puan: Float, val yazi: String)
    private class Kutu(c: Context) : SQLiteOpenHelper(c, "anlam.db", null, 1) { override fun onCreate(d: SQLiteDatabase) { d.execSQL("CREATE TABLE a (k TEXT NOT NULL, no INTEGER NOT NULL, iz TEXT NOT NULL, yazi TEXT NOT NULL, v BLOB NOT NULL, PRIMARY KEY (k, no))") }; override fun onUpgrade(d: SQLiteDatabase, e: Int, y: Int) {} }
    private var kutu: Kutu? = null; private fun db(c: Context) = (kutu ?: Kutu(c.applicationContext).also { kutu = it }).writableDatabase
    private val ana = Handler(Looper.getMainLooper()); private val sira = Executors.newSingleThreadExecutor { Thread(it, "egemen-anlam").apply { isDaemon = true; priority = Thread.MIN_PRIORITY + 1 } }; private var motor: AnlamMotor? = null; private var sayac = 0; @Volatile private var bekleyen = 0; @Volatile private var sorgu = false
    private fun ac(c: Context) = motor ?: AnlamMotor(paket.yer(c)).also { motor = it }
    private fun bosalt() { val k = ++sayac; ana.postDelayed({ sira.execute { if (k == sayac) { motor?.close(); motor = null } } }, 120_000) }
    private fun iz(n: Not) = "${n.surum}|${n.guncelleme}"
    /** Notun parçaları: paragraflar 600 harfe kadar birleşir, en çok 16 parça. */
    fun parcala(n: Not): List<String> { val r = ArrayList<String>(); val b = StringBuilder(); for (p in Metin.paragraflar(n.satirlar).map { it.metin.trim() }.filter { it.isNotEmpty() }) { if (b.isNotEmpty() && b.length + p.length > 600) { r.add(b.toString()); b.setLength(0) }; if (b.isNotEmpty()) b.append('\n'); b.append(p.take(1500)) }; if (b.isNotEmpty()) r.add(b.toString()); return if (r.isEmpty()) (if (n.baslik.isBlank()) emptyList() else listOf(n.baslik)) else r.take(16) }
    /** Değişen notları okur; arka arkaya çağrılırsa bir kez yapılır. */
    fun tazele(c0: Context, bekle: Long = 15_000) { val c = c0.applicationContext; if (!acik(c)) return; val no = ++bekleyen; ana.postDelayed({ if (no == bekleyen) sira.execute { try { yap(c) } catch (e: Throwable) { android.util.Log.w("EgemenAnlam", "okunamadı", e) }; bosalt() } }, bekle) }
    private fun yap(c: Context) { val d = db(c); val var_ = HashMap<String, String>(); d.rawQuery("SELECT k, iz FROM a WHERE no = 0", null).use { x -> while (x.moveToNext()) var_[x.getString(0)] = x.getString(1) }; val l = Defter.al(c).liste(); val dur = l.map { it.k }.toSet(); for (k in var_.keys - dur) d.delete("a", "k = ?", arrayOf(k)); var n = 0; val t = System.currentTimeMillis()
        for (x in l) { if (var_[x.k] == iz(x)) continue; val p = parcala(x); if (p.isEmpty()) { d.delete("a", "k = ?", arrayOf(x.k)); continue }; val v = p.map { ac(c).not(x.baslik, it) }; d.beginTransaction(); try { d.delete("a", "k = ?", arrayOf(x.k)); for ((i, y) in v.withIndex()) d.insert("a", null, ContentValues().apply { put("k", x.k); put("no", i); put("iz", iz(x)); put("yazi", p[i].take(400)); put("v", ByteBuffer.allocate(3072).also { b -> for (q in y) b.putFloat(q) }.array()) }); d.setTransactionSuccessful() } finally { d.endTransaction() }; n++; if (sorgu) { tazele(c, 3000); return } }
        if (n > 0) android.util.Log.i("EgemenAnlam", "$n not okundu, ${System.currentTimeMillis() - t} ms") }
    /** En yakın notlar, en yakını başta. Ana iplikte döner. */
    fun ara(c0: Context, soru: String, en: Int = 5, esik: Float = ESIK, son: (List<Bulunan>) -> Unit) { val c = c0.applicationContext; if (!acik(c) || soru.trim().length < 3) { son(emptyList()); return }; sorgu = true
        sira.execute { val r = try { sorgu = false; if (db(c).rawQuery("SELECT 1 FROM a LIMIT 1", null).use { !it.moveToNext() }) yap(c); val s = ac(c).soru(soru.trim()); val iyi = HashMap<String, Bulunan>(); val hep = HashMap<String, Bulunan>(); db(c).rawQuery("SELECT k, yazi, v FROM a", null).use { x -> val v = FloatArray(768); while (x.moveToNext()) { ByteBuffer.wrap(x.getBlob(2)).asFloatBuffer().get(v); var t = 0f; for (i in v.indices) t += v[i] * s[i]; val k = x.getString(0); if (t > (hep[k]?.puan ?: -1f)) hep[k] = Bulunan(k, t, x.getString(1)) } }; hep.values.filterTo(ArrayList()) { it.puan >= esik }.forEach { iyi[it.k] = it }
            if (iyi.isEmpty() && esik == ESIK && soru.trim().split(Regex("\\s+")).size <= 2 && hep.size > 1) { val l = hep.values.sortedByDescending { it.puan }; if (l[0].puan >= .22f && l[0].puan - l[1].puan >= .08f) iyi[l[0].k] = l[0] }      // tek sözcükte puanlar düşük kalır (ölçüldü: «wifi» → modem 0,26, ikincisi 0,10; «uçak» 0,17 – 0,15)
            iyi.values.filter { !Kilit.kilitli(c, it.k) && Defter.al(c).al(it.k)?.silindi == false }.sortedByDescending { it.puan }.take(en) } catch (e: Throwable) { android.util.Log.w("EgemenAnlam", "aranamadı", e); emptyList() }; bosalt(); ana.post { son(r) } } }
    fun birak(c: Context) { sira.execute { motor?.close(); motor = null; try { db(c).delete("a", null, null) } catch (_: Exception) {} } }
}
