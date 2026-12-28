package com.bilgin.egemen.ekran

import android.app.Activity
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.WindowInsets
import android.view.WindowManager
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import com.bilgin.defter.Defter
import com.bilgin.defter.Paragraf

/** Başka uygulamadan paylaşılan sesli mesaj: bulunulan uygulamadan çıkmadan alttan açılan sayfada yazısı görünür. */
class SesliMesajActivity : Activity() {
    private lateinit var t: Tema; private lateinit var ust: TextView; private lateinit var yazi: TextView; private lateinit var alt: LinearLayout; private lateinit var kay: ScrollView
    private var l = emptyList<Uri>(); @Volatile private var dur = false; private var basladi = false; private var metin = ""
    override fun onCreate(b: Bundle?) { super.onCreate(b); t = Tema.sec(this); SesKaynagi.hazirla(this); val i = intent
        @Suppress("DEPRECATION") run { l = (if (i.action == Intent.ACTION_SEND_MULTIPLE) i.getParcelableArrayListExtra<Uri>(Intent.EXTRA_STREAM) ?: emptyList() else listOfNotNull(i.getParcelableExtra<Uri>(Intent.EXTRA_STREAM))).filter { it.scheme == "content" }.take(10) }; if (l.isEmpty()) { finish(); return }
        val s = t.sutun().apply { background = t.kutu(t.yuzey, 24); isClickable = true; setPadding(t.dp(22), t.dp(20), t.dp(22), t.dp(20)) }
        s.addView(t.satir().apply { addView(t.metin(if (l.size > 1) "${l.size} sesli mesaj" else "Sesli mesaj", 21f, tip = t.baslikYazi), LinearLayout.LayoutParams(0, -2, 1f)); addView(t.simge(R.drawable.eg_kapat, t.soluk, "Kapat", 40, 9) { finish() }) }); ust = t.metin("Ses okunuyor…", 13f, t.soluk).apply { setPadding(0, t.dp(2), 0, t.dp(12)) }; s.addView(ust)
        yazi = t.metin("", 17f).apply { setLineSpacing(0f, 1.3f); setTextIsSelectable(true); contentDescription = null }; kay = object : ScrollView(this) { override fun onMeasure(w: Int, h: Int) = super.onMeasure(w, View.MeasureSpec.makeMeasureSpec((resources.displayMetrics.heightPixels * .5f).toInt(), View.MeasureSpec.AT_MOST)) }.apply { isVerticalScrollBarEnabled = false; addView(yazi) }; s.addView(kay); alt = t.sutun().apply { setPadding(0, t.dp(16), 0, 0) }; s.addView(alt)
        setContentView(FrameLayout(this).apply { setBackgroundColor(0x66000000); contentDescription = "Kapat"; setOnClickListener { finish() }; addView(s, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM).apply { setMargins(t.dp(8), t.dp(40), t.dp(8), t.dp(8)) }); setOnApplyWindowInsetsListener { v, x -> if (Build.VERSION.SDK_INT >= 30) { val q = x.getInsets(WindowInsets.Type.systemBars()); v.setPadding(q.left, q.top, q.right, q.bottom) }; x } })
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); SesModeli.izle = { hal() }; hal() }
    override fun onDestroy() { super.onDestroy(); dur = true; SesModeli.izle = null }
    private fun hal() { if (isFinishing || basladi) return; if (SesModeli.hazirMi(this)) { basladi = true; basla(); return }
        ust.text = if (SesModeli.suruyor) "Ses tanıma iniyor. " + SesModeli.durum else SesModeli.durum.ifEmpty { "Ses tanıma telefona bir kez iner (${SesModeli.BOYUT / 1000000} MB); sonra internet gerekmez." }; alt.removeAllViews(); if (!SesModeli.suruyor) alt.addView(t.dugme("İndir ve yazıya dök", true) { SesModeli.indir(this) }, LinearLayout.LayoutParams(-1, -2)) }
    private fun basla() { alt.removeAllViews(); val c = applicationContext; Thread {
        val bitti = ArrayList<String>(); var hata = ""
        for ((k, u) in l.withIndex()) { val on = if (l.size > 1) "${k + 1}/${l.size} · " else ""; try { val y = SesDosya.yazi(c, u, { dur }) { m, yz -> runOnUiThread { if (!isFinishing) { ust.text = on + if (yz > 100) "Yanlışlar düzeltiliyor…" else "Yazılıyor, yüzde $yz"; goster((bitti + m).joinToString("\n\n")) } } } ?: return@Thread; if (y.isNotBlank()) bitti.add(y) } catch (x: SesDosya.Olmadi) { hata = x.message!! } catch (x: Throwable) { android.util.Log.w("Egemen", "sesli mesaj", x); hata = "Bu ses yazıya dökülemedi." } }
        runOnUiThread { if (!isFinishing) son(bitti.joinToString("\n\n"), hata) } }.start() }
    private fun goster(m: String) { if (m == metin) return; metin = m; val dipte = !kay.canScrollVertically(1); yazi.text = m; if (dipte) kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
    private fun son(m: String, hata: String) { window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); goster(m); kay.post { kay.scrollTo(0, 0) }; ust.text = hata.ifEmpty { if (m.isBlank()) "Anlaşılır bir söz bulamadım." else "Telefonunuzda yazıldı, ses hiçbir yere gönderilmedi." }; alt.removeAllViews(); if (m.isBlank()) return
        alt.addView(t.satir().apply { addView(t.dugme("Nota kaydet", true) { v -> val n = Defter.al(this@SesliMesajActivity).yeni("Sesli mesaj, " + java.text.SimpleDateFormat("d MMMM HH:mm", java.util.Locale("tr")).format(java.util.Date()), m.split("\n").filter { it.isNotBlank() }.map { Paragraf(it) }); com.bilgin.defter.Esitleme.kur(applicationContext); v.text = "Notu aç"; v.setOnClickListener { startActivity(Intent(this@SesliMesajActivity, EvActivity::class.java).putExtra("ac", "not").putExtra("k", n.k).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); finish() } }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(10) })
            addView(t.dugme("Kopyala") { v -> (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Sesli mesaj", m)); v.text = "Kopyalandı" }, LinearLayout.LayoutParams(0, -2, 1f)) }) }
}
