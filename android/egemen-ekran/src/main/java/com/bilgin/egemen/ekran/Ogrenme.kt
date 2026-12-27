package com.bilgin.egemen.ekran

import android.content.Context
import com.bilgin.soz.Beceri
import com.bilgin.soz.Hatira
import com.bilgin.soz.Kapatici
import com.bilgin.soz.Sozluk
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/** 1.0.40 — Egemen'in kullanıcıdan öğrendikleri: düzeltmeler, ezberlenen işler, kapatılan reklamlar, kişisel sözlük. Hepsi yalnız bu telefonda durur; Ayarlar'dan görülür ve silinir. Ana iplikte kullanılır. */
object Ogrenme {
    private fun d(c: Context, ad: String) = File(c.applicationContext.filesDir, "ogrenme-$ad.json")
    private fun oku(c: Context, ad: String): List<JSONObject> = try { val f = d(c, ad); if (!f.exists()) emptyList() else JSONArray(f.readText()).let { a -> (0 until a.length()).map { a.getJSONObject(it) } } } catch (e: Exception) { android.util.Log.w("Egemen", "ogrenme $ad", e); emptyList() }
    private fun yaz(c: Context, ad: String, l: List<JSONObject>) { try { val f = d(c, ad); val g = File(f.path + ".yeni"); g.writeText(JSONArray(l).toString()); if (!g.renameTo(f)) { f.writeText(g.readText()); g.delete() } } catch (e: Exception) { android.util.Log.w("Egemen", "ogrenme $ad", e) } }
    private fun JSONObject.f(k: String, y: Float = -1f) = optDouble(k, y.toDouble()).toFloat()

    // ---- düzeltmeler
    private var h: Hatira? = null
    fun hatira(c: Context) = h ?: Hatira(oku(c, "duzeltme").map { Hatira.Cift(it.optString("s"), it.optString("d"), it.optInt("i", 1), it.optInt("k"), it.optLong("ms")) }).also { h = it }
    fun hatiraYaz(c: Context) = yaz(c, "duzeltme", hatira(c).hepsi.map { JSONObject().put("s", it.soz).put("d", it.dogru).put("i", it.iyi).put("k", it.kotu).put("ms", it.ms) })

    // ---- kapatmayı öğrendikleri
    private var k: Kapatici? = null
    fun kapatici(c: Context) = k ?: Kapatici(oku(c, "kapat").map { Kapatici.K(it.optString("p"), it.optString("id"), it.optString("y"), it.f("x"), it.f("yy"), it.optInt("n"), it.optInt("i", 1), it.optInt("k"), it.optLong("ms")) }).also { k = it }
    fun kapaticiYaz(c: Context) = yaz(c, "kapat", kapatici(c).hepsi.map { JSONObject().put("p", it.paket).put("id", it.kimlik).put("y", it.yazi).put("x", it.x.toDouble()).put("yy", it.y.toDouble()).put("n", it.say).put("i", it.iyi).put("k", it.kotu).put("ms", it.ms) })

    // ---- 1.0.42: uygulamaların gönder düğmesi (kullanıcı basınca öğrenilir)
    private var g: List<com.bilgin.soz.GonderDugme.K>? = null
    fun gonder(c: Context, p: String): com.bilgin.soz.GonderDugme.K? = gonderler(c).firstOrNull { it.paket == p }
    private fun gonderler(c: Context) = g ?: oku(c, "gonder").map { com.bilgin.soz.GonderDugme.K(it.optString("p"), it.optString("id"), it.optString("y"), it.f("x"), it.f("yy")) }.also { g = it }
    fun gonderKoy(c: Context, k: com.bilgin.soz.GonderDugme.K?, p: String) { val l = gonderler(c).filter { it.paket != p } + listOfNotNull(k); g = l; yaz(c, "gonder", l.map { JSONObject().put("p", it.paket).put("id", it.kimlik).put("y", it.yazi).put("x", it.dx.toDouble()).put("yy", it.dy.toDouble()) }) }

    // ---- ezberlenen işler
    private var b: List<Beceri.Is>? = null
    fun isler(c: Context): List<Beceri.Is> = b ?: oku(c, "is").mapNotNull { try { Beceri.Is(it.getString("ad"), it.getJSONArray("l").let { a -> (0 until a.length()).map { i -> a.getJSONObject(i).let { o -> Beceri.Adim(Beceri.Tur.valueOf(o.getString("t")), o.optString("p"), o.optString("id"), o.optString("y"), o.optString("s"), o.f("x"), o.f("yy"), o.optString("m"), o.optBoolean("d")) } } }, it.optInt("n"), it.optLong("ms")) } catch (_: Exception) { null } }.also { b = it }
    fun isKoy(c: Context, i: Beceri.Is) = islerYaz(c, isler(c).filter { Komut.duz(it.ad) != Komut.duz(i.ad) } + i)
    fun isSil(c: Context, i: Beceri.Is) = islerYaz(c, isler(c) - i)
    private fun islerYaz(c: Context, l: List<Beceri.Is>) { b = l; yaz(c, "is", l.map { x -> JSONObject().put("ad", x.ad).put("n", x.kez).put("ms", x.ms).put("l", JSONArray(x.adimlar.map { JSONObject().put("t", it.tur.name).put("p", it.paket).put("id", it.kimlik).put("y", it.yazi).put("s", it.sinif).put("x", it.x.toDouble()).put("yy", it.y.toDouble()).put("m", it.metin).put("d", it.degisir) })) }) }

    // ---- kişisel sözlük
    private var s: List<Sozluk.Ad>? = null
    @Synchronized fun sozluk(c: Context): List<Sozluk.Ad> = s ?: oku(c, "sozluk").map { Sozluk.Ad(it.optString("ad"), it.optJSONArray("d")?.let { a -> (0 until a.length()).map { i -> a.getString(i) } } ?: emptyList()) }.also { s = it }
    fun sozlukYaz(c: Context, l: List<Sozluk.Ad>) { synchronized(this) { s = l; yaz(c, "sozluk", l.map { JSONObject().put("ad", it.ad).put("d", JSONArray(it.duyulan)) }) }; SesKaynagi.yenile(c) }

    private val AD = listOf("duzeltme", "kapat", "gonder", "is", "sozluk")
    /** Yedeğe konur, yedekten geri alınır. */
    fun yedek(c: Context) = JSONObject().apply { for (a in AD) put(a, JSONArray(oku(c, a))) }
    fun geriAl(c: Context, o: JSONObject) { for (a in AD) o.optJSONArray(a)?.let { x -> if (oku(c, a).isEmpty() && x.length() > 0) yaz(c, a, (0 until x.length()).map { x.getJSONObject(it) }) }; h = null; k = null; g = null; b = null; synchronized(this) { s = null }; SesKaynagi.yenile(c) }
}
