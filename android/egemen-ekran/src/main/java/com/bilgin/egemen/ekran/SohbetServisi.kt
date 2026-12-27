package com.bilgin.egemen.ekran

import android.app.Service
import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.HandlerThread
import android.os.IBinder
import android.os.Looper
import android.os.Message
import android.os.Messenger
import android.os.Process
import com.google.ai.edge.litertlm.Backend
import com.google.ai.edge.litertlm.Content
import com.google.ai.edge.litertlm.Contents
import com.google.ai.edge.litertlm.Conversation
import com.google.ai.edge.litertlm.ConversationConfig
import com.google.ai.edge.litertlm.Engine
import com.google.ai.edge.litertlm.EngineConfig
import com.google.ai.edge.litertlm.MessageCallback
import com.google.ai.edge.litertlm.SamplerConfig
import com.google.ai.edge.litertlm.ExperimentalFlags
import java.io.File
import com.google.ai.edge.litertlm.Message as Soz

/**
 * 1.0.39 — Sohbet beyni ayrı süreçte çalışır: belleği çok yer, telefon onu kapatırsa ya da çökerse alarm, mikrofon ve notlar etkilenmez.
 * Kimse bağlı değilken süreç kapanır, bellek geri verilir.
 */
class SohbetServisi : Service() {
    private val is_ by lazy { HandlerThread("egemen-sohbet").apply { start() } }; private val arka by lazy { Handler(is_.looper) }
    private var motor: Engine? = null; private var konusma: Conversation? = null; private var kimlik = ""; @Volatile private var no = 0
    private fun kayit() = getSharedPreferences("sohbet_surec", 0)
    private val kapi = Messenger(Handler(Looper.getMainLooper()) { m -> val b = m.data; val k = m.replyTo; val m0 = b.getString("sistem"); val n0 = m.arg1      // iş arkada yapılırken ileti geri alınıp sıfırlanır; değerler burada okunur
        when (m.what) { HAZIRLA -> arka.post { try { val e = ac(); m0?.let { hazirKalip(e, it) } } catch (e: Throwable) { android.util.Log.w("EgemenSohbet", "hazırlanamadı", e) } }
            SOR -> { no = n0; dur(); arka.post { sor(n0, b, k) } }; DUR -> { no = -1; dur() } }; true })
    override fun onBind(i: Intent?): IBinder = kapi.binder
    override fun onUnbind(i: Intent?): Boolean { Process.killProcess(Process.myPid()); return false }      // bellek hemen boşalsın
    private fun dur() { try { konusma?.cancelProcess() } catch (_: Throwable) {} }
    /** Ekran kartı hızlıdır ama her telefonda çalışmaz: denerken süreç düşerse bir daha denenmez, işlemciyle sürer. */
    @OptIn(com.google.ai.edge.litertlm.ExperimentalApi::class)
    private fun ac(): Engine { motor?.let { return it }; android.util.Log.i("EgemenSohbet", "açılıyor, kart_olmaz=${kayit().getBoolean("kart_olmaz", false)}"); try { ExperimentalFlags.enableSpeculativeDecoding = true } catch (_: Throwable) {}      // küçük taslakla hızlı yazma: üretici ölçümünde ekran kartında yaklaşık iki kat
        val y = Sohbet.kurulu(this)!!.let { File(it.yer(this), it.ilkAd).path }; val t = android.os.SystemClock.uptimeMillis(); val p = kayit(); val kart = !p.getBoolean("kart_olmaz", false)
        if (kart) { p.edit().putBoolean("kart_olmaz", true).commit(); try { return Engine(EngineConfig(y, Backend.GPU(), maxNumTokens = BOY, cacheDir = cacheDir.path)).also { it.initialize(); motor = it; android.util.Log.i("EgemenSohbet", "ekran kartıyla açıldı %d ms".format(android.os.SystemClock.uptimeMillis() - t)) } } catch (e: Throwable) { android.util.Log.w("EgemenSohbet", "ekran kartı olmadı", e) } }
        return Engine(EngineConfig(y, Backend.CPU(minOf(4, Runtime.getRuntime().availableProcessors())), maxNumTokens = BOY, cacheDir = cacheDir.path)).also { it.initialize(); motor = it; android.util.Log.i("EgemenSohbet", "işlemciyle açıldı %d ms".format(android.os.SystemClock.uptimeMillis() - t)) } }
    /** Değişmeyen talimat bir kez okunur, saklanır; her soruda kopyasıyla sürülür. Böylece her sözde birkaç saniye yeniden okunmaz. */
    private var kalip: Conversation? = null; private var kalipSoz = ""
    private fun hazirKalip(e: Engine, sistem: String): Conversation? { if (kalipSoz == sistem) return kalip; kalip?.close(); kalip = null; kalipSoz = sistem; val t = android.os.SystemClock.uptimeMillis()
        try { kalip = e.createConversation(ConversationConfig(systemInstruction = Contents.of(sistem), samplerConfig = SamplerConfig(1, .95, .1), prefillPrefaceOnInit = true)); android.util.Log.i("EgemenSohbet", "talimat hazır %d ms".format(android.os.SystemClock.uptimeMillis() - t)) } catch (x: Throwable) { android.util.Log.w("EgemenSohbet", "talimat saklanamadı", x) }; return kalip }
    private fun sor(n: Int, b: Bundle, k: Messenger) { fun yolla(ne: Int, m: String) = try { k.send(Message.obtain(null, ne, n, 0).apply { data = Bundle().apply { putString("m", m) } }) } catch (_: Exception) {}
        if (n != no) return; try { val e = ac(); if (n != no) return; val kim = b.getString("kim") ?: ""; val t0 = android.os.SystemClock.uptimeMillis()
            if (konusma == null || kim.isEmpty() || kim != kimlik) { konusma?.close(); konusma = null
                val tek = kim.isEmpty() && b.getStringArrayList("gecmis").isNullOrEmpty(); konusma = (if (tek) try { hazirKalip(e, b.getString("sistem") ?: "")?.clone() } catch (x: Throwable) { android.util.Log.w("EgemenSohbet", "kopya", x); null } else null) ?: e.createConversation(ConversationConfig(systemInstruction = Contents.of(b.getString("sistem") ?: ""), initialMessages = (b.getStringArrayList("gecmis") ?: arrayListOf()).map { if (it.startsWith("S")) Soz.user(it.drop(1)) else Soz.model(it.drop(1)) }, samplerConfig = SamplerConfig(40, .95, b.getDouble("sicak", .7)))); kimlik = kim }
            val bekle = java.util.concurrent.CountDownLatch(1); var ilk = 0L; var harf = 0; var hata: Throwable? = null
            konusma!!.sendMessageAsync(b.getString("soru") ?: "", object : MessageCallback {
                override fun onMessage(message: Soz) { val y = message.contents.contents.filterIsInstance<Content.Text>().joinToString("") { it.text }; if (y.isEmpty()) return; if (ilk == 0L) { ilk = android.os.SystemClock.uptimeMillis(); if (!kayit().getBoolean("kart_oldu", false) && motor != null) kayit().edit().putBoolean("kart_oldu", true).apply() }; harf += y.length; if (n == no) yolla(PARCA, y) }
                override fun onDone() { bekle.countDown() }
                override fun onError(throwable: Throwable) { hata = throwable; bekle.countDown() } })
            bekle.await(); val s = android.os.SystemClock.uptimeMillis(); if (kayit().getBoolean("kart_olmaz", false) && motor?.engineConfig?.backend is Backend.GPU && ilk > 0) kayit().edit().putBoolean("kart_olmaz", false).commit()
            android.util.Log.i("EgemenSohbet", "ilk söz %d ms, %d harf, %.0f harf/sn".format(ilk - t0, harf, harf * 1000.0 / maxOf(1L, s - ilk))); if (n != no) { konusma?.close(); konusma = null; return }
            if (hata != null && harf == 0) { konusma?.close(); konusma = null; throw hata!! }; yolla(BITTI, "")
        } catch (e: Throwable) { android.util.Log.w("EgemenSohbet", "cevap", e); if (n == no) yolla(HATA, e.message ?: "") } }
    companion object { const val HAZIRLA = 1; const val SOR = 2; const val DUR = 3; const val PARCA = 11; const val BITTI = 12; const val HATA = 13; private const val BOY = 4096 }
}
