package com.bilgin.egemen.ekran

import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.ServiceConnection
import android.os.Bundle
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.os.Message
import android.os.Messenger

/** 1.0.39 — İnternetsiz sohbet beyni (Gemma 4, Apache 2.0). İki boy: büyük olan bilgi ve hesapta belirgin daha doğru. Söz telefondan çıkmaz. Yalnız kullanıcı indirirse vardır. */
object Sohbet {
    val buyuk = Paket("sohbet-4", "https://huggingface.co/litert-community/gemma-4-E4B-it-litert-lm/resolve/b36a48015f01c40eb6f973fc4dd3b7e67d1f734e/", listOf(Paket.D("gemma-4-E4B-it.litertlm", 3486040064L, "5fe10535721076d52470ace26f54952b1648fbbaf5e56f707e5432a74dc5bd1d")))
    val kucuk = Paket("sohbet-2", "https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm/resolve/c6a1202a829ddd234650c1adaebfa7215c935c8b/", listOf(Paket.D("gemma-4-E2B-it.litertlm", 2481831936L, "3bbd6af6e175fec302cf1a0ebbbf13a0dd15a446215e20abec980042d9f27415")))
    /** Kurulu olan; ikisi de varsa büyüğü. */
    fun kurulu(c: Context) = listOf(buyuk, kucuk).firstOrNull { it.hazirMi(c) }
    fun acik(c: Context) = Ayar(c).sohbetBeyni && kurulu(c) != null
    fun bellek(c: Context) = android.app.ActivityManager.MemoryInfo().also { (c.getSystemService(Context.ACTIVITY_SERVICE) as android.app.ActivityManager).getMemoryInfo(it) }.totalMem
    private val ana = Handler(Looper.getMainLooper()); private var kapi: Messenger? = null; private var bag: ServiceConnection? = null; private var no = 0; private var bekleyen: Message? = null
    private var parca: ((String) -> Unit)? = null; private var son: ((String?) -> Unit)? = null; private var cevap = StringBuilder(); private var bc: Context? = null
    val calisiyor get() = son != null
    private val donus = Messenger(Handler(Looper.getMainLooper()) { m -> if (m.arg1 == no && son != null) when (m.what) { SohbetServisi.PARCA -> { bekci(SESSIZ_MS); cevap.append(m.data.getString("m")); parca?.invoke(cevap.toString()) }; SohbetServisi.BITTI -> bitir(cevap.toString().trim().ifEmpty { null }); SohbetServisi.HATA -> bitir(null) }; true })
    /** Beyin hiç cevap vermezse «Düşünüyorum…»da kalınmaz: süreç bırakılır, hazır kurallar sürer. */
    private const val ILK_MS = 60_000L; private const val SESSIZ_MS = 20_000L
    private val sustu = Runnable { if (son != null) { android.util.Log.w("EgemenSohbet", "cevap gelmedi, bırakıldı"); no++; bekleyen = null; birak(); bitir(cevap.toString().trim().ifEmpty { null }) } }
    private fun bekci(ms: Long) { ana.removeCallbacks(sustu); ana.postDelayed(sustu, ms) }
    private fun bitir(m: String?) { ana.removeCallbacks(sustu); val f = son; son = null; parca = null; ana.removeCallbacks(kapan); ana.postDelayed(kapan, 5 * 60_000L); f?.invoke(m) }
    private val kapan = Runnable { birak() }
    fun birak() { bag?.let { try { bc?.unbindService(it) } catch (_: Exception) {} }; bag = null; kapi = null }
    private fun bagla(c0: Context) { if (bag != null) return; val c = c0.applicationContext; bc = c
        val b = object : ServiceConnection { override fun onServiceConnected(n: ComponentName?, i: IBinder?) { android.util.Log.i("EgemenSohbet", "süreç bağlandı"); kapi = Messenger(i); bekleyen?.let { bekleyen = null; yolla(it) } }
            override fun onServiceDisconnected(n: ComponentName?) { android.util.Log.w("EgemenSohbet", "süreç düştü"); kapi = null; if (son != null) { val s = sonSoru; if (s != null && !yinelendi) { yinelendi = true; bekleyen = Message.obtain(s).apply { replyTo = donus } } else { birak(); bitir(null) } } } }      // süreç düştü: bir kez daha denenir (ekran kartı olmadıysa işlemciyle)
        bag = b; if (!c.bindService(Intent(c, SohbetServisi::class.java), b, Context.BIND_AUTO_CREATE)) { bag = null; bitir(null) } }
    private var sonSoru: Message? = null; private var yinelendi = false
    private fun yolla(m: Message) { try { kapi?.send(m) ?: run { bekleyen = m } } catch (_: Exception) { bekleyen = m } }
    /** Asistan açılırken çağrılır; ilk cevap beklemesin. */
    fun hazirla(c: Context) { if (!acik(c)) return; ana.removeCallbacks(kapan); ana.postDelayed(kapan, 5 * 60_000L); bagla(c); if (bekleyen == null) yolla(Message.obtain(null, SohbetServisi.HAZIRLA).apply { data = Bundle().apply { putString("sistem", com.bilgin.soz.Yorum.TALIMAT) } }) }
    /** [gecmis]: «S…» kullanıcı, «C…» cevap. [parca] o ana kadarki bütün yazıyı verir; [son] boşsa olmadı. */
    fun sor(c: Context, sistem: String, soru: String, gecmis: List<String> = emptyList(), kim: String = "", sicak: Double = .7, parca: (String) -> Unit = {}, son: (String?) -> Unit) {
        dur(); ana.removeCallbacks(kapan); no++; cevap = StringBuilder(); this.parca = parca; this.son = son; yinelendi = false
        val m = Message.obtain(null, SohbetServisi.SOR, no, 0).apply { replyTo = donus; data = Bundle().apply { putString("sistem", sistem); putString("soru", soru); putStringArrayList("gecmis", ArrayList(gecmis)); putString("kim", kim); putDouble("sicak", sicak) } }; sonSoru = Message.obtain(m); bekleyen = null; bekci(ILK_MS); bagla(c); yolla(m) }
    fun dur() { ana.removeCallbacks(sustu); if (son == null) return; son = null; parca = null; no++; bekleyen = null; try { kapi?.send(Message.obtain(null, SohbetServisi.DUR)) } catch (_: Exception) {}; ana.postDelayed(kapan, 5 * 60_000L) }

