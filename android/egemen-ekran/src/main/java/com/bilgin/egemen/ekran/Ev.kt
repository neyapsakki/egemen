package com.bilgin.egemen.ekran

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.content.res.ColorStateList
import android.content.res.Configuration
import android.graphics.Color
import android.graphics.Rect
import android.graphics.Typeface
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.graphics.drawable.RippleDrawable
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.TextUtils
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowInsets
import android.view.inputmethod.InputMethodManager
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import com.bilgin.defter.Defter
import com.bilgin.defter.Esitleme

/** Renkler ve yazı tipleri: gündüz kâğıt, gece kömür. */
class Tema(val c: Context, val koyu: Boolean) {
    val zemin = if (koyu) 0xFF101317.toInt() else 0xFFF3F7FB.toInt()
    val yuzey = if (koyu) 0xFF1A1F26.toInt() else 0xFFFFFFFF.toInt()
    val girinti = if (koyu) 0xFF242B34.toInt() else 0xFFE4ECF4.toInt()
    val yazi = if (koyu) 0xFFE9ECEF.toInt() else 0xFF1B2530.toInt()
    val soluk = if (koyu) 0xFF97A1AD.toInt() else 0xFF5F6B78.toInt()
    val cizgi = if (koyu) 0xFF29313B.toInt() else 0xFFDAE4ED.toInt()
    val vurgu = if (koyu) 0xFF8CC8F5.toInt() else 0xFF1668B0.toInt()
    val vurguUstu = if (koyu) 0xFF0B1722.toInt() else 0xFFFFFFFF.toInt()
    val kehribar = if (koyu) 0xFFEDB45C.toInt() else 0xFFA85A00.toInt()
    val tehlike = if (koyu) 0xFFFF8A80.toInt() else 0xFFB3261E.toInt()
    /** Not kâğıdı renkleri (0: renksiz). Hepsinde yazı rahat okunur. */
    val kagit = if (koyu) listOf(yuzey, 0xFF3A331C.toInt(), 0xFF3D2C1F.toInt(), 0xFF3B2529.toInt(), 0xFF30283F.toInt(), 0xFF1D2F3E.toInt(), 0xFF20342A.toInt()) else listOf(yuzey, 0xFFFFF2C2.toInt(), 0xFFFFE4CE.toInt(), 0xFFFBDDE1.toInt(), 0xFFE9E1F8.toInt(), 0xFFDAEAFB.toInt(), 0xFFDCF0DD.toInt())
    val kagitAdi = listOf("Renksiz", "Sarı", "Turuncu", "Pembe", "Mor", "Mavi", "Yeşil")
    fun kagitKenar(r: Int) = if (r == 0) cizgi else if (koyu) 0x26FFFFFF else 0x14000000
    val yog = c.resources.displayMetrics.density
    fun dp(v: Number) = (v.toFloat() * yog + .5f).toInt()
    private fun font(id: Int, y: Typeface) = try { if (Build.VERSION.SDK_INT >= 26) c.resources.getFont(id) else y } catch (e: Exception) { y }
    val baslikYazi: Typeface by lazy { font(R.font.defter_baslik, Typeface.create(Typeface.SERIF, Typeface.BOLD)) }
    val orta: Typeface = Typeface.create("sans-serif-medium", Typeface.NORMAL)

