package com.bilgin.yaz

import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import okio.ByteString
import java.util.concurrent.TimeUnit
import org.json.JSONObject

/**
 * Depo ses tanıma bağlantısı: wss://<depo>/ws/ses?bicim=pcm&komut=1&iyilestir=1
 * Authorization başlığı: «Bearer» <anahtar> (HTTP standardı; düzeltildi).
 *
 * OkHttp bu sınıftan bağımsız kendi iş parçacığında çalışır; tüm geri çağrılar
 * [iplik] üzerinden ana iş parçacığına (Handler) post edilir, böylece kullanıcı
 * arayüzüne dokunan Oturum/EgemenServis tek parçacığından güvenle çalışır (M4).
 */
class DepoBaglansi(
    val adres: String,          // wss://... taban, /ws/ses eklenir
    val anahtar: String,
    private val geri: GeriCagri,
    private val iplik: android.os.Handler = android.os.Handler(android.os.Looper.getMainLooper()),
) {
    interface GeriCagri {
        fun hazir()
        fun canli(kesin: String, gecici: String)
        fun son(metin: String)
        fun iyi(metin: String)
        fun ara(metin: String) {}
        fun hata(mesaj: String)
        fun kapandi()
        fun sesGonderildi(baytSayisi: Int)   // istatistik / tampon
    }

    private var webSocket: WebSocket? = null
    /** Doğru anlaması için: ekranda yazan adlar. Bağlanınca bir kez gönderilir. */
    @Volatile var baglam: () -> String = { "" }
    @Volatile var acikMi = false; private set

    /** Bağlanmadan önce konuşulanlar burada tutulur, hazır olunca gönderilir (M2). */
    private val tampon = ArrayDeque<ByteArray>()
    private val kilit = Any()

    private val istemci: OkHttpClient = OkHttpClient.Builder()
        .readTimeout(0, TimeUnit.MILLISECONDS)
        .pingInterval(15, TimeUnit.SECONDS)
        .build()

    fun tamponSayisi(): Int = synchronized(kilit) { tampon.size }

    fun baglan() {
        val url = adres.trimEnd('/') + "/ws/ses?bicim=pcm&komut=1&iyilestir=1"
        val istek = Request.Builder()
            .url(url)
            .header("Authorization", "Bearer $anahtar")
            .build()
        webSocket = istemci.newWebSocket(istek, dinleyici)
        // M5: düğmeye basınca mikrofon hemen açılır (Oturum), ama bağlantı
        // «hazir» diyene kadar sesler tamponda bekler; acikMi yalnız o zaman olur.
    }

    fun kapat() {
        acikMi = false
        webSocket?.close(1000, null)
        webSocket = null
        synchronized(kilit) { tampon.clear() }
    }

    /**
     * Uygulama sesi ikili ileti olarak: 16000 Hz, tek kanal, 16 bit PCM,
     * 100 ms = 1600 örnek = 3200 bayt. Hazır değilse tampona atılır (M2, M3).
     */
    fun ses(pcm: ByteArray) {
        if (!acikMi) {
            synchronized(kilit) { tampon.addLast(pcm) }
            return
        }
        val w = webSocket ?: return
        // ByteArray -> ByteString: okio 3.x uyumlu
        w.send(ByteString.of(*pcm))
    }

    fun bitir() {
        webSocket?.send("{\"t\":\"bitir\"}")
    }

    private val dinleyici = object : WebSocketListener() {
        override fun onOpen(webSocket: WebSocket, response: Response) {
            (try { baglam() } catch (_: Exception) { "" }).takeIf { it.isNotBlank() }?.let { webSocket.send(JSONObject().put("t", "baglam").put("metin", it.takeLast(300)).toString()) }
            // sunucu {"t":"hazir"} gönderene kadar konuşulanlar tamponda kalır
        }

        override fun onMessage(webSocket: WebSocket, text: String) {
            val o = try { JSONObject(text) } catch (e: Exception) { return }
            when (o.optString("t")) {
                "hazir" -> {
                    // M5: «hazir» gelince dinleme durumu açılır
                    acikMi = true
                    iplik.post { geri.hazir() }
                    // tampondaki parçaları sırayla gönder
                    val listede: List<ByteArray> = synchronized(kilit) {
                        val l = tampon.toList(); tampon.clear(); l
                    }
                    listede.forEach {
                        webSocket.send(ByteString.of(*it))
                    }
                }
                "canli" -> iplik.post { geri.canli(o.optString("kesin"), o.optString("gecici")) }
                "son" -> iplik.post { geri.son(o.optString("metin")) }
                "iyi" -> iplik.post { geri.iyi(o.optString("metin")) }
                "hata" -> iplik.post { geri.hata(o.optString("hata")) }
            }
        }

        override fun onMessage(webSocket: WebSocket, bytes: ByteString) { /* beklenmiyor */ }

        override fun onClosing(webSocket: WebSocket, code: Int, reason: String) {
            // sunucu bitirildikten sonra bağlantıyı kapatır (M5)
            webSocket.close(1000, null)
            iplik.post { geri.kapandi() }
        }

        override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
            acikMi = false
            iplik.post { geri.kapandi() }
        }

        override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
            acikMi = false
            iplik.post { geri.hata("Bağlantı kurulamadı") }
            iplik.post { geri.kapandi() }
        }
    }
}
