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

/**
 * 215 (25.12.2026): Depo kendini güncellerken telefon «502» görüp sözünü kaybediyordu.
 * Artık 502 / 503 / 504 ve bağlantı kopmasında hata yazıp bırakılmaz: YenidenDeneme kararıyla
 * artan aralıklarla (üst sınır 60 sn) kendiliğinden yeniden denenir, bu sırada kullanıcıya
 * «Bağlanıyorum…» gösterilebilir (baglaniyor bağlantı noktası), konuşulan söz (istek gövdesi)
 * olduğu gibi korunur. Yeniden deneme kararı ayrı ve denenebilir: [YenidenDeneme].
 * Aynı iş iki kez yapılmasın diye her istek sabit bir istek_id taşır; yeniden denemede
 * AYNI istek_id gönderilir, sunucu (web.py v1_egemen) tekrarını tanır.
 */
object YenidenDeneme {
    const val EN_COK_BEKLEME_MS = 60_000L      // üst sınır: en çok 60 saniye
    private const val ILK_BEKLEME_MS = 1_000L
    private val YENIDEN_KODLAR = setOf(502, 503, 504)   // sunucu güncellenip yeniden açılıyordu

    /** deneme (0'dan başlar) için bekleme: 1, 2, 4, 8, 16, 32, 60, 60… saniye — her denemede artar, 60 sn'yi geçmez. */
    fun beklemeMs(deneme: Int): Long =
        (ILK_BEKLEME_MS * (1L shl deneme.coerceIn(0, 30))).coerceAtMost(EN_COK_BEKLEME_MS)

    /** Bu hata yüzünden yeniden denenir mi? */
    fun denenebilir(h: Throwable): Boolean = when {
        h is java.io.IOException -> true                       // bağlantı koptu, internet yok, sunucu kapandı
        h is DepoAg.Hata && h.kod in YENIDEN_KODLAR -> true    // 502 / 503 / 504: sunucu hazır değil
        else -> false                                          // 401, 400, kullanıcı iptali…: deneme anlamı yok
    }

    /** Karar: (yeniden dene mi, kaç ms bekle). hata null ise deneme yoktur. */
    fun karari(deneme: Int, h: Throwable?): Pair<Boolean, Long> =
        if (h == null) false to 0L else denenebilir(h) to beklemeMs(deneme)

    /**
     * Yeniden deneme döngüsü — sözün korunduğu yer: [bekleme] süresince [gonder] her denemede
     * AYNI istekId ve AYNI gövde (konuşulan söz: j, resim/ses) ile yeniden çağrılır; ne istek_id
     * ne gövde değiştiği için sunucu isteği aldıysa aynı iş iki kez yapılmaz, konuşulan söz
     * kaybolmaz. Hata «denenebilir» ise bekle(ms) beklenir ve döngü sürer; değilse aynen fırlatılır.
     * 219 M2: beklemelerin TOPLAMI 60 sn'yi geçmez (1, 2, 4, 8, 16… sonra kalan kadar); bütçe dolunca
     * son hata fırlatılır — bağlantı hiç gelmezse sonsuza kadar denenmez. 219 M3: [birak] true dönerse
     * (kullanıcı durdurduysa) beklemeden, yeniden denenmeden son hata fırlatılır.
     */
    fun <T> ko(gonder: (istekId: String, deneme: Int) -> T,
               bekle: (Long) -> Unit = { Thread.sleep(it) },
               baglaniyor: (() -> Unit)? = null,
               birak: (() -> Boolean)? = null): T {
        val istekId = java.util.UUID.randomUUID().toString()
        var deneme = 0
        var toplam = 0L                        // 219 M2: beklemelerin toplamı 60 sn'yi geçmez
        while (true) {
            try {
                return gonder(istekId, deneme)
            } catch (e: Exception) {
                val (dene, ms) = karari(deneme, e)
                if (!dene) throw e
                if (birak?.invoke() == true) throw e   // 219 M3: kullanıcı durdurduysa beklemeden, yeniden denenme
                val kalan = EN_COK_BEKLEME_MS - toplam
                if (kalan <= 0) throw e                // 219 M2: bütçe doldu — son hatayı fırlat
                val beklenecek = minOf(ms, kalan)     // 1, 2, 4, 8, 16… sonra kalan kadar (ör. 29 sn)
                deneme++
                baglaniyor?.invoke()          // «Bağlanıyorum…» — kullanıcı sözünü kaybetmez, durum görür
                bekle(beklenecek)
                toplam += beklenecek
            }
        }
    }
}

/** Depo ile konuşur. Hep arka planda; sonuç ana iş parçacığında döner. */
class DepoAg(private val a: Ayar) {
    class Hata(m: String, val kod: Int = 0) : Exception(m)
    private val hv = Executors.newCachedThreadPool()
    private val ana = Handler(Looper.getMainLooper())

