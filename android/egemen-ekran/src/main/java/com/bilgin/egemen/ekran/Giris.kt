package com.bilgin.egemen.ekran

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Color
import android.os.Build
import android.text.TextUtils
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import kotlin.math.abs

/**
 * Egemen'in kendi ekranında yazı yerine dokununca önce mikrofon gelir, klavye gelmez.
 * Aynı yere bir daha dokununca ya da «Klavye» deyince klavye açılır; klavye kapanınca mikrofon geri döner.
 * Ekran yardımcısı kapalı olsa da çalışır. Ses yazıya dökülemeyecekse (Depo bağlı değil, model inmemiş) klavye her zamanki gibi gelir.
 */
class Giris(private val e: EvActivity, private val t: Tema) {
    companion object { const val IZIN = 71; @Volatile var dinliyor = false; private set }

    private val a = Ayar(e); private var kutu: EditText? = null; private var sonKutu: EditText? = null; private var klavye = false; private var kapanacak = false
    private val yer = FrameLayout(e); private val durum = t.metin("", 14f, t.soluk).apply { gravity = Gravity.CENTER; maxLines = 2; ellipsize = TextUtils.TruncateAt.END; visibility = View.GONE; setPadding(t.dp(16), t.dp(10), t.dp(16), 0) }
    private fun yan(r: Int, m: String, f: () -> Unit) = t.sutun().apply { gravity = Gravity.CENTER; background = t.basilir(Color.TRANSPARENT, 16); contentDescription = m; isHapticFeedbackEnabled = false; setOnClickListener { f() }; addView(t.simge(r, t.yazi, boy = 26, ic = 1)); addView(t.metin(m, 12.5f, t.yazi).apply { setPadding(0, t.dp(4), 0, 0); gravity = Gravity.CENTER; maxLines = 1; ellipsize = TextUtils.TruncateAt.END }) }
    /** Ekranın en altındaki şerit: Klavye, mikrofon, Bitti. */
    val cubuk: LinearLayout = t.sutun().apply { setBackgroundColor(t.yuzey); visibility = View.GONE; isClickable = true; addView(t.cizgiY(), LinearLayout.LayoutParams(-1, maxOf(1, t.dp(1) / 2))); addView(durum, LinearLayout.LayoutParams(-1, -2))
        addView(t.satir().apply { setPadding(t.dp(12), 0, t.dp(12), 0); addView(yan(R.drawable.eg_klavye, "Klavye") { kutu?.let { e.klavyeGoster(it) } }, LinearLayout.LayoutParams(0, t.dp(60), 1f)); addView(yer, LinearLayout.LayoutParams(t.dp(160), t.dp(80))); addView(yan(R.drawable.eg_tamam, "Bitti") { bitti() }, LinearLayout.LayoutParams(0, t.dp(60), 1f)) }) }
    init { SesKaynagi.hazirla(e) }
    val acik get() = cubuk.visibility == View.VISIBLE
    /** Konuşma yazıya dökülebilir mi. */
    val hazir get() = a.bagli || SesModeli.hazirMi(e)
    val mikOnce get() = a.giris == 0 && hazir