    fun kutu(renk: Int, r: Int, kenar: Int = 0): Drawable = GradientDrawable().apply { setColor(renk); cornerRadius = dp(r).toFloat(); if (kenar != 0) setStroke(maxOf(1, dp(1)), kenar) }
    fun basilir(renk: Int, r: Int, kenar: Int = 0): Drawable = RippleDrawable(ColorStateList.valueOf(if (koyu) 0x22FFFFFF else 0x14000000), kutu(renk, r, kenar), kutu(Color.WHITE, r))
    fun metin(m: CharSequence, boy: Float, renk: Int = yazi, tip: Typeface? = null) = TextView(c).apply { text = m; textSize = boy; setTextColor(renk); if (tip != null) typeface = tip; includeFontPadding = false }
    fun simge(id: Int, renk: Int = yazi, ne: String = "", boy: Int = 48, ic: Int = 12, f: (() -> Unit)? = null) = ImageView(c).apply { setImageResource(id); imageTintList = ColorStateList.valueOf(renk); setPadding(dp(ic), dp(ic), dp(ic), dp(ic)); contentDescription = ne; isHapticFeedbackEnabled = false
        layoutParams = LinearLayout.LayoutParams(dp(boy), dp(boy)); if (f != null) { background = basilir(Color.TRANSPARENT, 24); setOnClickListener { f() } } else importantForAccessibility = View.IMPORTANT_FOR_ACCESSIBILITY_NO }
    fun dugme(m: String, ana: Boolean = false, renk: Int = 0, simge: Int = 0, f: (TextView) -> Unit) = TextView(c).apply { text = m; textSize = 15f; typeface = orta; includeFontPadding = false; gravity = Gravity.CENTER; minHeight = dp(46); setPadding(dp(if (simge != 0) 14 else 18), 0, dp(18), 0); val y = if (ana) vurguUstu else if (renk != 0) renk else yazi; setTextColor(y); isHapticFeedbackEnabled = false
        background = basilir(if (ana) vurgu else girinti, 23); if (simge != 0) { val s = c.getDrawable(simge)!!.mutate(); s.setTint(y); s.setBounds(0, 0, dp(20), dp(20)); setCompoundDrawables(s, null, null, null); compoundDrawablePadding = dp(8) }; setOnClickListener { f(this) } }
    fun cip(m: String, secili: Boolean, f: () -> Unit) = TextView(c).apply { text = m; textSize = 14f; includeFontPadding = false; gravity = Gravity.CENTER; minHeight = dp(40); setPadding(dp(14), 0, dp(14), 0); typeface = if (secili) orta else Typeface.DEFAULT; setTextColor(if (secili) vurguUstu else yazi); isHapticFeedbackEnabled = false; background = basilir(if (secili) vurgu else girinti, 20); isSelected = secili; setOnClickListener { f() } }
    fun sutun() = LinearLayout(c).apply { orientation = LinearLayout.VERTICAL }
    fun satir() = LinearLayout(c).apply { orientation = LinearLayout.HORIZONTAL; gravity = Gravity.CENTER_VERTICAL }
    /** Aç / kapa düğmesi. */
    fun anahtar(v: Boolean, ne: String, f: (Boolean) -> Unit): android.widget.CompoundButton = Hap(this, v, ne, f)
    fun cizgiY() = View(c).apply { setBackgroundColor(cizgi) }
    companion object { fun sec(c: Context): Tema { val k = Ayar(c).tema; return Tema(c, (if (k == 0) c.resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK == Configuration.UI_MODE_NIGHT_YES else k == 2).also { R_.koyu = it }) } }
}

/** Aç / kapa düğmesi: açıkken renkli, topuz sağda. */
@android.annotation.SuppressLint("ViewConstructor", "AppCompatCustomView")
class Hap(private val t: Tema, v: Boolean, ne: String, f: (Boolean) -> Unit) : android.widget.CheckBox(t.c) {
    private val p = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
    init { buttonDrawable = null; background = null; isChecked = v; contentDescription = ne; isHapticFeedbackEnabled = false; setOnCheckedChangeListener { _, x -> f(x) } }
    override fun onMeasure(w: Int, h: Int) = setMeasuredDimension(t.dp(50), t.dp(40))
    override fun onDraw(k: android.graphics.Canvas) { val u = height / 2f - t.dp(14); val r = t.dp(14).toFloat(); val sol = t.dp(1).toFloat(); val sag = width - sol; p.color = if (isChecked) t.vurgu else if (t.koyu) 0xFF46515E.toInt() else 0xFFBCC8D3.toInt(); k.drawRoundRect(sol, u, sag, u + 2 * r, r, r, p)
        p.color = if (t.koyu && isChecked) 0xFF101317.toInt() else 0xFFFFFFFF.toInt(); k.drawCircle(if (isChecked) sag - r else sol + r, u + r, t.dp(11).toFloat(), p) }
}