    /** Yeniden deneme sırasında «Bağlanıyorum…» bununla gösterilir; servisi ekrana bağlar. */
    var baglaniyor: ((String) -> Unit)? = null

    private fun ac(yol: String, post: Boolean, tur: String, istekId: String): HttpURLConnection {
        if (!a.bagli) throw Hata("Depo'ya bağlı değil. Egemen ekran yardımcısı ayarından bağlayın.")
        val ayrac = if (yol.contains('?')) "&" else "?"
        return (URL(a.adres + "/v1/egemen/" + yol + ayrac + "istek_id=" + istekId).openConnection() as HttpURLConnection).apply {
            connectTimeout = 15000; readTimeout = 60000; requestMethod = if (post) "POST" else "GET"
            setRequestProperty("Authorization", "Bearer " + a.anahtar); setRequestProperty("Content-Type", tur); doOutput = post
        }
    }

    private fun cevap(c: HttpURLConnection): JSONObject {
        val kod = c.responseCode
        val t = (if (kod < 400) c.inputStream else c.errorStream)?.bufferedReader()?.readText() ?: ""
        val j = try { JSONObject(t) } catch (e: Exception) { throw Hata("Depo'dan beklenmeyen cevap geldi ($kod).", kod) }
        if (kod >= 400) throw Hata(j.optJSONObject("error")?.optString("message") ?: "Depo kabul etmedi ($kod).", kod)
        return j
    }

    /**
     * İş parçacığında çalıştırır. 502/503/504 ya da bağlantı koparsa YenidenDeneme.ko kararıyla
     * kendiliğinden yeniden dener: aralıklar artar (en çok 60 sn), her denemede AYNI istek_id ve
     * AYNI gövde (konuşulan söz) gönderilir — söz kaybolmaz, aynı iş iki kez yapılmaz.
     * Beklerken «Bağlanıyorum…» bildirilir.
     */
    private fun <T> calis(is_: (String) -> T, tamam: (T) -> Unit, hata: (String) -> Unit, birak: (() -> Boolean)? = null) {
        hv.execute {
            try {
                val r = YenidenDeneme.ko({ id, _ -> is_(id) },
                    bekle = { try { Thread.sleep(it) } catch (_: InterruptedException) { throw Hata("Bağlantı beklerken kesildi.") } },
                    baglaniyor = { ana.post { this.baglaniyor?.invoke("Bağlanıyorum…") } },
                    birak = birak)
                ana.post { tamam(r) }
            } catch (e: Exception) {
                val m = if (e is Hata) e.message!! else if (e is java.io.IOException) "Depo'ya ulaşılamadı. İnternete bakın." else "Beklenmedik hata: ${e.message}"
                ana.post { hata(m) }
            }
        }
    }

    fun al(yol: String, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({ cevap(ac(yol, false, "application/json", it)) }, tamam, hata)   // 219 M1: birinci söz yol; «it» istek kimliğiydi, adres yanlış olurdu

    /** Söz burada taşınır: gövde (j ve varsa resim/ses) yeniden denemede AYNEN aynı kalır, kaybolmaz. */
    fun yolla(yol: String, j: JSONObject, resim: Bitmap?, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({
        val c = ac(yol, true, "application/json", it)
        if (resim != null) j.put("resim", jpeg(resim))
        c.outputStream.use { o -> o.write(j.toString().toByteArray()) }
        cevap(c)
    }, tamam, hata)

    /** Ham ses (konuşulan söz): bayt değişmeden saklanır ve her denemede aynı istek_id ile yeniden gönderilir. */
    fun ham(yol: String, b: ByteArray, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({
        val c = ac(yol, true, "application/octet-stream", it)
        c.outputStream.use { o -> o.write(b) }
        cevap(c)
    }, tamam, hata)

    /** Satır satır JSON: «durum» satırları gelirken gösterilir, son satır cevaptır. dur=true olursa bağlantı kapatılır. */
    fun akis(yol: String, j: JSONObject, resim: Bitmap?, dur: AtomicBoolean, durum: (String) -> Unit, tamam: (JSONObject) -> Unit, hata: (String) -> Unit) = calis({
        val c = ac(yol, true, "application/json", it)
        if (resim != null) j.put("resim", jpeg(resim))
        c.outputStream.use { o -> o.write(j.toString().toByteArray()) }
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
    }, { if (!dur.get()) tamam(it) }, { if (!dur.get() && it.isNotEmpty()) hata(it) }, birak = { dur.get() })   // 219 M3: kullanıcı durdurduysa yeniden denenme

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