    // ---------------------------------------------------------------- mikrofon
    private inner class KutuAlan(val v: EditText) : YazMikrofonu.Alan {
        override fun tazele() = v.isAttachedToWindow && v.isFocused && v.isEnabled
        override val metin get() = v.text.toString()
        override val imlec get() = v.selectionStart.let { if (it < 0) v.text.length else it }
        /** Yalnız değişen yer yazılır; notun başlıkları, kutucukları yerinde kalır. */
        override fun yaz(metin: String, imlec: Int): Boolean { val x = v.text; val eski = x.toString(); var i = 0; while (i < eski.length && i < metin.length && eski[i] == metin[i]) i++; var j = 0; while (j < eski.length - i && j < metin.length - i && eski[eski.length - 1 - j] == metin[metin.length - 1 - j]) j++
            val f = { if (i < eski.length - j || i < metin.length - j) x.replace(i, eski.length - j, metin.substring(i, metin.length - j)); v.setSelection(imlec.coerceIn(0, v.text.length)) }; if (v is NotYazi) v.dikteYaz(f) else f(); return true }
        override fun ayniMi(o: YazMikrofonu.Alan) = o is KutuAlan && o.v === v
    }
    private val cerceve = object : YazMikrofonu.Cerceve { private var uzak = 0
        override fun ac(dugme: View) { yer.removeAllViews(); yer.addView(dugme, FrameLayout.LayoutParams(t.dp(72), t.dp(72), Gravity.CENTER)) }
        private var carpiV: View? = null
        override fun carpi(v: Boolean) { carpiV?.let { yer.removeView(it) }; carpiV = null; if (v && a.mikCarpi) carpiV = t.simge(R.drawable.eg_kapat, t.yazi, "Söylediğimi sil", 40, 11) { mik.sil() }.apply { background = t.basilir(t.girinti, 20) }.also { yer.addView(it, FrameLayout.LayoutParams(t.dp(40), t.dp(40), Gravity.CENTER_VERTICAL or Gravity.START)) } }
        override fun silindi(geri: () -> Unit) = e.bilgi("Söylediğiniz silindi", "Geri al", 6000, geri)
        override fun kapat(dugme: View) { yer.removeView(dugme) }
        override fun yazi(m: String) { durum.text = m; durum.visibility = if (m.isEmpty()) View.GONE else View.VISIBLE }
        override fun surukle(dx: Int, dy: Int) { uzak = abs(dx) + abs(dy) }
        /** Bu düğme taşınmaz: parmak biraz kaysa da basılmış sayılır. */
        override fun birak() { if (uzak < t.dp(48)) mik.gorunum?.performClick(); uzak = 0 }
        override fun menu() {}
        override fun asistan() { EkranServisi.BU?.asistan() }
        override fun eylem(ad: String) { if (ad == "ayar") e.startActivity(android.content.Intent(e, AyarActivity::class.java)) }
    }
    private val mik: YazMikrofonu by lazy { YazMikrofonu(e, Cizer(e), { kutu?.takeIf { it.isFocused && it.isAttachedToWindow }?.let { KutuAlan(it) } }, cerceve, { g -> SesKaynagi.yol(e, a, e.ana, g) { mik.yerel = true } }, { p -> SesKaynagi.mikrofon(e, p) },
        { if (e.checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) true else { e.requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), IZIN); false } },
        { m -> (e.getSystemService(android.content.Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager).setPrimaryClip(android.content.ClipData.newPlainText("Egemen", m)) }, hareket = { a.hareket(it).let { x -> if (x == "menu" || x in listOf("yeni", "notlar", "hatirlat")) "yok" else x } }) }
    private val suruyor get() = mik.is_?.suruyor == true
    private val dinler get() = mik.is_?.dinliyor == true
    fun izinGeldi(v: Boolean) { if (v) { if (acik) mik.gorunum?.performClick() } else e.bilgi("Konuşarak yazmak için mikrofon izni gerekiyor. Klavyeyle yazabilirsiniz.") }

    // ---------------------------------------------------------------- görünme
    private val bak = object : Runnable { override fun run() { e.ana.removeCallbacks(this); if (!acik) return; if (kapanacak && !suruyor) { bitti(); return }; tazele() } }
    init { e.window.decorView.viewTreeObserver.addOnGlobalFocusChangeListener { _, y -> if (e.giris === this && !yoksay) { if (y is EditText) odak(y) else if (kutu != null) { kutu = null; tazele() } } } }

    /** Odak yazı yerine geldi; klavye yerine mikrofon çıkacaksa true. */
    fun odak(v: EditText): Boolean { kutu = v; sonKutu = v; val m = mikOnce && !klavye; v.showSoftInputOnFocus = !m; tazele(); return m }
    fun klavyeDegisti(v: Boolean) { if (klavye == v) return; klavye = v; kutu?.showSoftInputOnFocus = v || !mikOnce; tazele() }
    fun tazele() { val k = kutu?.takeIf { it.isFocused && it.isAttachedToWindow }; val g = k != null && (suruyor || elle || mikOnce && !klavye); if (g) mik.denetle(true); if (!g || k == null) { mik.kapat(); kapanacak = false; elle = false }
        dinliyor = suruyor; if (g && !mik.acik) mik.denetle(true); if (g != acik) { cubuk.visibility = if (g) View.VISIBLE else View.GONE; e.altGoster(); if (g) cubuk.post { gorunsun() } }; e.ana.removeCallbacks(bak); if (g) e.ana.postDelayed(bak, 500); if (elle && !suruyor && g && mik.durum.isEmpty()) elle = false }
    private fun gorunsun() { val k = kutu ?: return; val l = k.layout ?: return; val s = l.getLineForOffset(k.selectionStart.coerceAtLeast(0)); val r = android.graphics.Rect(0, l.getLineTop(s), k.width, l.getLineBottom(s) + k.totalPaddingTop); k.requestRectangleOnScreen(r) }
    /** Ekrandan çıkarken ya da ekran baştan kurulurken. */
    fun kapat() { e.ana.removeCallbacks(bak); mik.kapat(); dinliyor = false; kapanacak = false; elle = false; cubuk.visibility = View.GONE }
    private var elle = false; private var yoksay = false
    /** Yazma bitti: odak bir yere geri dönse de şerit yeniden dokununcaya kadar çıkmaz. */
    fun birak(f: () -> Unit) { yoksay = true; try { f() } finally { yoksay = false }; kutu = null; tazele() }
    /** Sayfadaki mikrofon düğmesi: dinlemeyi başlatır, sürüyorsa bitirir. */
    fun konus(v: EditText) { if (v.isFocused && suruyor) { mik.gorunum?.performClick(); return }; elle = true; v.showSoftInputOnFocus = klavye || !mikOnce; if (!v.isFocused) v.requestFocus(); kutu = v; elle = true; tazele(); mik.gorunum?.performClick(); dinliyor = suruyor }
    /** «Bitti»: dinliyorsa önce söz yazıya geçer, sonra şerit kapanır. */
    private fun bitti() { if (suruyor) { if (!kapanacak) { kapanacak = true; if (dinler) mik.gorunum?.performClick() }; return }; kapanacak = false; e.klavyeKapat() }

    // ---------------------------------------------------------------- aynı yere ikinci dokunuş
    private var vardi: EditText? = null; private var bx = 0f; private var by = 0f; private var sx = -1f; private var sy = -1f; private var imlec = -1; private var yazi = ""; private val kay = ViewConfiguration.get(e).scaledTouchSlop
    private fun icinde(v: View, o: MotionEvent): Boolean { val r = android.graphics.Rect(); return v.isShown && v.getGlobalVisibleRect(r) && r.contains(o.x.toInt(), o.y.toInt()) }
    fun once(o: MotionEvent) { if (o.actionMasked != MotionEvent.ACTION_DOWN) return; bx = o.x; by = o.y; vardi = kutu?.takeIf { acik && !klavye && it.isFocused && icinde(it, o) }; vardi?.let { imlec = it.selectionStart; yazi = it.text.toString() }; if (vardi == null && !klavye) (kutu ?: sonKutu)?.takeIf { it.isFocused && icinde(it, o) }?.let { odak(it) } }      // odak eskiden kaldıysa da ayar o anki hâliyle uygulanır
    fun sonra(o: MotionEvent) { if (o.actionMasked != MotionEvent.ACTION_UP) { if (o.actionMasked == MotionEvent.ACTION_CANCEL) vardi = null; return }; val v = vardi; vardi = null; val yakin = sx >= 0 && abs(o.x - sx) + abs(o.y - sy) < t.dp(28); sx = o.x; sy = o.y; if (kutu == null) { (e.currentFocus as? EditText ?: sonKutu)?.takeIf { it.isFocused && icinde(it, o) && abs(o.y - by) <= kay }?.let { odak(it) }; return }
        if (v == null || kutu !== v || abs(o.x - bx) > kay || abs(o.y - by) > kay || o.eventTime - o.downTime > ViewConfiguration.getLongPressTimeout() || v.text.toString() != yazi) return
        if (yakin || v.selectionStart == imlec && v.selectionEnd == imlec) e.klavyeGoster(v) }
}