    /** Sesli okunacak yazı: yıldız, başlık, madde işareti ayıklanır. */
    fun duzle(y: String) = y.replace(Regex("(?m)^\\s*(?:[-*•]|#{1,6})\\s+"), "").replace(Regex("[*_`]{1,3}"), "").replace(Regex("[\\x{1F000}-\\x{1FAFF}\\x{2600}-\\x{27BF}\\x{FE0F}]"), "").replace(Regex("\\n{2,}"), "\n").trimStart()
    fun talimat(): String { val g = java.text.SimpleDateFormat("d MMMM yyyy EEEE, HH:mm", java.util.Locale("tr", "TR")).format(java.util.Date()); return """Sen Egemen'sin: kullanıcının telefonunda internetsiz çalışan yardımcısı. Türkçe, sade ve kısa cevap ver; en çok üç dört cümle. Madde işareti, yıldız, emoji kullanma; cevabın sesli okunacak.
Önce sorunun cevabını ver; hesap sorulursa sonucu söyle. Emin olmadığın sayıyı, tarihi, adı hiç yazma; «bunu kesin bilmiyorum» de, uydurma. Bugünün haberi, fiyatı, havası gibi güncel şeyleri bilemezsin; bunu söyle.
Telefonda iş yapamazsın: hatırlatma kuramaz, mesaj gönderemezsin. Böyle bir şey istenirse «Bunu anlayamadım, daha kısa söyler misiniz?» de; yaptım deme.
Şu an: $g.""" }
}