/** Satırlara sığmayan küçük düğmeleri alt satıra geçiren düzen. */
class Sarmal(c: Context, private val ara: Int) : ViewGroup(c) {
    override fun onMeasure(w: Int, h: Int) { val en = MeasureSpec.getSize(w); var x = 0; var y = 0; var sh = 0
        for (i in 0 until childCount) { val v = getChildAt(i); v.measure(MeasureSpec.makeMeasureSpec(en, MeasureSpec.AT_MOST), MeasureSpec.UNSPECIFIED); if (x > 0 && x + v.measuredWidth > en) { x = 0; y += sh + ara; sh = 0 }; x += v.measuredWidth + ara; sh = maxOf(sh, v.measuredHeight) }
        setMeasuredDimension(en, y + sh) }
    override fun onLayout(d: Boolean, l: Int, t: Int, r: Int, b: Int) { val en = r - l; var x = 0; var y = 0; var sh = 0
        for (i in 0 until childCount) { val v = getChildAt(i); if (x > 0 && x + v.measuredWidth > en) { x = 0; y += sh + ara; sh = 0 }; v.layout(x, y, x + v.measuredWidth, y + v.measuredHeight); x += v.measuredWidth + ara; sh = maxOf(sh, v.measuredHeight) } }
}

/**
 * Egemen'in ana ekranı: Notlar, Hatırlatmalar, Depo. İlk ikisi telefonun içinde durur, internetsiz çalışır.
 * React Native'e bağlı değildir; hemen açılır.
 */
class EvActivity : Activity() {
    lateinit var t: Tema; private lateinit var kok: LinearLayout; private lateinit var govde: FrameLayout; private lateinit var alt: LinearLayout; private lateinit var ust: FrameLayout
    val ana = Handler(Looper.getMainLooper()); private var sekme = -1; private var notlar: NotEkrani? = null; private var hatirlat: HatirlatEkrani? = null; private var depo: DepoEkrani? = null; private var tablo: TabloEkrani? = null
    private var kuruluTema = false; private var klavye = false; private lateinit var dis: LinearLayout; lateinit var giris: Giris; private set

