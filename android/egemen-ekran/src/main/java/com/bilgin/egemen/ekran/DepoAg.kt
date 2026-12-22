package com.bilgin.egemen.ekran

import android.graphics.Bitmap
import android.os.Handler
import android.os.Looper
import android.util.Base64
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean

/** Depo ile konuşur. Hep arka planda; sonuç ana iş parçacığında döner. */
class DepoAg(private val a: Ayar) {
    class Hata(m: String) : Exception(m)
    private val hv = Executors.newCachedThreadPool()
    private val ana = Handler(Looper.getMainLooper())

    private fun ac(yol: String, post: Boolean, tur: String): HttpURLConnection {
        if (!a.bagli) throw Hata("Depo'ya bağlı değil. Egemen ekran yardımcısı ayarından bağlayın.")
        return (URL(a.adres + "/v1/egemen/" + yol).openConnection() as HttpURLConnection).apply {
            connectTimeout = 15000; readTimeout = 60000; requestMethod = if (post) "POST" else "GET"
            setRequestProperty("Authorization", "Bearer " + a.anahtar); setRequestProperty("Content-Type", tur); doOutput = post
        }
    }

    private fun cevap(c: HttpURLConnection): JSONObject {
        val kod = c.responseCode
        val t = (if (kod < 400) c.inputStream else c.errorStream)?.bufferedReader()?.readText() ?: ""
        val j = try { JSONObject(t) } catch (e: Exception) { throw Hata("Depo'dan beklenmeyen cevap geldi ($kod).") }
        if (kod >= 400) throw Hata(j.optJSONObject("error")?.optString("message") ?: "Depo kabul etmedi ($kod).")
        return j
    }

    private fun <T> calis(is_: () -> T, tamam: (T) -> Unit, hata: (String) -> Unit) {
        hv.execute {
            try { val r = is_(); ana.post { tamam(r) } } catch (e: Exception) {
                val m = if (e is Hata) e.message!! else if (e is java.io.IOException) "Depo'ya ulaşılamadı. İnternete bakın." else "Beklenmedik hata: ${e.message}"
                ana.post { hata(m) }
            }
        }
    }

    fun al(yol: String, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({ cevap(ac(yol, false, "application/json")) }, tamam, hata)

    fun yolla(yol: String, j: JSONObject, resim: Bitmap?, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({
        if (resim != null) j.put("resim", jpeg(resim))
        val c = ac(yol, true, "application/json"); c.outputStream.use { it.write(j.toString().toByteArray()) }; cevap(c)
    }, tamam, hata)

    fun ham(yol: String, b: ByteArray, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({
        val c = ac(yol, true, "application/octet-stream"); c.outputStream.use { it.write(b) }; cevap(c)
    }, tamam, hata)

    /** Satır satır JSON: «durum» satırları gelirken gösterilir, son satır cevaptır. dur=true olursa bağlantı kapatılır. */
    fun akis(yol: String, j: JSONObject, resim: Bitmap?, dur: AtomicBoolean, durum: (String) -> Unit, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({
        if (resim != null) j.put("resim", jpeg(resim))
        val c = ac(yol, true, "application/json"); c.outputStream.use { it.write(j.toString().toByteArray()) }
        if (c.responseCode >= 400) cevap(c)
        var son: JSONObject? = null
        c.inputStream.bufferedReader().useLines { l ->
            for (s in l) {
                if (dur.get()) { c.disconnect(); throw Hata("") }
                if (s.isBlank()) continue
                val o = JSONObject(s)
                if (o.has("durum") && o.length() == 1) { val m = o.getString("durum"); if (m.isNotEmpty()) ana.post { if (!dur.get()) durum(m) } } else son = o
            }
        }
        val s = son ?: throw Hata("Cevap yarım kaldı. Yeniden deneyin.")
        if (s.has("hata")) throw Hata(s.getString("hata"))
        s
    }, { if (!dur.get()) tamam(it) }, { if (!dur.get() && it.isNotEmpty()) hata(it) })

    companion object {
        fun kod(s: String): String = URLEncoder.encode(s, "UTF-8")
        fun jpeg(b: Bitmap): String {
            val en = 1600f / maxOf(b.width, b.height)
            val k = if (en < 1f) Bitmap.createScaledBitmap(b, (b.width * en).toInt(), (b.height * en).toInt(), true) else b
            val o = ByteArrayOutputStream(); k.compress(Bitmap.CompressFormat.JPEG, 82, o)
            return Base64.encodeToString(o.toByteArray(), Base64.NO_WRAP)
        }
    }
}
