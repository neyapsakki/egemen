package com.bilgin.egemen.ekran

import android.app.AlertDialog
import android.content.Context
import android.os.Handler
import android.os.Looper
import android.view.View
import android.widget.LinearLayout

/**
 * 1.0.50 — «Hangisi doğru yazıyor?»: tek söz hem telefonda hem internetten yazıya dökülür, ikisi yan yana gösterilir; kullanıcı doğrusuna dokunur.
 * Seçilenler sayılır; biri belirgin öne geçince mikrofon ona geçirilir. Ses saklanmaz.
 */
class SesDene(private val c: AyarActivity, private val t: Tema, private val bitti: () -> Unit) {
    private val ana = Handler(Looper.getMainLooper()); private val a = Ayar(c); private val p = c.getSharedPreferences("ses_dene", Context.MODE_PRIVATE)
    private lateinit var kutu: LinearLayout; private lateinit var d: AlertDialog; private var dinle: Dinleyici? = null; private var n = 0
    companion object { /** (telefon, internet) seçilme sayısına göre karar: true telefon, false internet, null daha belli değil. */ fun karar(tel: Int, net: Int): Boolean? = if (tel - net >= 2 && tel >= 2) true else if (net - tel >= 2 && net >= 2) false else null
        fun duz(s: String) = s.lowercase(java.util.Locale("tr", "TR")).replace(Regex("[^\\p{L}\\d]+"), " ").trim() }
    fun ac() { p.edit().clear().apply(); kutu = LinearLayout(c).apply { orientation = LinearLayout.VERTICAL; setPadding(t.dp(22), t.dp(8), t.dp(22), t.dp(8)) }
        d = AlertDialog.Builder(c, ZamanSayfasi.tema(t)).setTitle("Hangisi doğru yazıyor?").setView(android.widget.ScrollView(c).apply { addView(kutu) }).setNegativeButton("Kapat", null).create(); d.setOnDismissListener { n++; dinle?.dur(); dinle = null; bitti() }; d.show(); bas("Düğmeye basın, yanlış yazılan sözünüzü söyleyin: «Bana sun» gibi. Aynı sesinizi iki yolla yazacağım, doğrusuna dokunun.") }
    private fun yazi(m: String) = t.metin(m, 16f, t.yazi).apply { setPadding(0, t.dp(8), 0, t.dp(8)); setLineSpacing(0f, 1.15f) }
    private fun dugme(m: String, renk: Int = t.vurgu, f: () -> Unit) = t.metin(m, 17f, renk).apply { typeface = t.orta; contentDescription = m; setPadding(t.dp(14), t.dp(13), t.dp(14), t.dp(13)); background = t.basilir(t.girinti, 14); isHapticFeedbackEnabled = false; setOnClickListener { f() }; layoutParams = LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(8) } }
    private fun koy(vararg v: View) { kutu.removeAllViews(); v.forEach { kutu.addView(it) } }
    private fun bas(m: String) = koy(yazi(m), dugme("🎤  Konuş") { konus() })
    private fun konus() { if (dinle != null) return; val k = ++n; koy(yazi("Dinliyorum. Sözünüz bitince kendim anlarım."), dugme("Bitti") { dinle?.dur() })
        dinle = Dinleyici({ }, dosya = if (c.packageName.endsWith(".deneme")) java.io.File(c.filesDir, "soz.pcm").takeIf { it.exists() } else null) { ses, h -> ana.post { dinle = null; if (k != n) return@post; if (ses == null) bas(h.ifEmpty { "Bir şey duymadım, yeniden deneyelim." }) else coz(ses, k) } }.also { it.basla(8, ara = 1100) } }
    private fun coz(ses: ByteArray, k: Int) { koy(yazi("İkisi de yazıyor…")); var tel: String? = null; var net: String? = null; var telSn = 0L; var netSn = 0L; val b = android.os.SystemClock.elapsedRealtime(); val gecen = { android.os.SystemClock.elapsedRealtime() - b }
        fun bak() { if (k == n && tel != null && net != null) goster(tel!!, net!!, telSn, netSn) }
        SesModeli.arka { val x = SesModeli.ac(c, SesKaynagi.ipucular()); val m = try { var i = 0; while (i < ses.size) { x.ses(ses.copyOfRange(i, minOf(ses.size, i + 3200))); i += 3200 }; val y = x.bitir(); SesKaynagi.buyukle(c, ses, SesKaynagi.adDuzelt(x.iyilestir { false } ?: y)) } catch (_: Exception) { "" } finally { x.kapat() }; ana.post { telSn = gecen(); tel = m.trim(); bak() } }
        var dg: com.bilgin.yaz.DepoBaglansi? = null; fun verNet(m: String) { if (net == null) { net = SesKaynagi.adDuzelt(m).trim(); netSn = gecen(); dg?.kapat(); bak() } }
        var ilk = ""; val g = object : com.bilgin.yaz.DepoBaglansi.GeriCagri { override fun hazir() { ana.postDelayed({ dg?.bitir() }, 400) }; override fun canli(kesin: String, gecici: String) {}; override fun son(metin: String) { ilk = metin; ana.postDelayed({ verNet(ilk) }, 3000) }; override fun iyi(metin: String) = verNet(metin); override fun hata(mesaj: String) = verNet(ilk); override fun kapandi() = verNet(ilk); override fun sesGonderildi(baytSayisi: Int) {} }
        dg = com.bilgin.yaz.DepoBaglansi("ws" + a.adres.removePrefix("http"), a.anahtar, g, ana).also { it.baglan(); var i = 0; while (i < ses.size) { it.ses(ses.copyOfRange(i, minOf(ses.size, i + 3200))); i += 3200 } }; ana.postDelayed({ verNet(ilk) }, 12000) }
    private fun sn(ms: Long) = "%.1f sn".format(java.util.Locale("tr", "TR"), ms / 1000f)
    private fun goster(tel: String, net: String, ts: Long, ns: Long) { val bos = "(bir şey yazamadı)"
        if (net.isEmpty()) { koy(yazi("İnternetle yazılamadı; telefonda yazılan:"), yazi("«${tel.ifEmpty { bos }}»"), dugme("Yeniden dene") { konus() }); return }
        if (duz(tel) == duz(net)) { koy(yazi("İkisi de aynı yazdı:"), yazi("«$net»"), yazi("Yanlışsa mikrofonun sesi alması zayıf demektir; telefona yakın konuşup yeniden deneyin."), dugme("Yeniden dene") { konus() }); return }
        koy(yazi("Doğru olana dokunun:"), dugme("«${tel.ifEmpty { bos }}»") { sec(true) }.apply { contentDescription = "Telefonda: $tel" }, yazi("telefonda, ${sn(ts)}").apply { textSize = 13f; setTextColor(t.soluk) }, dugme("«$net»") { sec(false) }.apply { contentDescription = "İnternetle: $net" }, yazi("internetle, ${sn(ns)}").apply { textSize = 13f; setTextColor(t.soluk) }, dugme("İkisi de yanlış", t.soluk) { bas("Tamam, saymadım. Bir daha deneyelim.") }) }
    private fun sec(telefon: Boolean) { val ad = if (telefon) "tel" else "net"; p.edit().putInt(ad, p.getInt(ad, 0) + 1).apply(); val x = p.getInt("tel", 0); val y = p.getInt("net", 0); val s = "Telefon $x, internet $y doğru."
        when (val k = karar(x, y)) { null -> bas("$s Bir söz daha deneyelim."); else -> { val once = a.mikTelefonda; a.mikTelefonda = k; koy(yazi(s), yazi(if (k) "Bundan sonra mikrofon sizde hep telefonda yazacak." else "Bundan sonra internet varken internetle yazacak, yokken telefonda."), dugme("Tamam") { d.dismiss() }, dugme("Eskisi gibi kalsın", t.soluk) { a.mikTelefonda = once; d.dismiss() }) } } }
}