    override fun onCreate(b: Bundle?) { super.onCreate(b); Paket.eskiBeyniSil(this); Esitleme.kur(this); Yedek.kur(this); Kisayol.kur(this); kur(b?.getInt("sekme") ?: 0); b?.getString("not")?.let { notlar().ac(it, false) }; b?.getString("tablo")?.let { if (sekme == 3) tablo?.ac(it) }; gelen(intent) }
    private fun kur(s: Int) { t = Tema.sec(this); kuruluTema = t.koyu
        window.decorView.setBackgroundColor(t.zemin); cubuk()
        ust = FrameLayout(this).apply { setBackgroundColor(t.zemin) }; kok = t.sutun(); govde = FrameLayout(this); alt = t.satir().apply { setBackgroundColor(t.zemin) }
        kok.addView(govde, LinearLayout.LayoutParams(-1, 0, 1f)); kok.addView(t.cizgiY(), LinearLayout.LayoutParams(-1, maxOf(1, t.dp(1) / 2))); kok.addView(alt, LinearLayout.LayoutParams(-1, t.dp(60))); ust.addView(kok, FrameLayout.LayoutParams(-1, -1)); if (::giris.isInitialized) giris.kapat(); giris = Giris(this, t); dis = t.sutun().apply { setBackgroundColor(t.zemin); addView(ust, LinearLayout.LayoutParams(-1, 0, 1f)); addView(giris.cubuk, LinearLayout.LayoutParams(-1, -2)) }; setContentView(dis)
        dis.setOnApplyWindowInsetsListener { _, i -> bosluk(i); i }; sekme = -1; sec(s) }
    @Suppress("DEPRECATION")
    fun cubukTazele() = cubuk()
    @Suppress("DEPRECATION")
    private fun cubuk() { if (Build.VERSION.SDK_INT < 35) { window.statusBarColor = t.zemin; window.navigationBarColor = if (t.koyu || Build.VERSION.SDK_INT >= 26) t.zemin else Color.BLACK }
        if (Build.VERSION.SDK_INT >= 30) { val m = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS; window.insetsController?.setSystemBarsAppearance(if (t.koyu) 0 else m, m) }
        else window.decorView.systemUiVisibility = if (t.koyu) 0 else View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or (if (Build.VERSION.SDK_INT >= 26) View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR else 0) }
    @Suppress("DEPRECATION")
    private fun bosluk(i: WindowInsets) {
        if (Build.VERSION.SDK_INT >= 30) { val s = i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout()); val k = i.getInsets(WindowInsets.Type.ime()); klavye = k.bottom > s.bottom; dis.setPadding(s.left, s.top, s.right, if (Build.VERSION.SDK_INT >= 35 || k.bottom > 0) maxOf(s.bottom, k.bottom) else s.bottom); if (Build.VERSION.SDK_INT < 35) dis.setPadding(0, 0, 0, 0) }
        else klavye = i.systemWindowInsetBottom > t.dp(120)
        giris.klavyeDegisti(klavye); altGoster() }
    /** Yazarken ve not açıkken alttaki üç bölüm yer kaplamasın. */
    fun altGoster() { notlar?.mikCiz(); notAcik = notlar?.acikNot != null && sekme == 0; val g = if (klavye || giris.acik || notlar?.acikNot != null && sekme == 0 || tablo?.acik != null && sekme == 3) View.GONE else View.VISIBLE; if (alt.visibility != g) { alt.visibility = g; kok.getChildAt(1).visibility = g } }

    private fun notlar() = notlar ?: NotEkrani(this).also { notlar = it }
    private fun tablo() = tablo ?: TabloEkrani(this).also { tablo = it }
    fun sec(s: Int) { if (sekme == s) { if (s == 0) notlar?.basaDon(); return }; klavyeKapat(); notlar?.kaydetHemen(); tablo?.acik?.kaydet(); sekme = s; govde.removeAllViews()
        govde.addView(when (s) { 0 -> notlar().kok; 1 -> (hatirlat ?: HatirlatEkrani(this).also { hatirlat = it }).kok; 3 -> tablo().kok; else -> (depo ?: DepoEkrani(this).also { depo = it }).kok }, FrameLayout.LayoutParams(-1, -1))
        if (s == 1) hatirlat?.ciz(); if (s == 3) tablo?.ciz(); if (s == 2) depo?.gorundu(); altCiz(); altGoster(); geriAyarla() }
    private fun altCiz() { alt.removeAllViews(); for (x in listOf(Triple(R.drawable.eg_not, "Notlar", 0), Triple(R.drawable.eg_tablo, "Tablolar", 3), Triple(R.drawable.eg_zil, "Hatırlatmalar", 1), Triple(R.drawable.eg_depo, "Depo", 2))) { val v = x.third == sekme; val r = if (v) t.vurgu else t.soluk
        alt.addView(t.sutun().apply { gravity = Gravity.CENTER; background = t.basilir(Color.TRANSPARENT, 14); contentDescription = x.second; isSelected = v; isHapticFeedbackEnabled = false; setOnClickListener { sec(x.third) }
            addView(t.simge(x.first, r, boy = 26, ic = 1)); addView(t.metin(x.second, 12f, r, if (v) t.orta else null).apply { setPadding(0, t.dp(3), 0, 0); gravity = Gravity.CENTER; maxLines = 1; if (Build.VERSION.SDK_INT >= 26) setAutoSizeTextTypeUniformWithConfiguration(8, 12, 1, android.util.TypedValue.COMPLEX_UNIT_SP) else ellipsize = TextUtils.TruncateAt.END }, LinearLayout.LayoutParams(-1, t.dp(22))) }, LinearLayout.LayoutParams(0, -1, 1f)) } }

    // ---- dışarıdan açılış
    override fun onNewIntent(i: Intent) { super.onNewIntent(i); setIntent(i); gelen(i) }
    private fun gelen(i: Intent) { dosya(i); val s = i.getStringExtra("ac") ?: return; i.removeExtra("ac"); val k = i.getStringExtra("k"); when (s) { "kopya" -> { sec(0); kopyaBekle = true; if (hasWindowFocus()) ana.postDelayed({ kopyaYaz() }, 400) }; "not" -> { sec(0); if (k != null) notlar().ac(k, false) }; "ara" -> { sec(0); notlar().araAc(k ?: "") }; "yeni" -> { sec(0); notlar().yeni(false) }; "konus" -> { sec(0); notlar().yeni(true) }; "hatirlat_yeni" -> { sec(1); ZamanSayfasi.ac(this, k ?: "") }; "notlar" -> { sec(0); notlar().kapatNot() }; "hatirlat" -> sec(1); "yapilacak" -> { sec(1); hatirlat?.yapilacaklar() }; "tablolar" -> { sec(3); tablo().kapat() }; "tablo" -> { sec(3); if (k != null) tablo().ac(k) }; "caldi" -> { sec(1); Hatirlat.coz(k)?.let { ZamanSayfasi.caldi(this, it) } }; "alarm_ses" -> { sec(1); SesSayfasi.sec(this, AlarmSes.genel(this)) { y, _ -> AlarmSes.genelYaz(this, y.first, y.second); bilgi("Alarm sesi: " + AlarmSes.ad(this, null), ms = 3000) } }; "cikti" -> { sec(0); notlar().kapatNot(); com.bilgin.defter.Defter.al(this).al(k ?: "")?.let { CiktiSayfasi.ac(this, listOf(it)) } }; "tara" -> { sec(0); Ekler.kagit(this) }; "tablo_cikti" -> { sec(3); com.bilgin.defter.Defter.al(this).tabloAl(k ?: "")?.let { (ad, ic) -> TabloCikti.ac(this, ad, com.bilgin.tablo.Kitap.coz(ic)) } }; "cop" -> { sec(0); notlar().kapatNot(); notlar().cop() }; "depo" -> { sec(2); if (k != null) depo?.git(k) } } }
    /** Başka uygulamadan gelen Excel dosyası tablo olarak açılır. */
    @Suppress("DEPRECATION") private fun dosya(i: Intent) { val l = when (i.action) { Intent.ACTION_VIEW -> listOfNotNull(i.data); Intent.ACTION_SEND -> listOfNotNull(i.getParcelableExtra<android.net.Uri>(Intent.EXTRA_STREAM)); Intent.ACTION_SEND_MULTIPLE -> i.getParcelableArrayListExtra<android.net.Uri>(Intent.EXTRA_STREAM) ?: emptyList(); else -> emptyList() }.filter { it.scheme == "content" }.take(20); if (l.isEmpty()) return; val konu = i.getStringExtra(Intent.EXTRA_SUBJECT) ?: ""; i.action = Intent.ACTION_MAIN; i.data = null; i.removeExtra(Intent.EXTRA_STREAM); Paylasim.geldi(this, l, konu) }
    fun tabloIceAl(u: android.net.Uri) { sec(3); tablo().iceAl(u) }
    fun tabloYeni(ad: String, k: com.bilgin.tablo.Kitap) { sec(3); tablo().yeni(ad, k, true) }
    fun tabloAc(k: String) { sec(3); tablo().ac(k) }
    fun ekGeldi(k: String) { notlar?.ekGeldi(k) }
    fun notAc(k: String) { sec(0); notlar().ac(k, false) }
    fun hatirlatTazele() { hatirlat?.ciz() }
    fun depodaAc(yol: String) { sec(2); depo?.git(yol) }

    override fun onResume() { super.onResume(); onde = true; if (notlar?.acikNot == null && tablo?.acik == null && sayfa == null) klavyeKapat() else giris.tazele(); EkranServisi.BU?.halkaGor(); altGoster(); if (Tema.sec(this).koyu != kuruluTema) { yenidenKur(); return }; notlar?.ciz(); hatirlat?.ciz(); Esitleme.izleyen.add(esitIz); Defter.al(this).dinleyen.add(notIz); Defter.al(this).once = { notlar?.kaydetHemen() }; Esitleme.simdi(this); Hatirlat.esitle(this) { ok, _ -> if (ok && !isFinishing) hatirlat?.ciz() }; if (EkranServisi.acik(this)) SesModeli.oto(this) }
    override fun onPause() { super.onPause(); notAcik = false; onde = false; giris.kapat(); EkranServisi.BU?.halkaGor(); notlar?.kaydetHemen(); tablo?.acik?.kaydet(); Esitleme.izleyen.remove(esitIz); Esitleme.sonra(this, 800) }
    override fun onDestroy() { super.onDestroy(); Defter.al(this).let { it.dinleyen.remove(notIz); it.once = null }; depo?.kapat() }
    override fun onSaveInstanceState(b: Bundle) { super.onSaveInstanceState(b); b.putInt("sekme", sekme); notlar?.acikNot?.let { b.putString("not", it) }; tablo?.acik?.let { b.putString("tablo", it.k) } }
    private val esitIz: () -> Unit = { notlar?.durumCiz() }; private val notIz: () -> Unit = { notlar?.ciz() }
    override fun onConfigurationChanged(c: Configuration) { super.onConfigurationChanged(c); if (Tema.sec(this).koyu != kuruluTema) yenidenKur() }
    /** Görünüm değişince ekran baştan kurulur; açık not ve bölüm korunur. */
    fun yenidenKur() { notlar?.kaydetHemen(); val s = sekme; val n = notlar?.acikNot; val tb = tablo?.acik?.also { it.kaydet() }?.k; notlar = null; tablo = null; hatirlat = null; depo?.kapat(); depo = null; kur(maxOf(0, s)); if (n != null) notlar().ac(n, false); if (tb != null && s == 3) tablo().ac(tb) }

    // ---- geri tuşu
    private var geriCb: Any? = null
    private fun geriVar() = sekme != 0 || notlar?.geriVar() == true || sayfa != null
    fun geriAyarla() { if (Build.VERSION.SDK_INT < 33) return; val v = geriVar() || depo?.let { sekme == 2 } == true
        if (v && geriCb == null) { val c = android.window.OnBackInvokedCallback { geri() }; onBackInvokedDispatcher.registerOnBackInvokedCallback(0, c); geriCb = c } else if (!v && geriCb != null) { onBackInvokedDispatcher.unregisterOnBackInvokedCallback(geriCb as android.window.OnBackInvokedCallback); geriCb = null } }
    fun geri() { if (sayfa != null) sayfaKapat() else if (sekme == 0 && notlar?.geri() == true) {} else if (sekme == 2 && depo?.geri() == true) {} else if (sekme == 3 && tablo?.geri() == true) {} else if (sekme != 0) sec(0) else finish(); geriAyarla() }
    @Deprecated("Deprecated in Java") @Suppress("DEPRECATION") override fun onBackPressed() { if (geriVar()) geri() else super.onBackPressed() }

    companion object { @Volatile var notAcik = false; @Volatile var onde = false }

    // ---- alttan açılan sayfa
    private var sayfa: View? = null; private var sayfaKapaninca: (() -> Unit)? = null
    fun sayfaAc(v: View, kapaninca: (() -> Unit)? = null) { sayfaKapat(); val p = FrameLayout(this).apply { setBackgroundColor(if (t.koyu) 0x99000000.toInt() else 0x66000000); setOnClickListener { sayfaKapat() }; contentDescription = "Kapat" }
        val s = android.widget.ScrollView(this).apply { background = GradientDrawable().apply { setColor(t.yuzey); val r = t.dp(22).toFloat(); cornerRadii = floatArrayOf(r, r, r, r, 0f, 0f, 0f, 0f) }; isClickable = true; clipToOutline = false; addView(v) }
        p.addView(s, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM).apply { topMargin = t.dp(48) }); ust.addView(p, FrameLayout.LayoutParams(-1, -1)); sayfa = p; sayfaKapaninca = kapaninca; p.alpha = 0f; s.translationY = t.dp(60).toFloat(); p.animate().alpha(1f).setDuration(140).start(); s.animate().translationY(0f).setDuration(200).start(); geriAyarla() }
    fun sayfaKapat() { val s = sayfa ?: return; sayfa = null; klavyeKapat(); ust.removeView(s); val f = sayfaKapaninca; sayfaKapaninca = null; f?.invoke(); geriAyarla() }

    // ---- altta kısa bilgi
    private var bilgi: View? = null
    fun bilgi(m: String, dugme: String? = null, ms: Long = 5000, f: () -> Unit = {}) { bilgi?.let { ust.removeView(it) }; val s = t.satir().apply { background = t.kutu(if (t.koyu) 0xFF2A313B.toInt() else 0xFF2B2F36.toInt(), 14); setPadding(t.dp(16), t.dp(4), t.dp(6), t.dp(4)); minimumHeight = t.dp(48); addView(t.metin(m, 14.5f, 0xFFF3F5F7.toInt()).apply { setLineSpacing(0f, 1.15f); setPadding(0, t.dp(8), t.dp(10), t.dp(8)) }, LinearLayout.LayoutParams(0, -2, 1f)) }
        if (dugme != null) s.addView(TextView(this).apply { text = dugme; textSize = 14.5f; typeface = t.orta; setTextColor(0xFF9BD0FA.toInt()); setPadding(t.dp(12), t.dp(12), t.dp(12), t.dp(12)); isHapticFeedbackEnabled = false; setOnClickListener { bilgi?.let { ust.removeView(it) }; bilgi = null; f() } })
        bilgi = s; ust.addView(s, FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM).apply { leftMargin = t.dp(12); rightMargin = t.dp(12); bottomMargin = t.dp(if (alt.visibility == View.VISIBLE) 72 else 16) }); ana.postDelayed({ if (bilgi === s) { ust.removeView(s); bilgi = null } }, ms) }
    fun klavyeKapat() = giris.birak { currentFocus?.let { (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).hideSoftInputFromWindow(it.windowToken, 0); it.clearFocus() } }
    /** Yazmaya hazırlar: ayara göre mikrofon ya da klavye gelir. */
    fun klavyeAc(v: View) { v.requestFocus(); if (v is android.widget.EditText && giris.odak(v)) return; klavyeGoster(v) }
    fun klavyeGoster(v: View) { v.requestFocus(); ana.postDelayed({ if (v.isAttachedToWindow) (getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager).showSoftInput(v, InputMethodManager.SHOW_IMPLICIT) }, 120) }
    private var ayrildi = 0L
    /** Yarım dakikadan uzun ayrılınca (ya da ekran kapanınca) kilitli notlar yeniden kapanır; resim eklemek için kısa gidip gelme kapatmaz. */
    override fun onStop() { super.onStop(); ayrildi = android.os.SystemClock.elapsedRealtime(); if (isFinishing) com.bilgin.defter.Kilit.kapat() else if (!(getSystemService(POWER_SERVICE) as android.os.PowerManager).isInteractive) notlar?.yenidenKilitle() }
    private var kopyaBekle = false
    /** «Kopyaladığımı nota yaz»: panoyu yalnız önde duran pencere okuyabilir; bu yüzden uygulama açılınca yazılır. */
    private fun kopyaYaz() { if (!kopyaBekle || !hasWindowFocus()) return; kopyaBekle = false; val y = try { (getSystemService(CLIPBOARD_SERVICE) as android.content.ClipboardManager).primaryClip?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.coerceToText(this)?.toString()?.trim() } catch (_: Exception) { null }
        if (y.isNullOrEmpty()) { bilgi("Kopyalanmış bir yazı bulamadım.", null, 6000); return }; val s = y.take(20000).lines().map { it.trimEnd() }; val ilk = s.first { it.isNotBlank() }; val n = com.bilgin.defter.Defter.al(this).yeni(ilk.take(60), (if (s.size == 1 && ilk.length <= 60) listOf("") else s).map { com.bilgin.defter.Paragraf(it) }); notAc(n.k) }
    override fun onWindowFocusChanged(v: Boolean) { super.onWindowFocusChanged(v); if (v && kopyaBekle) ana.postDelayed({ kopyaYaz() }, 400) else if (v) ana.postDelayed({ if (hasWindowFocus() && sayfa == null) Pano.bak(this) }, 500) }
    override fun onStart() { super.onStart(); if (ayrildi > 0 && android.os.SystemClock.elapsedRealtime() - ayrildi > 30_000) notlar?.yenidenKilitle() }
    override fun onActivityResult(k: Int, s: Int, i: Intent?) { super.onActivityResult(k, s, i); if (SesSayfasi.geldi(this, k, s == RESULT_OK, i)) return; if (k == NotEkrani.KILIT_NO) { notlar?.kilitGeldi(s == RESULT_OK); return }; if (Ekler.geldi(this, k, s, i)) return; if (k == 61) { if (s == RESULT_OK) { sec(3); tablo().dosyaGeldi(k, i) } } else depo?.dosyaGeldi(k, s, i) }
    override fun dispatchKeyEvent(o: android.view.KeyEvent): Boolean = sekme == 3 && sayfa == null && tablo?.acik?.tus(o) == true || sekme == 0 && sayfa == null && notlar?.tus(o) == true || super.dispatchKeyEvent(o)
    override fun dispatchTouchEvent(o: android.view.MotionEvent): Boolean { giris.once(o); val s = super.dispatchTouchEvent(o); giris.sonra(o); return s }
    val sayfaAcik get() = sayfa != null
    override fun onRequestPermissionsResult(k: Int, p: Array<out String>, g: IntArray) { super.onRequestPermissionsResult(k, p, g); if (k == Giris.IZIN) giris.izinGeldi(g.firstOrNull() == 0); depo?.izinGeldi(k, g); hatirlat?.ciz() }
}
