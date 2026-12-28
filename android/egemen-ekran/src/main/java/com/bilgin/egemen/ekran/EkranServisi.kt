package com.bilgin.egemen.ekran

import com.bilgin.soz.trR
import android.Manifest
import android.accessibilityservice.AccessibilityService
import android.accessibilityservice.GestureDescription
import android.annotation.SuppressLint
import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.content.SharedPreferences
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.Path
import android.graphics.PixelFormat
import android.graphics.Rect
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.text.method.LinkMovementMethod
import android.text.method.ScrollingMovementMethod
import android.view.Display
import android.view.Gravity
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import android.view.WindowManager.LayoutParams as LP
import android.view.accessibility.AccessibilityEvent
import android.view.accessibility.AccessibilityNodeInfo
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputMethodManager
import android.widget.EditText
import android.widget.HorizontalScrollView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import com.google.mlkit.vision.common.InputImage
import com.google.mlkit.vision.text.TextRecognition
import com.google.mlkit.vision.text.latin.TextRecognizerOptions
import com.bilgin.soz.Is
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.atomic.AtomicBoolean
import kotlin.math.abs

/** Egemen'in telefondaki gözü ve eli. Ekrana yalnız kullanıcı çağırınca bakar (kenar düğmesi, soru, verilen iş). */
@SuppressLint("ClickableViewAccessibility", "SetTextI18n")
class EkranServisi : AccessibilityService(), SharedPreferences.OnSharedPreferenceChangeListener {
    private lateinit var a: Ayar
    private lateinit var ag: DepoAg
    private lateinit var cz: Cizer
    private lateinit var wm: WindowManager
    private val ana = Handler(Looper.getMainLooper())
    private var halka: View? = null; private var halkaLp: LP? = null
    private var menu: View? = null; private var cip: View? = null
    private var sec: SecGorunum? = null; private var secCubuk: View? = null
    private var kalem: KalemGorunum? = null; private var kalemLp: LP? = null; private var kalemCubuk: View? = null
    private var panel: Panel? = null
    private var okuyucu: Okuyucu? = null

    override fun onServiceConnected() { Tema.sec(this); com.bilgin.soz.ZamanSoz.saniye = { java.util.Calendar.getInstance().get(java.util.Calendar.SECOND) }; Paket.eskiBeyniSil(this)
        a = Ayar(this); ag = DepoAg(a); var sonBag = 0L; ag.baglaniyor = { m -> val t = System.currentTimeMillis(); if (t - sonBag > 15000) { sonBag = t; bildir(m) } }; cz = Cizer(this); wm = getSystemService(WINDOW_SERVICE) as WindowManager
        KutuYazi.ogrenilen = a.solukYazilar; a.izle(this); BU = this; bildirimDinle(); halkaKur(); ana.postDelayed(bakici, 60000); ekraniDinle(); hatirlatBak(); yazSor(800); ana.postDelayed({ uyariCiz() }, 1500); sogudu = -600001; ana.postDelayed({ isin() }, 2500)
    }
    /** 1.0.15: hatırlatmalar 5 dakikada bir telefona alınır; söylendiği anda ayrıca hemen alınır (bitir). */
    private fun hatirlatBak() { if (BU !== this) return; Hatirlat.kur(this); Hatirlat.esitle(this); com.bilgin.defter.Esitleme.kur(this); com.bilgin.defter.Esitleme.simdi(this); ana.postDelayed({ hatirlatBak() }, 300000) }
    /** Yeni sürüme bakar. «Kendiliğinden güncellensin» açıksa ekran kapalıyken sessizce kurar; kapalıysa ya da telefon dokunuş isterse bir kez haber verir. */
    private fun surumeBak() {
        if (BU !== this) return
        otoGuncelle(); if (a.yazMik) SesModeli.oto(this); if (a.yazMik) Kulak.oto(this); Kafa.oto(this); for (p in Paket.hepsi()) p.surdur(this); Anlam.tazele(this, 60_000); SesKaynagi.hazirla(this)
        val p = getSharedPreferences("guncelle", 0); val s = System.currentTimeMillis(); val oto = Guncelleyici.oto(this) && Guncelleyici.izinVar(this)
        if (s - p.getLong("bak", 0) > (if (oto) 3 else 20) * 3600000L || (p.getString("onay", "") != "" && p.getString("onay", "") != p.getString("soylendi", ""))) { p.edit().putLong("bak", s).apply()
            Guncelleyici.bak(this) { y, _ -> if (y != null && panel == null && p.getString("soylendi", "") != y.ad && (!oto || p.getString("onay", "") == y.ad)) { if (EvActivity.onde) return@bak; p.edit().putString("soylendi", y.ad).apply(); cipGoster("Egemen ${y.ad} hazır", "Güncelle", 15000) { startActivity(Intent(this, AyarActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } } } }
        ana.removeCallbacks(bakici); ana.postDelayed(bakici, 3600000)
    }
    private val bakici = Runnable { surumeBak() }
    private val otoci = Runnable { otoGuncelle() }
    private var ekranDinle: android.content.BroadcastReceiver? = null
    private fun otoGuncelle() {
        if (BU !== this || Guncelleyici.suruyor) return
        try {
            val p = getSharedPreferences("guncelle", 0); val s = System.currentTimeMillis()
            val pw = getSystemService(POWER_SERVICE) as android.os.PowerManager; val bm = getSystemService(BATTERY_SERVICE) as android.os.BatteryManager
            val d = OtoKural.Durum(Guncelleyici.oto(this), Guncelleyici.izinVar(this), !pw.isInteractive, SesModeli.inebilir(this), panel != null, (getSystemService(AUDIO_SERVICE) as android.media.AudioManager).mode != android.media.AudioManager.MODE_NORMAL,
                bm.getIntProperty(android.os.BatteryManager.BATTERY_PROPERTY_CAPACITY), bm.isCharging, Hatirlat.kur(this), p.getLong("oto_t", 0))
            if (!OtoKural.simdiMi(d, s)) return
            p.edit().putLong("oto_t", s).apply()
            Guncelleyici.bak(this) { y, _ -> if (y != null && p.getString("onay", "") != y.ad && !(getSystemService(POWER_SERVICE) as android.os.PowerManager).isInteractive) Guncelleyici.kur(this, y, true) }
        } catch (_: Exception) {}      // güncelleme denemesi ekran yardımcısını düşürmesin
    }
    private fun ekraniDinle() {
        if (ekranDinle != null) return
        ekranDinle = object : android.content.BroadcastReceiver() { override fun onReceive(c: android.content.Context, i: Intent) { ana.removeCallbacks(otoci); if (i.action == Intent.ACTION_SCREEN_OFF) { if (izlenen != null) ogretBirak("") else perdeKapat(); panel?.let { if (it.kucuk) it.duraklat() }
            // 1.0.18: telefon uyuyunca bekleme sayacı da duruyordu (kendiliğinden güncelleme gecikirdi); sırası geldiyse 75 saniye uyanık tutulur
            if (Guncelleyici.oto(c) && System.currentTimeMillis() - c.getSharedPreferences("guncelle", 0).getLong("oto_t", 0) > OtoKural.ARA) try { (c.getSystemService(POWER_SERVICE) as android.os.PowerManager).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "egemen:oto").acquire(75000) } catch (_: Exception) {}
            ana.postDelayed(otoci, 60000) } else { if (i.action == Intent.ACTION_SCREEN_ON) { surumeBak(); isin() }; if (a.yazMik) yazSor(400) } } }
        registerReceiver(ekranDinle, android.content.IntentFilter().apply { addAction(Intent.ACTION_SCREEN_OFF); addAction(Intent.ACTION_USER_PRESENT); addAction(Intent.ACTION_SCREEN_ON) })
    }
    override fun onUnbind(i: Intent?): Boolean { BU = null; ana.removeCallbacks(bakici); ana.removeCallbacks(otoci); try { ekranDinle?.let { unregisterReceiver(it) } } catch (_: Exception) {}; ekranDinle = null; hepsiniKapat(); at(halka); halka = null; okuyucu?.kapat(); try { a.birak(this) } catch (_: Exception) {}; return super.onUnbind(i) }
    override fun onInterrupt() {}
    override fun onSharedPreferenceChanged(p: SharedPreferences?, k: String?) { if (k == "dugme2" || k == "yaz_mik" || k == "mik_hep") halkaEsle(); if (k == "hazir_bekle") isin(); if (k == "yaz_mik" && !a.yazMik) yazMik?.kapat(); if (k == "mik_boy") { yazMik?.kapat(); yazMik = null } }
    private var yogunluk = 0
    /** Ekran döndü: pencereler o anda kaldırılmaz (kaldırılınca bazı telefonlarda yeni açılanlar yan kalıyor); dönüş bitince yerleri yeniden hesaplanır. */
    override fun onConfigurationChanged(c: Configuration) { super.onConfigurationChanged(c); if (yogunluk != 0 && yogunluk != c.densityDpi) { yogunluk = c.densityDpi; hepsiniKapat(); at(halka); halka = null; cz = Cizer(this); halkaKur(); return }; yogunluk = c.densityDpi; ana.removeCallbacks(dondu); ana.postDelayed(dondu, 700) }
    private val dondu = Runnable { if (BU === this) { menuKapat(); mikMenuKapat(); if (sec != null) secKapat(); if (kalem != null) kalemKapat(); halkaYer(); mikKoy(); yonBak(0); uyariCiz() } }
    /** Servis pencereleri kaç derece dönük kalmış (olağanı 0). */
    private var donuk = 0; private var listedeYok = false      // telefon kendi pencerelerimizi listelemiyorsa yoklanmaz (düğme boşuna oynamasın)
    private fun yerlestir(p: LP, v: View, sol: Int, ust: Int): Boolean { val (g, y) = boy(); val (cx, cy) = com.bilgin.yaz.MikrofonYeri.istek(sol + p.width / 2, ust + p.height / 2, donuk, g, y); val x1 = cx - p.width / 2; val y1 = cy - p.height / 2; if (v.rotation != -donuk.toFloat()) v.rotation = -donuk.toFloat(); if (p.x == x1 && p.y == y1) return false; p.x = x1; p.y = y1; return true }
    /** Düğme gerçekten istenen yerde ve düz mü: ekrandaki pencerelerin listesinden bakılır, değilse düzeltilir. */
    private fun yonBak(kez: Int) { ana.postDelayed({ if (BU === this && !mikTasiniyor) { val v = yazMik?.gorunum ?: halka; val p = if (v === halka) halkaLp else mikLp
            if (v != null && p != null && v.isAttachedToWindow) { val (g, y) = boy(); val r = Rect(); val w = try { windows.firstOrNull { it.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_ACCESSIBILITY_OVERLAY && it.title?.toString() == p.title?.toString() } } catch (_: Exception) { null }
                if (w != null) { w.getBoundsInScreen(r); val yn = com.bilgin.yaz.MikrofonYeri.yon(p.x + p.width / 2, p.y + p.height / 2, r.centerX(), r.centerY(), g, y, p.width); if (yn != null && yn != donuk) { donuk = yn; halkaYer(); mikKoy(); if (kez < 4) yonBak(kez + 1) } }
                else if (listedeYok) { halkaYer(); mikKoy() } else if (kez in 1..2) { p.x = 400 - p.width / 2; p.y = 650 - p.height / 2; try { wm.updateViewLayout(v, p) } catch (_: Exception) {}; yonBak(3) }      // hiç görünmüyor: her yönde ekranda kalan bir noktaya konup oradan anlaşılır
                else if (kez == 0) yonBak(1) else { listedeYok = true; halkaYer(); mikKoy() } } } }, 350) }

    // ------------------------------------------------------------------ pencere yardımcıları
    private fun lp(w: Int, h: Int, g: Int = Gravity.TOP or Gravity.START, ek: Int = 0) = LP(w, h, LP.TYPE_ACCESSIBILITY_OVERLAY, LP.FLAG_NOT_FOCUSABLE or LP.FLAG_NOT_TOUCH_MODAL or LP.FLAG_LAYOUT_IN_SCREEN or ek, PixelFormat.TRANSLUCENT).apply {
        gravity = g; if (Build.VERSION.SDK_INT >= 28) layoutInDisplayCutoutMode = if (Build.VERSION.SDK_INT >= 30) LP.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS else LP.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
    }
    private fun koy(v: View, p: LP) { try { wm.addView(v, p) } catch (_: Exception) {} }
    private fun at(v: View?) { if (v != null) try { wm.removeView(v) } catch (_: Exception) {} }
    private fun hepsiniKapat() { yazMik?.kapat(); yazMik = null; menuKapat(); cipKapat(); secKapat(); kalemKapat(); panel?.kapat(true) }
    fun bildir(m: String) = Toast.makeText(this, m, Toast.LENGTH_LONG).show()
    /** Ekranın o anki gerçek boyu. 1.0.26: servis, telefon yan çevrilip düzeldikten sonra eski (yan) boyu bildirebiliyor; mikrofon o boya göre konunca ekranın dışına çıkıyordu.
     *  Bu yüzden önce ekranda gerçekten duran pencerelere bakılır. */
    private fun boy(): Pair<Int, Int> { val b = if (Build.VERSION.SDK_INT >= 30) wm.maximumWindowMetrics.bounds.let { it.width() to it.height() } else android.graphics.Point().let { @Suppress("DEPRECATION") wm.defaultDisplay.getRealSize(it); it.x to it.y }
        val g = try { val r = Rect(); var en = 0; var yk = 0; for (w in windows) { if (w.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_ACCESSIBILITY_OVERLAY) continue; w.getBoundsInScreen(r); en = maxOf(en, r.right); yk = maxOf(yk, r.bottom) }; en to yk } catch (_: Exception) { 0 to 0 }
        return com.bilgin.yaz.MikrofonYeri.ekran(b.first, b.second, g.first, g.second) }

    // ------------------------------------------------------------------ kenar düğmesi
    /** Güç düğmesi / köşe hareketi: önceki uygulama öne dönünce kenar düğmesine basılı tutulmuş gibi dinler. */
    private var fiyatSon: com.bilgin.soz.Zincir.Adim.Adres? = null
    private var uyku: android.app.AlarmManager.OnAlarmListener? = null; private var ucBasis = -9999L      // üç kez basınca menü açılır; ilk basışın çağırdığı dinleme o sırada başlamasın
    fun asistan(): Boolean { ana.postDelayed({ if (BU === this && android.os.SystemClock.uptimeMillis() - ucBasis > 1500) { if (panel?.kucuk != true) panelAc(kucuk = true); panel?.asistan() } }, 260); return true }
    private fun halkaIste() = a.dugme || a.dugmeYedek && !(a.bagli || SesModeli.hazirMi(this))
    private fun halkaEsle() { if (halkaIste()) halkaKur() else if (halka != null) { at(halka); halka = null } }
    /** 1.0.36: ses tanıma ile söz anlama bellekte durur, basınca beklenmez. Belleği az telefonda durmaz. */
    private var sogudu = 0L
    private var sozHazir = false
    /** Söz kuralları ilk sözde değil, boştayken arka planda bir kez hazırlanır (telefonda yarım saniyeyi bulabiliyor). */
    private fun sozIsit() { if (sozHazir) return; sozHazir = true; Thread { android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_BACKGROUND); try { val t = android.os.SystemClock.uptimeMillis(); val s = com.bilgin.soz.An.simdi(); com.bilgin.soz.Plan.coz("Feneri aç, sonra yarın dokuzda bankayı hatırlat", s) { false }; com.bilgin.soz.Rahat.sec(com.bilgin.soz.Rahat.coz("Telefonun sesini kapat, uyuyacağım"), s) { false }; if (packageName.endsWith(".deneme")) android.util.Log.i("EgemenSoz", "hazır " + (android.os.SystemClock.uptimeMillis() - t) + " ms") } catch (_: Throwable) {} }.start() }
    fun isin() { if (BU !== this) return; sozIsit(); val am = getSystemService(ACTIVITY_SERVICE) as android.app.ActivityManager; val m = android.app.ActivityManager.MemoryInfo().also { am.getMemoryInfo(it) }
        val olur = a.hazirBekle && a.yazMik && (!am.isLowRamDevice && m.totalMem > 5_000_000_000L || packageName.endsWith(".deneme") && java.io.File(filesDir, "bellek").exists()) && !m.lowMemory && android.os.SystemClock.uptimeMillis() - sogudu > 600000
        if (!olur) { if (SesModeli.tut) { SesModeli.bosalt(); Kafa.bosalt() }; return }; SesModeli.tut = true; SesModeli.sicak(this); Kafa.sicak(this); SesModeli.arka { uygulamalar() }; if (okuyucu == null && a.sesli) okuyucu = Okuyucu(this) }
    private fun sogut() { if (!SesModeli.tut) return; sogudu = android.os.SystemClock.uptimeMillis(); SesModeli.bosalt(); Kafa.bosalt() }
    override fun onLowMemory() { super.onLowMemory(); Kulak.birak(); Buyuk.birak(); sogut() }
    override fun onTrimMemory(s: Int) { super.onTrimMemory(s); @Suppress("DEPRECATION") if (s == android.content.ComponentCallbacks2.TRIM_MEMORY_RUNNING_CRITICAL || s >= android.content.ComponentCallbacks2.TRIM_MEMORY_MODERATE) sogut() }
    // ---- 1.0.36: çalan / susturulan hatırlatma bütün uygulamaların üstünde durur
    private var uyari: View? = null; private var uyariLp: LP? = null
    /** Alarm çalmaya başladı: kart «Sustur» düğmesiyle çizilir, asistan alarmın sesini söz sanmasın diye dinlemeyi bırakır; susunca sürer. */
    fun alarmCaldi() { ana.post { panel?.alarm(); uyariCiz() } }
    fun uyariCiz() { if (BU !== this) return; Tema.sec(this); panel?.ortul(CalActivity.acik); at(uyari); uyari = null; uyariLp = null; val l = try { Hatirlat.ekranda(this) } catch (_: Exception) { emptyList() }; val hr = if (a.harcama) Masraf.bekleyenler(this) else emptyList(); if (l.isEmpty() && hr.isEmpty() || CalActivity.acik) return; val en = (boy().first - cz.dp(20)).coerceAtMost(cz.dp(520))
        val s = cz.sutun().apply { background = cz.kutu(R_.ZEMIN, 18, R_.ASISTAN); elevation = cz.dp(8).toFloat(); setPadding(cz.dp(14), cz.dp(4), cz.dp(4), cz.dp(8)) }; val p = lp(en, -2, Gravity.TOP or Gravity.CENTER_HORIZONTAL).apply { y = a.uyariY.let { if (it < 0) cz.dp(44) else it }.coerceIn(cz.dp(30), maxOf(cz.dp(30), boy().second - cz.dp(200))); title = "EgemenUyari" }
        for ((n, i) in l.takeLast(4).reversed().withIndex()) { val cal = CalServisi.su == i.anahtar; if (n > 0) s.addView(View(this).apply { setBackgroundColor(R_.KENAR) }, LinearLayout.LayoutParams(-1, 1).apply { topMargin = cz.dp(6); rightMargin = cz.dp(10) })
            s.addView(LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; addView(cz.sutun().apply { addView(cz.yazi(Hatirlat.saatYaz(i.ms).replaceFirstChar { if (it == 'i') "İ" else it.uppercase() }, 12.5f, R_.KEHRIBAR)); addView(cz.yazi(i.metin, 17f, R_.YAZI).apply { typeface = android.graphics.Typeface.create("sans-serif-medium", 0); maxLines = 3; ellipsize = android.text.TextUtils.TruncateAt.END; contentDescription = "Hatırlatma: ${i.metin}" }); setOnClickListener { Hatirlat.sayfasi(this@EkranServisi, i) } }, LinearLayout.LayoutParams(0, -2, 1f)); addView(cz.dugme("✕") { Hatirlat.basildi(this@EkranServisi, i, Hatirlat.TAMAM) }.apply { textSize = 20f; background = null; minWidth = cz.dp(52); minHeight = cz.dp(52); contentDescription = "Hatırlatmayı kaldır" }) })
            val bir = Hatirlat.birinci(this, i.metin); val cvp = Hatirlat.cevapsiz(this, i.metin); val yine = Hatirlat.yineVar(this, i.metin); val szz = Hatirlat.sessizMi(this, i.metin); if (cvp || bir || !cal && yine) s.addView(cz.yazi(if (cvp) "${HatirlatMantik.EN_COK_CALMA} kez çaldı, cevap verilmedi" else if (cal || !yine) "Bu kez tamamen kapanır" else "3 dakika sonra bir daha çalar", 13f, if (cvp) R_.TEHLIKE else R_.SOLUK))
            s.addView(LinearLayout(this).apply { if (cal || bir || yine || szz && !cvp) addView(cz.dugme(if (bir) "Tamam, kapat" else "Tamam", true) { Hatirlat.sustur(this@EkranServisi, i) }, LinearLayout.LayoutParams(0, -2, 1.15f).apply { rightMargin = cz.dp(8) }); addView(cz.dugme("10 dk sonra") { Hatirlat.basildi(this@EkranServisi, i, Hatirlat.ERTELE) }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = cz.dp(8) }); if (cal || l.size == 1) addView(cz.dugme("1 saat sonra") { Hatirlat.basildi(this@EkranServisi, i, Hatirlat.ERTELE1) }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = cz.dp(8) }); for (n in 0 until childCount) (getChildAt(n) as? TextView)?.let { cz.tekSatir(it) } }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = cz.dp(4) }) }
        if (l.size > 4) s.addView(cz.yazi("ve ${l.size - 4} hatırlatma daha", 13f, R_.SOLUK)); for ((n, h) in hr.reversed().take(if (l.isEmpty()) 3 else 1).withIndex()) harcamaSatir(s, h, n > 0 || l.isNotEmpty()); if (hr.size > (if (l.isEmpty()) 3 else 1)) s.addView(cz.yazi("ve ${hr.size - (if (l.isEmpty()) 3 else 1)} harcama daha", 13f, R_.SOLUK)); var by = 0f; var oy = 0
        s.setOnTouchListener { _, e -> when (e.actionMasked) { MotionEvent.ACTION_DOWN -> { by = e.rawY; oy = p.y }; MotionEvent.ACTION_MOVE -> { p.y = (oy + (e.rawY - by).toInt()).coerceIn(cz.dp(24), maxOf(cz.dp(24), boy().second - cz.dp(160))); try { wm.updateViewLayout(s, p) } catch (_: Exception) {} }; MotionEvent.ACTION_UP -> if (abs(e.rawY - by) > cz.dp(8)) a.uyariY = p.y }; true }
        uyari = s; uyariLp = p; koy(s, p) }
    private fun halkaKur() {
        if (halka != null || !halkaIste()) return
        val (gen, yuk) = boy(); val b = cz.dp(46)
        val p = lp(b, b).apply { title = "EgemenHalka" }; val (hx, hy) = halkaNokta(gen, yuk)
        val v = HalkaGorunum(this, cz).apply { alpha = .82f }
        var bx = 0f; var by = 0f; var ox = 0; var oy = 0; var sx = 0; var sy = 0; var tas = false; var uzun = false
        val dinlet = Runnable { uzun = true; v.alpha = .82f; panelAc(); panel?.dinleBasla() }      // 1.0.24: basılı tutunca menüye uğramadan dinler
        v.setOnTouchListener { _, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { uzun = false; ana.postDelayed(dinlet, 450); bx = e.rawX; by = e.rawY; halkaNokta(gen = boy().first, yuk = boy().second).let { ox = it.first; oy = it.second }; tas = false; v.alpha = 1f }
                MotionEvent.ACTION_CANCEL -> ana.removeCallbacks(dinlet)
                MotionEvent.ACTION_MOVE -> if (!uzun) if (tas || abs(e.rawX - bx) + abs(e.rawY - by) > cz.dp(10)) { if (!tas) menuKapat(); tas = true; ana.removeCallbacks(dinlet); sx = ox + (e.rawX - bx).toInt(); sy = oy + (e.rawY - by).toInt(); if (yerlestir(p, v, sx, sy)) try { wm.updateViewLayout(v, p) } catch (_: Exception) {} }
                MotionEvent.ACTION_UP -> if (uzun) v.alpha = .82f else {
                    ana.removeCallbacks(dinlet); v.alpha = .82f
                    if (tas) { val (g2, y2) = boy(); a.sagda = sx + b / 2 > g2 / 2; a.y = sy.coerceIn(cz.dp(30), y2 - b - cz.dp(60)); halkaYer() } else v.performClick()
                }
            }
            true
        }
        v.setOnClickListener { if (menu != null) menuKapat() else menuAc() }
        yerlestir(p, v, hx, hy); halka = v; halkaLp = p; koy(v, p); halkaGor()
    }
    private fun halkaNokta(gen: Int, yuk: Int): Pair<Int, Int> { val b = cz.dp(46); return (if (a.sagda) gen - b - cz.dp(2) else cz.dp(2)) to (if (a.y < 0) yuk * 2 / 5 else a.y.coerceIn(cz.dp(30), maxOf(cz.dp(30), yuk - b - cz.dp(60)))) }
    /** Kenar düğmesi: panel açıkken ve Egemen'in kendi ekranında gizlenir. */
    fun halkaGor() { halka?.visibility = if (panel != null || sec != null || EvActivity.onde) View.GONE else View.VISIBLE }
    private fun halkaYer() { val v = halka ?: return; val p = halkaLp ?: return; val (g, y) = boy(); val (x, u) = halkaNokta(g, y); if (yerlestir(p, v, x, u)) try { wm.updateViewLayout(v, p) } catch (_: Exception) {} }

    private fun menuKapat() { at(menu); menu = null }
    /** [mik]: mikrofona üç kez basınca, onun yanında açılır. */
    private fun menuAc(mik: Boolean = false, kenar: Boolean = false) { if (kenar) menuKapat()
        cipKapat(); val s = cz.sutun().apply { background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(8), cz.dp(8), cz.dp(8), cz.dp(8)) }
        fun ek(m: String, ac: String, f: () -> Unit) = s.addView(cz.sutun().apply {
            setPadding(cz.dp(12), cz.dp(8), cz.dp(12), cz.dp(8)); isClickable = true; background = cz.kutu(Color.TRANSPARENT, 10); contentDescription = m
            addView(cz.yazi(m, 16f)); addView(cz.yazi(ac, 12f, R_.SOLUK)); setOnClickListener { menuKapat(); f() }
        }, LinearLayout.LayoutParams(cz.dp(228), -2))
        if (kenar) { ek("Asistan", "Dinler, sesli cevap verir") { mikCerceve.asistan(); yazSor(60) }; ek("Yaz", "Söylediğinizi yazıya döker") { yazMik?.gorunum?.performClick(); yazSor(60) } } else if (!mik) ek("Konuş / sor", "Düğmeye basılı tutunca hemen dinler") { panelAc() }
        ek("Not al", "Boş not açılır") { evAc("yeni") }
        ek("Notlarım", "Notlar, listeler") { evAc("notlar") }
        ek("Hatırlatmalar", "Kurulu olanlar, yapılacaklar") { evAc("hatirlat") }
        ek("Tablolar", "Masraf ve öteki tablolar") { evAc("tablolar") }
        ek("Kâğıt tara", "Kenarını bulur, PDF yapar, yazısını alır") { evAc("tara") }
        ek("Yazı seç", "Resmin, videonun içindeki yazı da olur") { secAc() }
        ek("Kalem", "Ekranın üstüne yazın, çizin") { kalemAc() }
        if (a.dicio && Baska.kurulu(this, Baska.DICIO)) ek("Dicio", "Öteki asistan") { if (!Baska.ac(this, Baska.DICIO)) bildir("Dicio açılamadı.") }
        if (a.komutSatiri) ek("Komut satırı", "Telefonun kendi komutları") { startActivity(Intent(this, KomutActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
        if (mikLp != null) ek("Mikrofon", "Yeri, bu uygulamada gizleme, kapatma") { mikMenuAc() }
        if (kenar) ek("Düğmeye dön", "Mikrofon yine ekranda dursun") { kenardanAl() }
        ek("Ayarlar", "Mikrofon, ses, kenar düğmesi") { startActivity(Intent(this, AyarActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
        val (gn, yuk) = boy()
        s.setOnTouchListener { _, e -> if (e.action == MotionEvent.ACTION_OUTSIDE) menuKapat(); false }
        if (mik) { s.measure(View.MeasureSpec.makeMeasureSpec(gn - cz.dp(16), View.MeasureSpec.AT_MOST), 0); val b = mikBoy(); val sol = if (mikSol + b / 2 > gn / 2) mikSol - s.measuredWidth - cz.dp(6) else mikSol + b + cz.dp(6)
            if (kenar) { val sg = a.kenar == "sag"; s.translationX = (if (sg) 1 else -1) * s.measuredWidth.toFloat(); s.animate().translationX(0f).setDuration(170).start() }
            menu = s; koy(s, lp(-2, -2, ek = LP.FLAG_WATCH_OUTSIDE_TOUCH).apply { title = "EgemenMenu"; x = if (kenar) (if (a.kenar == "sag") gn - s.measuredWidth else 0) else sol.coerceIn(cz.dp(8), maxOf(cz.dp(8), gn - s.measuredWidth - cz.dp(8))); y = (mikUs + b - s.measuredHeight).coerceIn(cz.dp(34), maxOf(cz.dp(34), yuk - s.measuredHeight - cz.dp(56))) }); return }
        menu = s; koy(s, lp(-2, -2, Gravity.TOP or (if (a.sagda) Gravity.END else Gravity.START), LP.FLAG_WATCH_OUTSIDE_TOUCH).apply { x = cz.dp(54); y = (halkaNokta(boy().first, yuk).second - cz.dp(70)).coerceIn(cz.dp(30), maxOf(cz.dp(30), yuk - cz.dp(560))) })
    }
    fun evAc(ne: String, k: String? = null) = startActivity(Intent(this, EvActivity::class.java).putExtra("ac", ne).putExtra("k", k).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    /** 1.0.26: Egemen'in not sayfasındaki mikrofon düğmesi: klavye açılınca kendiliğinden dinlemeye başlar. */
    private var konusSon = 0L
    fun konusBekle() { if (yazMik?.is_?.dinliyor == true) { yazMik?.gorunum?.performClick(); return }; konusSon = android.os.SystemClock.uptimeMillis() + 5000; fun bak() { if (konusSon == 0L || android.os.SystemClock.uptimeMillis() > konusSon) return; yazDenetle(); ana.postDelayed({ bak() }, 250) }; bak() }

    // ------------------------------------------------------------------ ekran resmi (kendi düğmelerimiz görünmeden)
    private fun resimAl(cizimKalsin: Boolean = false, f: (Bitmap?, String) -> Unit) {
        if (Build.VERSION.SDK_INT < 30) { f(null, "Bu Android sürümünde ekran resmi alınamıyor (Android 11 gerekir)."); return }
        val gz = listOfNotNull(uyari, cizgi, halka, menu, cip, izCubuk, yazMik?.gorunum, mikYazi, mikCarpi, mikMenu, panel?.kok, kalemCubuk, if (cizimKalsin) null else kalem).map { it to it.visibility }; gz.forEach { if (it.second == View.VISIBLE) it.first.visibility = View.INVISIBLE }
        fun bit(b: Bitmap?, h: String) { gz.forEach { it.first.visibility = it.second }; f(b, h) }      // çizgi hâlindeyken gizli duran düğme gizli kalır
        fun dene(n: Int) {
            takeScreenshot(Display.DEFAULT_DISPLAY, mainExecutor, object : TakeScreenshotCallback {
                override fun onSuccess(s: ScreenshotResult) {
                    val b = try { Bitmap.wrapHardwareBuffer(s.hardwareBuffer, s.colorSpace)?.copy(Bitmap.Config.ARGB_8888, false) } catch (e: Exception) { null }; s.hardwareBuffer.close()
                    bit(b, if (b == null) "Ekran resmi alınamadı." else "")
                }
                override fun onFailure(k: Int) { if (k == ERROR_TAKE_SCREENSHOT_INTERVAL_TIME_SHORT && n < 4) ana.postDelayed({ dene(n + 1) }, 350) else bit(null, "Bu uygulama ekranının görülmesine izin vermiyor.") }
            })
        }
        ana.postDelayed({ dene(0) }, 160)
    }

    private fun yaziOku(b: Bitmap, f: (List<SecGorunum.Kelime>) -> Unit) {
        val t = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
        t.process(InputImage.fromBitmap(b, 0)).addOnSuccessListener { r ->
            val l = r.textBlocks.flatMap { it.lines }.filter { it.boundingBox != null }.sortedWith(compareBy({ it.boundingBox!!.top / 12 }, { it.boundingBox!!.left }))
            f(l.flatMapIndexed { i, s -> s.elements.filter { it.boundingBox != null }.map { SecGorunum.Kelime(it.text, it.boundingBox!!, i) } }); t.close()
        }.addOnFailureListener { f(emptyList()); t.close() }
    }

    private fun kopyala(m: String) { (getSystemService(CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("Egemen", m)); if (Build.VERSION.SDK_INT < 33) bildir("Kopyalandı") }

    // ------------------------------------------------------------------ nota gönderme
    fun notaGonder(metin: String, resim: Bitmap?, e: JSONObject? = null, sonra: () -> Unit = {}) {
        if (resim == null) { if (metin.isBlank()) { sonra(); return }; val d = com.bilgin.defter.Defter.al(this); val n = d.yazidan(metin, listOf("uygulama", "baslik").mapNotNull { e?.optString(it)?.takeIf { x -> x.isNotBlank() } }.distinct().joinToString(" · ").take(160), e?.optString("adres") ?: ""); sonra()
            cipGoster("✓ Not alındı: «${n.baslik.take(40)}»", "Geri al", 6000) { d.sil(n.k); cipGoster("Geri alındı", null) {} }; return }
        val j = JSONObject().put("metin", metin)
        for (k in listOf("uygulama", "baslik", "adres")) e?.optString(k)?.takeIf { it.isNotEmpty() }?.let { j.put(k, it) }
        ag.yolla("not", j, resim, { c ->
            sonra(); val s = c.optJSONArray("satirlar") ?: JSONArray()
            cipGoster("✓ «${c.optString("baslik")}» notunda", "Geri al") { ag.yolla("geri", JSONObject().put("satirlar", s), null, { cipGoster("Geri alındı", null) {} }, { bildir(it) }) }
        }, { sonra(); cipGoster(it, null, 7000) {} })
    }

    private fun cipKapat() { at(cip); cip = null; ana.removeCallbacksAndMessages("cip") }
    private fun cipGoster(m: String, dugme: String?, sure: Long = 5000, f: () -> Unit) {
        cipKapat()
        val s = cz.satir(cz.yazi(m, 14f).apply { maxWidth = cz.dp(230); setPadding(cz.dp(6), 0, cz.dp(6), 0) }).apply { background = cz.kutu(R_.ZEMIN, 24, R_.KENAR); setPadding(cz.dp(10), cz.dp(5), cz.dp(6), cz.dp(5)); minimumHeight = cz.dp(48) }
        if (dugme != null) s.addView(cz.dugme(dugme, true) { cipKapat(); f() })
        s.addView(cz.dugme("✕") { cipKapat() }.apply { background = null; contentDescription = "Bildirimi kapat" })
        cip = s; koy(s, lp(-2, -2, Gravity.TOP or Gravity.CENTER_HORIZONTAL).apply { y = cz.dp(120) })      // üstteki arama kutusunu örtmez
        ana.postAtTime({ cipKapat() }, "cip", android.os.SystemClock.uptimeMillis() + sure)
    }

    // ------------------------------------------------------------------ herhangi bir uygulamada elle seçilen yazı
    private var secSon = ""; private var secPak = ""
    // ---------------------------------------------------------------- 1.0.17: klavye üstündeki mikrofon (YazMikrofonu)
    private val YAZMA_PAKET = Regex("bank|garanti|akbank|ziraat|yapikredi|finans|papara|enpara|wallet|cuzdan|edevlet|turkiye.gov|authenticator|keepass|1password|bitwarden")
    private var yazMik: YazMikrofonu? = null
    private val yazBak = Runnable { yazDenetle() }
    private fun yazSor(ms: Long = 250) { ana.removeCallbacks(yazBak); ana.postDelayed(yazBak, ms) }
    private fun klavyeUst(): Int? { val k = try { windows.firstOrNull { it.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_INPUT_METHOD } } catch (e: Exception) { null } ?: return null
        val r = Rect(); k.getBoundsInScreen(r); val h = boy().second; return if (r.height() > cz.dp(120) && r.top in h / 5 until h - cz.dp(100)) r.top else null }
    private inner class DugumAlan(val n: AccessibilityNodeInfo) : YazMikrofonu.Alan {
        override fun tazele() = try { n.refresh() && n.isFocused && n.isEditable && !YazMikrofonu.sifreMi(n.isPassword, n.inputType) } catch (e: Exception) { false }
        /** Klavye indirilince kimi uygulama odağı bırakır: kutu yerinde ve başka kutuya geçilmediyse aynı kutuya yazılır. */
        override fun surer() = try { n.refresh() && n.isEditable && !YazMikrofonu.sifreMi(n.isPassword, n.inputType) && (n.isFocused || n.isVisibleToUser && baskaKutu(n) == null) } catch (e: Exception) { false }
        private var ipucu: String? = null; private var bakildi = false; private var yazdigim: String? = null
        /** İlk okuyuşta bir kez bakılır; sonra yalnız kutunun yazısı değiştiyse yeniden (mikrofonun kendi yazdığı hep gerçektir). */
        override val metin: String get() { val y = KutuYazi.ham(n); if (y == yazdigim) return y; if (bakildi && y == ipucu) return ""; val s = ipucu; val z = yazdigim; if (s != null && z != null && y.startsWith(s) && y.substring(s.length).trim() == z.trim()) return z      // sayfa soluk yazısını kaldırmamış
            if (!bakildi || yazdigim != null && y.isNotEmpty()) { bakildi = true; val g = KutuYazi.oku(n); if (g.isEmpty() && y.isNotEmpty()) ipucu = y; return g }; return y }
        /** 1.0.51: web sayfası kutuları (Chrome, sayfa tabanlı uygulamalar) imleci çoğu kez «başta» bildirir; ikinci söz birincinin önüne yazılıyordu. Orada ve kendi yazdığımız yazıda 0'a inanılmaz, sona yazılır. */
        override val imlec: Int get() { val m = metin; val t = n.textSelectionStart; return if (t in 1..m.length) t else if (t == 0 && m.isNotEmpty() && m != yazdigim && !webMi()) 0 else m.length }
        private fun webMi() = n.extras?.containsKey("AccessibilityNodeInfo.chromeRole") == true
        override fun yaz(metin: String, imlec: Int): Boolean {
            if (!n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, metin) })) return false
            yazdigim = metin.ifEmpty { null }
            imlecKoy(imlec); val k = ++imSay; if (webMi() && imlec >= metin.length) sonaKay()
            if (webMi()) for (ms in longArrayOf(150, 500)) ana.postDelayed({ try { if (k == imSay && n.refresh() && n.isFocused && KutuYazi.ham(n).trim() == metin.trim() && n.textSelectionStart != imlec) imlecKoy(imlec); if (k == imSay && imlec >= metin.length) sonaKay() } catch (_: Exception) {} }, ms)
            return true
        }
        private var imSay = 0
        /** 1.0.52: sayfadaki düz yazı kutusu (textarea) yeni yazıda başa sarıyor, uzun sözde yazılanın sonu görünmüyordu. Kutu kayabiliyorsa sonuna kaydırılır. */
        private fun sonaKay() { try { if (n.isScrollable) for (i in 0 until 4) if (!n.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_SCROLL_DOWN.id)) break } catch (_: Exception) {} }
        /** 1.0.51: tarayıcı yeni yazıyı biraz sonra tanıyor, hemen verilen imleç yeri boşa gidiyor ve imleç yazının BAŞINDA kalıyordu; konuşup klavyeden sürdürünce harfler başa yazılıyordu. Orada kısa süre sonra yeniden konur. */
        private fun imlecKoy(i: Int) = n.performAction(AccessibilityNodeInfo.ACTION_SET_SELECTION, Bundle().apply { putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_START_INT, i); putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_END_INT, i) })
        override fun soluk(yazi: String) { val k = KutuYazi.anahtar(yazi); if (k.length >= 4) { a.solukGor(k); KutuYazi.ogrenilen = a.solukYazilar; bakildi = false; if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenYaz", "soluk «$k» ${k in KutuYazi.ogrenilen}") } }
        override fun ayniMi(o: YazMikrofonu.Alan) = o is DugumAlan && o.n == n
    }
    private fun baskaKutu(n: AccessibilityNodeInfo): AccessibilityNodeInfo? = try { findFocus(AccessibilityNodeInfo.FOCUS_INPUT)?.takeIf { it.isEditable && it.isFocused && it != n } } catch (_: Exception) { null }
    /** Mikrofona basıldı, odakta kutu yok: öndeki uygulamanın yazı yeri klavye açılmadan seçilir. Şifre kutusuna ve korunan uygulamaya dokunulmaz. Yer yoksa nasıl konuşulacağı söylenir. */
    private fun yerBul(sonra: (YazMikrofonu.Alan?) -> Unit) {
        val e = EkranOku(this); val o = if (Komut.yasak(e.paket) || YAZMA_PAKET.containsMatchIn(e.paket.lowercase())) null else e.ogeler.filter { it.yaz && !it.sifre && !korunan(it.dugum) }.maxByOrNull { it.yer.bottom }
        if (o == null) { sonra(null); yerYok(); return }
        o.dugum.performAction(AccessibilityNodeInfo.ACTION_FOCUS)
        ana.postDelayed({ if (BU === this) { val a = DugumAlan(o.dugum); if (a.tazele()) sonra(a) else { o.dugum.performAction(AccessibilityNodeInfo.ACTION_CLICK); ana.postDelayed({ if (BU === this) (yazAlani() ?: DugumAlan(o.dugum).takeIf { it.surer() }).let { x -> sonra(x); if (x == null) yerYok() } }, 700) } } }, 180)
    }
    /** Kısa dokunuş asistanı açmaz (yanlışlıkla açılmasın); yalnız basılı tutmak açar. */
    private fun yerYok() = bildir("Burada yazacak yer yok." + (listOf(2 to "mikrofona iki kez dokunun", 0 to "mikrofona basılı tutun", 3 to "mikrofona üç kez dokunun").firstOrNull { a.hareket(it.first) == "asistan" }?.let { " Asistan için ${it.second}." } ?: ""))
    /** Mikrofon klavyesizken de dursun mu: kilit ekranında, yan tutulan ekranda (video), Egemen'in kendi sayfalarında ve gizlenen uygulamalarda durmaz. */
    private fun hepMi(): Boolean { if (!a.mikHep || !a.yazMik || yatay() || EvActivity.onde) return false; if ((getSystemService(KEYGUARD_SERVICE) as android.app.KeyguardManager).isKeyguardLocked) return false
        val k = try { rootInActiveWindow } catch (_: Exception) { null } ?: return true; val pk = k.packageName?.toString() ?: return true; return pk != packageName && !gizliMi(pk) && !YAZMA_PAKET.containsMatchIn(pk.lowercase()) }
    private var odakSon: AccessibilityNodeInfo? = null
    /** Yazı yazılan kutu (şifre kutusu da olabilir; ayıklayan [yazAlani]).
     *  1.0.19 (25.12: «senin uygulamanda o mikrofon gözükmüyor»): kimi uygulamanın yazı kutusu «odak kimde» sorusuna cevap vermiyor ya da kutu yerine çerçevesini gösteriyor;
     *  o zaman öndeki pencerede odaktaki yazı kutusu tek tek aranır. */
    private fun odakKutu(): AccessibilityNodeInfo? {
        fun uyar(n: AccessibilityNodeInfo?) = n != null && n.isFocused && n.isEditable
        try { odakSon?.let { if (it.refresh() && uyar(it) && it.isVisibleToUser) return it } } catch (_: Exception) {}
        odakSon = null
        val n = try { findFocus(AccessibilityNodeInfo.FOCUS_INPUT) } catch (_: Exception) { null }
        if (uyar(n)) { odakSon = n; return n }
        val sira = ArrayDeque<AccessibilityNodeInfo>(); n?.let { sira.add(it) }
        try { rootInActiveWindow?.let { sira.add(it) } } catch (_: Exception) {}
        var kalan = 800; val son = android.os.SystemClock.uptimeMillis() + 400
        while (sira.isNotEmpty() && kalan-- > 0 && android.os.SystemClock.uptimeMillis() < son) {
            val x = sira.removeFirst(); if (uyar(x)) { odakSon = x; return x }
            try { for (i in 0 until x.childCount) x.getChild(i)?.let { sira.add(it) } } catch (_: Exception) {}
        }
        return null
    }
    private fun korunan(n: AccessibilityNodeInfo) = YazMikrofonu.sifreMi(n.isPassword, n.inputType) || YAZMA_PAKET.containsMatchIn(n.packageName?.toString()?.lowercase() ?: "")
    private fun yazAlani(): YazMikrofonu.Alan? = try { odakKutu()?.let { n -> if (korunan(n)) null else DugumAlan(n).takeIf { it.tazele() } } } catch (e: Exception) { null }
    private fun yazDenetle() {
        if (BU !== this) return; if ((halka != null) != halkaIste()) halkaEsle(); val kucukP = panel?.kucuk == true
        val konus = android.os.SystemClock.uptimeMillis() < konusSon; val acikMi = (a.yazMik || konus || yazMik?.is_?.suruyor == true) && (a.bagli || SesModeli.hazirMi(this)) && (panel == null || kucukP) && sec == null && kalem == null && !Giris.dinliyor
        val ust = if (acikMi) klavyeUst() else null
        if (kucukP) panel?.klavye(ust ?: try { klavyeUst() } catch (_: Exception) { null })
        val hep = acikMi && ust == null && (hepMi() || kucukP && yazMik?.acik == true)
        if (ust == null && !hep && yazMik?.acik != true) { if (mikYazi != null) { at(mikYazi); mikYazi = null; mikYaziLp = null }; return }
        val m = yazMik ?: YazMikrofonu(this, cz, { yazAlani() }, mikCerceve, { g -> sesYolu(g) }, { p -> mikrofonAc(p) },
            { if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) true else { startActivity(Intent(this, AyarActivity::class.java).putExtra("mikrofon", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); false } },
            { kopyala(it) }, { s -> yerBul(s) }, { soz, simdi -> adOgren(soz, simdi) }, { a.hareket(it) }).also { yazMik = it }
        val kutu = try { if (ust != null) odakKutu() else if (hep) findFocus(AccessibilityNodeInfo.FOCUS_INPUT) else null } catch (e: Exception) { null }
        val uygunsuz = kutu != null && try { korunan(kutu) || gizliMi(kutu.packageName) } catch (e: Exception) { false }
        if ((a.mikHep || kucukP) && a.yazMik && acikMi && !uygunsuz && (hep || ust != null && !EvActivity.onde)) m.hepAcik() else m.denetle((ust != null || m.is_?.suruyor == true) && !uygunsuz, kesin = uygunsuz || !acikMi)
        if (m.acik && (ust != null || hep) && !mikTasiniyor) { if (ust != null) mikUst = ust; mikKoy(); engelBak() }      // klavye büyüyüp küçülünce yanında kalır
        if (konus && m.acik && kutu?.packageName == packageName) { konusSon = 0; if (m.is_?.suruyor != true) m.gorunum?.performClick() }
        m.gorunum?.visibility = if (EvActivity.notAcik && kutu?.packageName == packageName && m.is_?.suruyor != true) View.INVISIBLE else View.VISIBLE      // not sayfasının kendi mikrofon düğmesi var
        m.gorunum?.alpha = if (hep && m.is_?.suruyor != true && panel?.konusma != true) .8f else 1f; if (kucukP) m.asistanHal(panel?.konusma == true)
        kenarCiz()
        if (m.acik && !(hep && m.is_?.suruyor != true)) yazSor(if (m.bekliyor) 250 else 700)      // boşta beklerken yoklama yok (pil): ekran değişince Android haber verir
             // düğme görünürken klavyenin kapanması izlenir
    }
    private fun gizliMi(p: CharSequence?) = p != null && p.toString() in a.mikGizli

    // ---------------- 1.0.22: mikrofonun yeri (kullanıcı sürükler), yanındaki yazı, basılı tutunca küçük menü
    private var mikUst = 0; private var mikLp: LP? = null; private var mikTasiniyor = false; private var mikBas = 0 to 0; private var mikYazi: TextView? = null; private var mikYaziLp: LP? = null; private var mikMenu: View? = null
    private fun mikBoy() = cz.dp(a.mikBoy)
    private fun yatay() = boy().let { it.first > it.second }
    private fun mikYeri(): Pair<Int, Int> { val (x, u) = if (a.kenar.isEmpty() || mikTasiniyor) mikYeri0() else kenarNokta(); val k = panel?.takeIf { it.kucuk }?.kartUst() ?: return x to u; return x to minOf(u, maxOf(cz.dp(30), k - mikBoy() - cz.dp(8))) }
    private fun mikYeri0(): Pair<Int, Int> { val (g, y) = boy(); val (x, u) = com.bilgin.yaz.MikrofonYeri.koy(com.bilgin.yaz.MikrofonYeri.coz(a.mikYer(yatay())), g, y, mikUst, mikBoy(), cz.y, cz.dp(30)); return if (u + mikBoy() / 2 > mikUst || elYeri == onPak) x to u else com.bilgin.yaz.MikrofonYeri.kac(x, u, mikBoy(), engel + listOfNotNull(halka?.let { val b = cz.dp(46); val (hx, hy) = halkaNokta(g, y); com.bilgin.yaz.MikrofonYeri.Alan(hx, hy, hx + b, hy + b) }), g, cz.dp(30), cz.dp(6), cz.dp(260)) }
    /** Yazılan uygulamanın düğmeleri ve yazı kutuları: mikrofon bunların üstünde durmaz. Ayrı işte toplanır, ekranı bekletmez. */
    @Volatile private var engel: List<com.bilgin.yaz.MikrofonYeri.Alan> = emptyList(); private var engelZaman = 0L; @Volatile private var engelSuruyor = false
    private fun engelBak() { val z = android.os.SystemClock.uptimeMillis(); if (engelSuruyor || z - engelZaman < 600) return; engelSuruyor = true; engelZaman = z
        Thread { val l = try { engelTopla() } catch (_: Exception) { null }; ana.post { engelSuruyor = false; if (l != null && l != engel) { engel = l; if (BU === this && !mikTasiniyor && yazMik?.acik == true) mikKoy() } } }.start() }
    private fun engelTopla(): List<com.bilgin.yaz.MikrofonYeri.Alan>? { val kok = rootInActiveWindow ?: return null; val l = ArrayList<com.bilgin.yaz.MikrofonYeri.Alan>(); val r = Rect(); val sira = ArrayDeque<AccessibilityNodeInfo>(); sira.add(kok); var kalan = 900; val son = android.os.SystemClock.uptimeMillis() + 500
        while (sira.isNotEmpty() && kalan-- > 0 && android.os.SystemClock.uptimeMillis() < son) { val n = sira.removeFirst(); if (!n.isVisibleToUser) continue; n.getBoundsInScreen(r)
            if ((n.isClickable || n.isEditable) && r.width() > 0 && r.height() in 1..cz.dp(if (n.isEditable) 220 else 96) && (n.isEditable || r.width() <= cz.dp(120) || n.className?.endsWith("Button") == true)) l.add(com.bilgin.yaz.MikrofonYeri.Alan(r.left, r.top, r.right, r.bottom))
            for (i in 0 until n.childCount) n.getChild(i)?.let { sira.add(it) } }
        return l }
    private fun mikKoy() { val v = yazMik?.gorunum ?: return; val p = mikLp ?: return; val (x, y) = mikYeri(); mikSol = x; mikUs = y; if (yerlestir(p, v, x, y)) { try { wm.updateViewLayout(v, p) } catch (_: Exception) {}; mikYaziKoy() } }
    private var mikSol = 0; private var mikUs = 0      // düğmenin ekranda görünmesi istenen yeri
    private fun mikYaziKoy() { val t = mikYazi ?: return; val q = mikYaziLp ?: return; val b = mikBoy(); val g = boy().first; val sagda = mikSol + b / 2 > g / 2
        t.measure(View.MeasureSpec.makeMeasureSpec(g - b - cz.dp(24), View.MeasureSpec.AT_MOST), 0)
        q.x = if (sagda) maxOf(0, mikSol - t.measuredWidth - cz.dp(6)) else mikSol + b + cz.dp(6); q.y = mikUs + (b - t.measuredHeight) / 2; try { wm.updateViewLayout(t, q) } catch (_: Exception) {} }
    // ---------------- 1.0.37: kenar paneli
    private var onPak = ""; private var elYeri: String? = null      // kullanıcının mikrofonu bıraktığı uygulama: orada tam bıraktığı yerde durur
    private var disari = 0; private var cizgi: KenarGorunum? = null; private var cizgiLp: LP? = null
    private fun mikBasX() = if (mikTasiniyor) mikBas.first else mikSol
    private fun kenarNokta(): Pair<Int, Int> { val (g, y) = boy(); return (if (a.kenar == "sol") 0 else g - mikBoy()) to (y * a.kenarY / 1000).coerceIn(cz.dp(30), maxOf(cz.dp(30), y - mikBoy() - cz.dp(60))) }
    /** Mikrofon çizgiye çekilir; yazarken ve asistan açıkken düğme olarak görünür, bitince yeniden çizgi olur. */
    private fun kIz(m: String) { if (packageName.endsWith(".deneme")) android.util.Log.i("EgemenKenarIz", m) }
    fun kenaraAl(sagda: Boolean) { kIz("kenara sagda=$sagda disari=$disari sol=$mikSol ust=$mikUs"); a.kenarY = mikUs * 1000 / maxOf(1, boy().second); a.kenar = if (sagda) "sag" else "sol"; mikTasiniyor = false; cizgiKapat(); mikKoy(); kenarCiz() }
    fun kenardanAl() { a.kenar = ""; cizgiKapat(); mikKoy(); kenarCiz() }
    private fun cizgiKapat() { at(cizgi); cizgi = null; cizgiLp = null }
    private fun cizgide() = a.kenar.isNotEmpty() && !mikTasiniyor && yazMik?.is_?.suruyor != true && panel?.kucuk != true
    private fun kenarCiz() { if (mikTasiniyor && cizgi != null) return      // parmak çizgiden taşırken çizgi kaldırılırsa bırakıldığı hiç duyulmuyordu
        val m = yazMik?.gorunum; if (m == null || !cizgide()) { cizgiKapat(); if (m != null && a.kenar.isNotEmpty()) m.visibility = View.VISIBLE; return }; m.visibility = View.GONE; val (g, y) = boy(); val en = cz.dp(24); val yk = cz.dp(96); val sagda = a.kenar == "sag"; val u = (y * a.kenarY / 1000).coerceIn(cz.dp(30), maxOf(cz.dp(30), y - yk - cz.dp(60)))
        cizgi?.let { v -> cizgiLp?.let { p -> if (yerlestir(p, v, if (sagda) g - en else 0, u)) try { wm.updateViewLayout(v, p) } catch (_: Exception) {} }; return }
        val v = KenarGorunum(this, cz, sagda).apply { contentDescription = "Kenar paneli" }; val p = lp(en, yk, ek = LP.FLAG_LAYOUT_NO_LIMITS).apply { title = "EgemenKenar" }; yerlestir(p, v, if (sagda) g - en else 0, u); var bx = 0f; var by = 0f; var oy = 0; var tut = false; var oldu = false
        val tutunca = Runnable { if (oldu) return@Runnable; tut = true; v.alpha = 0f; mikTasiniyor = true; yazMik?.gorunum?.visibility = View.VISIBLE; val n = kenarNokta(); mikSol = n.first; mikUs = n.second; mikBas = mikSol to mikUs; mikLp?.let { q -> yazMik?.gorunum?.let { w -> if (yerlestir(q, w, mikSol, mikUs)) try { wm.updateViewLayout(w, q) } catch (_: Exception) {} } } }
        v.setOnTouchListener { _, e -> when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { bx = e.rawX; by = e.rawY; oy = u; tut = false; oldu = false; v.isPressed = true; ana.postDelayed(tutunca, 420) }
                MotionEvent.ACTION_MOVE -> { val ic = if (sagda) bx - e.rawX else e.rawX - bx; if (tut) mikCerceve.surukle((e.rawX - bx).toInt(), (e.rawY - by).toInt()) else if (!oldu && ic > cz.dp(18)) { oldu = true; ana.removeCallbacks(tutunca); v.isPressed = false; menuAc(true, true) } else if (abs(e.rawY - by) > cz.dp(14) && !oldu) { oldu = true; ana.removeCallbacks(tutunca) } }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> { ana.removeCallbacks(tutunca); v.isPressed = false; if (tut) { mikTasiniyor = false; val icte = if (sagda) mikSol < g - mikBoy() - cz.dp(20) else mikSol > cz.dp(20); if (icte) { val x = mikSol; val yy = mikUs; a.kenar = ""; mikSol = x; mikUs = yy; disari = x; mikCerceve.birak(); cizgiKapat() } else { a.kenarY = mikUs * 1000 / maxOf(1, y); cizgiKapat(); kenarCiz() } } else if (!oldu && e.actionMasked == MotionEvent.ACTION_UP) v.performClick() } }; true }
        v.setOnClickListener { yazMik?.gorunum?.performClick(); yazSor(60) }; cizgi = v; cizgiLp = p; koy(v, p) }
    private var mikCarpi: View? = null
    private val mikCerceve = object : YazMikrofonu.Cerceve {
        override fun ac(dugme: View) { engel = emptyList(); engelZaman = 0; mikUst = klavyeUst() ?: (if (mikUst > 0 && !yatay()) mikUst else boy().second * 62 / 100); val (x, y) = mikYeri(); mikTasiniyor = false; mikSol = x; mikUs = y; mikLp = lp(mikBoy(), mikBoy(), ek = LP.FLAG_LAYOUT_NO_LIMITS).also { it.title = "EgemenMik"; yerlestir(it, dugme, x, y); koy(dugme, it) }; yonBak(0) }
        override fun carpi(v: Boolean) { at(mikCarpi); mikCarpi = null; if (!v || !a.mikCarpi || donuk != 0 || mikTasiniyor) return; val b = mikBoy(); val k = cz.dp(40); val sagda = mikSol + b / 2 > boy().first / 2
            val t = cz.dugme("✕") { yazMik?.sil() }.apply { textSize = 15f; background = cz.kutu(R_.ZEMIN, 20, R_.KENAR); minHeight = k; minWidth = k; setPadding(0, 0, 0, 0); contentDescription = "Söylediğimi sil"; elevation = cz.dp(3).toFloat() }
            mikCarpi = t; koy(t, lp(k, k, ek = LP.FLAG_LAYOUT_NO_LIMITS).also { it.title = "EgemenCarpi"; it.x = if (sagda) mikSol - k - cz.dp(4) else mikSol + b + cz.dp(4); it.y = mikUs + (b - k) / 2 }) }
        override fun silindi(geri: () -> Unit) = cipGoster("Söylediğiniz silindi", "Geri al", 6000, geri)
        override fun kapat(dugme: View) { at(mikCarpi); mikCarpi = null; cizgiKapat(); mikMenuKapat(); at(dugme); mikLp = null; mikTasiniyor = false }
        override fun yazi(m: String) {
            if (m.isEmpty() || donuk != 0 || yazMik?.acik != true) { at(mikYazi); mikYazi = null; mikYaziLp = null; return }
            mikYazi?.let { it.text = m; mikYaziKoy(); return }
            val t = cz.yazi(m, 13f).apply { maxLines = 1; background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(12), cz.dp(7), cz.dp(12), cz.dp(7)) }; mikYazi = t
            mikYaziLp = lp(-2, -2, ek = LP.FLAG_NOT_TOUCHABLE).also { it.title = "EgemenMikYazi" }; mikYaziKoy(); koy(t, mikYaziLp!!)
        }
        override fun degdi(x: Int, y: Int) { val p = mikLp ?: return; val (g, b) = boy(); val yn = com.bilgin.yaz.MikrofonYeri.yon(p.x + p.width / 2, p.y + p.height / 2, x, y, g, b, p.width * 3 / 4) ?: return; if (yn != donuk) { donuk = yn; ana.postDelayed({ if (!mikTasiniyor) { halkaYer(); mikKoy() } }, 400) } }
        override fun surukle(dx: Int, dy: Int) { disari = mikBasX() + dx; val v = yazMik?.gorunum ?: return; val p = mikLp ?: return; if (!mikTasiniyor) { mikTasiniyor = true; mikBas = mikSol to mikUs; mikMenuKapat(); at(mikCarpi); mikCarpi = null }
            val (g, y) = boy(); val b = mikBoy(); mikSol = (mikBas.first + dx).coerceIn(0, maxOf(0, g - b)); mikUs = (mikBas.second + dy).coerceIn(cz.dp(30), maxOf(cz.dp(30), y - b)); if (yerlestir(p, v, mikSol, mikUs)) try { wm.updateViewLayout(v, p) } catch (_: Exception) {}; mikYaziKoy() }
        override fun birak() { kIz("birak kenar=${a.kenar} disari=$disari sol=$mikSol bas=$mikBas"); val p = mikLp ?: return; mikTasiniyor = false; val gn = boy().first; val it_ = cz.dp(16); if (a.kenar.isEmpty() && (disari > gn - mikBoy() + it_ || disari < -it_)) { kenaraAl(disari > 0); return }; if (a.kenar.isNotEmpty()) { mikKoy(); return }; klavyeUst()?.let { mikUst = it }; elYeri = onPak; a.mikYerYaz(yatay(), com.bilgin.yaz.MikrofonYeri.yaz(com.bilgin.yaz.MikrofonYeri.oku(mikSol, mikUs, boy().first, mikUst, mikBoy(), cz.y))); mikKoy(); engelZaman = 0; engelBak() }
        override fun menu() { ucBasis = android.os.SystemClock.uptimeMillis(); panel?.let { if (it.kucuk) it.duraklat() }; mikMenuKapat(); if (menu != null) menuKapat() else menuAc(true) }
        override fun asistan() { mikMenuKapat(); if (panel == null || panel?.kucuk != true) panelAc(kucuk = true); panel?.asistan() }
        override fun eylem(ad: String) { ucBasis = android.os.SystemClock.uptimeMillis(); mikMenuKapat(); if (ad == "ayar") startActivity(Intent(this@EkranServisi, AyarActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) else evAc(ad) }
        override fun asistanBirak() { panel?.let { if (it.kucuk && it.bosMu) it.kapat(true) } }
        override fun asistanBas(): Boolean { val p = panel ?: return false; if (!p.kucuk) return false; p.bas(); return true }
    }
    /** Ayarlardaki «Yerini başa al»: düğme baştan kurulur. */
    fun mikrofonuYenile() { donuk = 0; listedeYok = false; yazMik?.kapat(); yazMik = null; halkaYer(); yazSor() }
    private fun mikMenuKapat() { at(mikMenu); mikMenu = null }
    private fun mikMenuAc() {
        mikMenuKapat(); val p = mikLp ?: return; val pk = try { (odakKutu() ?: rootInActiveWindow)?.packageName?.toString() } catch (e: Exception) { null }
        val s = cz.sutun().apply { background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(6), cz.dp(6), cz.dp(6), cz.dp(6)) }
        fun ek(m: String, f: () -> Unit) = s.addView(cz.dugme(m) { mikMenuKapat(); f() }.apply { background = null; gravity = Gravity.CENTER_VERTICAL }, LinearLayout.LayoutParams(-1, -2))
        s.addView(cz.yazi("Sürükleyip istediğiniz yere bırakın", 12.5f, R_.SOLUK).apply { setPadding(cz.dp(13), cz.dp(6), cz.dp(13), cz.dp(4)) })
        if (a.kenar.isEmpty()) ek("Kenara al, çizgi olsun") { kenaraAl(mikSol + mikBoy() / 2 > boy().first / 2) } else ek("Düğme olarak dursun") { kenardanAl() }
        ek("Yerini başa al") { a.kenar = ""; cizgiKapat(); a.mikYerSil(); mikKoy() }
        if (pk != null) ek("Bu uygulamada gösterme") { a.mikGizli = a.mikGizli + pk; yazMik?.kapat(); bildir("Bu uygulamada çıkmaz. Ayarlardan geri açılır.") }
        if (a.mikHep) ek("Klavye kapalıyken durmasın") { a.mikHep = false; mikrofonuYenile(); bildir("Artık yalnız klavye açıkken çıkar. Egemen ayarlarından geri açılır.") }
        ek("Mikrofonu kapat") { a.yazMik = false; yazMik?.kapat(); bildir("Kapandı. Egemen ayarlarından geri açılır.") }
        ek("Ayarlar") { startActivity(Intent(this, AyarActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
        s.setOnTouchListener { _, e -> if (e.action == MotionEvent.ACTION_OUTSIDE) mikMenuKapat(); false }
        val (g, yk) = boy(); s.measure(View.MeasureSpec.makeMeasureSpec(g - cz.dp(16), View.MeasureSpec.AT_MOST), 0); val b = mikBoy()
        mikMenu = s; koy(s, lp(-2, -2, ek = LP.FLAG_WATCH_OUTSIDE_TOUCH).apply { x = (mikSol + b / 2 - s.measuredWidth / 2).coerceIn(cz.dp(8), maxOf(cz.dp(8), g - s.measuredWidth - cz.dp(8))); y = if (mikUs - s.measuredHeight - cz.dp(8) > cz.dp(30)) mikUs - s.measuredHeight - cz.dp(8) else minOf(mikUs + b + cz.dp(8), yk - s.measuredHeight) })
    }

    /** Öndeki uygulamanın ekranında görünen yazılar (yalnız söylenen adı doğru yazmak için); korunan uygulamalarda ve şifre kutularında boş. En çok 120 ms sürer. */
    fun ekranYazilari(): List<String> { val l = ArrayList<String>(); val kok = try { rootInActiveWindow } catch (_: Exception) { null } ?: return l; if (YAZMA_PAKET.containsMatchIn(kok.packageName?.toString()?.lowercase() ?: "")) return l
        val s = ArrayDeque<AccessibilityNodeInfo>(); s.add(kok); var kalan = 500; val son = android.os.SystemClock.uptimeMillis() + 120
        while (s.isNotEmpty() && kalan-- > 0 && android.os.SystemClock.uptimeMillis() < son) try { val n = s.removeFirst(); if (!n.isVisibleToUser || n.isPassword) continue; n.text?.let { l.add(it.take(400).toString()) }; for (i in 0 until n.childCount) n.getChild(i)?.let { s.add(it) } } catch (_: Exception) {}
        return l }
    /** Mikrofonun yazdığı adı kullanıcı elle düzelttiyse kişisel sözlüğe girer. false: öğrenilecek bir şey yok, bakmayı sürdür. */
    private fun adOgren(soz: String, simdi: String): Boolean { val (d, ad) = com.bilgin.soz.Sozluk.fark(soz, simdi) { SesKaynagi.turkceMi(it) } ?: return false; val once = Ogrenme.sozluk(this); Ogrenme.sozlukYaz(this, com.bilgin.soz.Sozluk.ekle(once, ad, d)); if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenOgren", "sözlük «$d» → «$ad»")
        cipGoster("«$ad» yazılışını öğrendim.", "Geri al", 5000) { Ogrenme.sozlukYaz(this, once) }; return true }
    private fun sesYolu(g: com.bilgin.yaz.DepoBaglansi.GeriCagri) = SesKaynagi.yol(this, a, ana, g) { yazMik?.yerel = true }
    private fun mikrofonAc(p: (ByteArray) -> Unit) = SesKaynagi.mikrofon(this, p)

    /** Bildirimlere yalnız kullanıcı «Banka bildiriminden masraf» ayarını açtıysa bakılır; kapalıyken Android bu olayları hiç göndermez. */
    fun bildirimDinle() { val i = serviceInfo ?: return; val b = AccessibilityEvent.TYPE_NOTIFICATION_STATE_CHANGED; val y = AccessibilityEvent.TYPE_VIEW_TEXT_CHANGED
        var t = i.eventTypes and (b or y).inv(); if (a.harcama || a.kargo) t = t or b; if (izlenen != null) t = t or y; if (t != i.eventTypes) { i.eventTypes = t; serviceInfo = i } }

    // ---------------------------------------------------------------- 1.0.40: kullanıcının yaptığını izleyerek öğrenme
    // Her uygulama dokunuşunu Android'e bildirmiyor. Öğretirken ekranın önünde görünmez bir perde durur: dokunulan yerin düğmesi okunur, dokunuş aynen alttaki uygulamaya geçirilir.
    private var izlenen: ArrayList<com.bilgin.soz.Beceri.Adim>? = null; private var izAd = ""; private var izPaket = ""; private var izBas = 0L; private var izCubuk: View? = null
    private var perde: View? = null; private var perdeIs: ((EkranOku, com.bilgin.soz.Beceri.Adim?) -> Unit)? = null
    private val evPaketleri: Set<String> by lazy { packageManager.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME), 0).map { it.activityInfo.packageName }.filter { it != "com.android.settings" }.toSet() + "com.android.systemui" }
    private fun bizimMi(x: Int, y: Int) = listOfNotNull(izCubuk, cip, panel?.kok, yazMik?.gorunum).any { v -> val o = IntArray(2); v.getLocationOnScreen(o); v.isShown && x in o[0]..o[0] + v.width && y in o[1]..o[1] + v.height }
    /** Noktadaki en küçük dokunulabilir yer. */
    private fun noktadaki(e: EkranOku, x: Int, y: Int): com.bilgin.soz.Beceri.Adim { val T = com.bilgin.soz.Beceri.Tur.BAS; val (g, b) = boy(); val o = e.ogeler.filter { it.yer.contains(x, y) }.minByOrNull { it.yer.width().toLong() * it.yer.height() } ?: return com.bilgin.soz.Beceri.Adim(T, e.paket, x = x / g.toFloat(), y = y / b.toFloat())
        if (o.sifre) return com.bilgin.soz.Beceri.Adim(com.bilgin.soz.Beceri.Tur.SIFRE, e.paket); return com.bilgin.soz.Beceri.Adim(T, e.paket, o.dugum.viewIdResourceName ?: "", o.yazi, (o.dugum.className ?: "").toString(), o.yer.exactCenterX() / g, o.yer.exactCenterY() / b) }
    private var izTasindi = false
    /** Perde klavyeyi örtmez; çubuk klavyenin üstünde durur. */
    private fun perdeBoy() { izCubuk?.let { c -> if (!izTasindi) { val p = c.layoutParams as? LP; val yb = klavyeUst()?.let { boy().second - it + cz.dp(8) } ?: cz.dp(92); if (p != null && p.y != yb) { p.y = yb; try { wm.updateViewLayout(c, p) } catch (_: Exception) {} } } }; val v = perde ?: return; val p = v.layoutParams as? LP ?: return; val h = klavyeUst() ?: (boy().second - (if (Build.VERSION.SDK_INT >= 30) wm.maximumWindowMetrics.windowInsets.getInsets(android.view.WindowInsets.Type.navigationBars()).bottom else 0)); if (p.height != h) { p.height = h; try { wm.updateViewLayout(v, p) } catch (_: Exception) {} } }
    @android.annotation.SuppressLint("ClickableViewAccessibility")
    private fun perdeAc(f: (EkranOku, com.bilgin.soz.Beceri.Adim?) -> Unit) { perdeKapat(); perdeIs = f; val v = View(this); val iz = Path(); var bx = 0f; var by = 0f; var t0 = 0L; var oynadi = false; var ix = -99f; var iy = -99f; var it_ = 0L; var geri = 0
        v.setOnTouchListener { _, m -> when (m.actionMasked) { MotionEvent.ACTION_DOWN -> { bx = m.rawX; by = m.rawY; t0 = m.eventTime; oynadi = false; iz.reset(); iz.moveTo(bx, by) }; MotionEvent.ACTION_MOVE -> { if (Math.abs(m.rawX - bx) + Math.abs(m.rawY - by) > cz.dp(12)) oynadi = true; iz.lineTo(m.rawX.coerceAtLeast(0f), m.rawY.coerceAtLeast(0f)) }
            MotionEvent.ACTION_UP -> { val sure = (m.eventTime - t0).coerceIn(50, 3000); val x = bx.toInt(); val y = by.toInt(); val kendi = bizimMi(x, y); val simdi = android.os.SystemClock.uptimeMillis()
                // telefon yavaşsa perde daha çekilmeden kendi geçirdiğimiz dokunuş geri gelir: yeniden geçirilir, ikinci adım sayılmaz
                val yanki = !oynadi && simdi - it_ < 900 && Math.abs(ix - bx) < 3 && Math.abs(iy - by) < 3; if (yanki && ++geri > 2) return@setOnTouchListener true; if (!yanki) geri = 0; ix = bx; iy = by; it_ = simdi; val e = if (kendi || yanki) null else EkranOku(this)
                val yol = if (oynadi) Path(iz) else Path().apply { moveTo(bx, by) }; gecir(v, sure + 350); ana.postDelayed({ dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(yol, 0, sure)).build(), null, null) }, if (yanki) 250L else 90L)
                if (e != null) perdeIs?.invoke(e, if (oynadi) null else noktadaki(e, x, y)) } }; true }
        perde = v; koy(v, lp(-1, boy().second, Gravity.TOP or Gravity.START).apply { x = 0; y = 0 }); perdeBoy(); listOfNotNull(izCubuk).forEach { ustte(it) } }
    private fun perdeKapat() { at(perde); perde = null; perdeIs = null }
    /** Pencereyi en öne alır. */
    private fun ustte(v: View) { val p = v.layoutParams as? LP ?: return; try { wm.removeView(v); wm.addView(v, p) } catch (_: Exception) {} }
    /** Tek dokunuşluk izleme: kullanıcı doğrusunu gösterir. */
    private fun birDokunus(sn: Int, f: (EkranOku, com.bilgin.soz.Beceri.Adim) -> Unit) { perdeAc { e, x -> if (x != null && !Komut.yasak(e.paket)) { perdeIs = null; ana.postDelayed({ perdeKapat() }, 600); f(e, x) } }; ana.removeCallbacksAndMessages("ogren"); ana.postAtTime({ if (izlenen == null) perdeKapat() }, "ogren", android.os.SystemClock.uptimeMillis() + sn * 1000L) }

    private fun izle(e: AccessibilityEvent) { val p = e.packageName?.toString() ?: return; val l = izlenen ?: return; if (p == packageName || p in evPaketleri || e.className?.contains("inputmethod") == true || Komut.yasak(p)) return
        val n = try { e.source } catch (_: Exception) { null }; if (e.isPassword || n?.isPassword == true) { l.add(com.bilgin.soz.Beceri.Adim(com.bilgin.soz.Beceri.Tur.SIFRE, p)); cubukYaz(); return }
        val y = e.text.joinToString(""); if (y == e.beforeText?.toString() || n == null) return; val r = Rect(); n.getBoundsInScreen(r); val (g, b) = boy()
        l.add(com.bilgin.soz.Beceri.Adim(com.bilgin.soz.Beceri.Tur.YAZ, p, n.viewIdResourceName ?: "", if (Build.VERSION.SDK_INT >= 26) n.hintText?.toString() ?: "" else "", (n.className ?: "").toString(), r.exactCenterX() / g, r.exactCenterY() / b, y.take(300))); cubukYaz() }
    /** Uygulama ana ekrandan açıldıysa «aç» adımı olur; başka uygulamanın içinden açıldıysa o dokunuş zaten kayıtlıdır. */
    private fun izPencere(p: String) { val l = izlenen ?: return; if (p == packageName || p == izPaket) return; if (p in evPaketleri) { izPaket = ""; izBas = 0; return }; if (Komut.yasak(p)) { ogretBirak("Banka ve ayar sayfalarında adım kaydetmem; öğrenmeyi bıraktım."); return }
        if (packageManager.getLaunchIntentForPackage(p) == null) return; if (android.os.SystemClock.uptimeMillis() - izBas > 4000) l.add(com.bilgin.soz.Beceri.Adim(com.bilgin.soz.Beceri.Tur.AC, p)); izPaket = p; cubukYaz() }
    private var izYazi: TextView? = null
    private fun cubukYaz() { ana.removeCallbacksAndMessages("ogrenbos"); ana.postAtTime({ ogretBirak("Beş dakikadır bir şey yapmadınız, izlemeyi bıraktım.") }, "ogrenbos", android.os.SystemClock.uptimeMillis() + 300_000L); val n = com.bilgin.soz.Beceri.sadele(izlenen ?: return).size; izYazi?.text = if (n == 0) "Sizi izliyorum, yapın" else "Sizi izliyorum · $n adım" }
    fun ogret(ad: String) { panel?.kapat(true); ogretBirak(""); izlenen = ArrayList(); izAd = ad; izPaket = ""; izBas = 0; bildirimDinle(); perdeAc { e, x -> if (x != null && e.paket.isNotEmpty() && e.paket !in evPaketleri && !Komut.yasak(e.paket)) { izPencere(e.paket); izlenen?.add(x); izBas = android.os.SystemClock.uptimeMillis(); cubukYaz() } }
        val y = cz.yazi("", 14f).apply { setPadding(cz.dp(6), 0, cz.dp(6), 0) }; izYazi = y; val s = cz.satir(y).apply { background = cz.kutu(R_.ZEMIN, 24, R_.KENAR); setPadding(cz.dp(10), cz.dp(5), cz.dp(6), cz.dp(5)); minimumHeight = cz.dp(48) }
        s.addView(cz.dugme("Bitti", true) { ogretBitti() }); s.addView(cz.dugme("✕") { ogretBirak("Öğrenmeyi bıraktım.") }.apply { background = null; contentDescription = "Öğrenmeyi bırak" })
        izCubuk = s; izTasindi = false; koy(s, lp(-2, -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply { this.y = cz.dp(92) }); perdeBoy(); cubukYaz()
        // yazısından tutup sürüklenir: altındaki düğmeye basılacaksa çekilir
        var by = 0f; var bx = 0f; var y0 = 0; var x0 = 0; y.setOnTouchListener { _, m -> val p = s.layoutParams as LP; when (m.actionMasked) { MotionEvent.ACTION_DOWN -> { bx = m.rawX; by = m.rawY; x0 = p.x; y0 = p.y }; MotionEvent.ACTION_MOVE -> { izTasindi = true; p.x = x0 + (m.rawX - bx).toInt(); p.y = y0 - (m.rawY - by).toInt(); try { wm.updateViewLayout(s, p) } catch (_: Exception) {} } }; true }; performGlobalAction(GLOBAL_ACTION_HOME) }
    val ogretiyor get() = izlenen != null
    private fun ogretBirak(soz: String) { if (izlenen == null) return; izlenen = null; perdeKapat(); izYazi = null; at(izCubuk); izCubuk = null; bildirimDinle(); if (soz.isNotEmpty()) bildir(soz) }
    fun ogretBitti() { val l = com.bilgin.soz.Beceri.sadele(izlenen ?: return); val ad = izAd; ogretBirak(""); if (l.none { it.tur == com.bilgin.soz.Beceri.Tur.BAS || it.tur == com.bilgin.soz.Beceri.Tur.YAZ }) { bildir("Bir adım görmedim, kaydetmedim."); return }; panelAc(); panel?.ogrendim(l, ad) }

    /** Kapatılamayan sayfa: kullanıcı 40 saniye içinde kendisi kapatırsa düğmesi öğrenilir. */
    private fun kapatmayiOgren(yeniden: String) { if (EkranOku(this).let { Komut.yasak(it.paket) || it.paket.isEmpty() || it.paket in evPaketleri }) return
        birDokunus(40) { e, x -> val iz = izle_(e); val k = com.bilgin.soz.Kapatici.K(x.paket, x.kimlik, x.yazi, x.x, x.y, e.ogeler.count { it.tikla }, ms = System.currentTimeMillis())
            if (com.bilgin.soz.Kapatici.ogrenilir(k)) ana.postDelayed({ val s = EkranOku(this); if (s.paket == e.paket && izle_(s) != iz && Ogrenme.kapatici(this).ekle(k)) { Ogrenme.kapaticiYaz(this); if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenOgren", "kapatma öğrenildi $k"); cipGoster("Bu sayfayı kapatmayı öğrendim.", if (yeniden.isEmpty()) null else "Yeniden dene", 8000) { panelAc(kucuk = true); panel?.gonder(yeniden) } } }, 1300) } }
    private fun izle_(e: EkranOku) = e.paket + e.ogeler.size + "|" + e.yazi.hashCode()
    private fun ogeler(e: EkranOku): Pair<List<EkranOku.Oge>, List<com.bilgin.soz.Beceri.Oge>> { val (g, y) = boy(); val l = e.ogeler.filter { (it.tikla || it.yaz) && !it.sifre }; return l to l.map { com.bilgin.soz.Beceri.Oge(it.dugum.viewIdResourceName ?: "", it.yazi, (it.dugum.className ?: "").toString(), it.yer.exactCenterX() / g, it.yer.exactCenterY() / y, it.yaz) } }
    private val SOHBET = Regex("whatsapp|telegram|instagram|facebook|orca|discord|signal|twitter|snapchat|viber|tiktok|youtube")
    private fun bildirimGeldi(e: AccessibilityEvent) { if (!a.harcama && !a.kargo) return; val pak = e.packageName?.toString() ?: return; if (pak == packageName || SOHBET.containsMatchIn(pak)) return; val n = e.parcelableData as? android.app.Notification ?: return; val x = n.extras ?: return
        val b = x.getCharSequence(android.app.Notification.EXTRA_TITLE)?.toString() ?: ""; val y = (x.getCharSequence(android.app.Notification.EXTRA_BIG_TEXT) ?: x.getCharSequence(android.app.Notification.EXTRA_TEXT))?.toString() ?: ""; if (a.kargo) com.bilgin.soz.Kargo.bul(uygulamaAdi(pak).ifEmpty { "Kargo" }.replace(Regex("[\\t\\n]"), " "), b, y, System.currentTimeMillis())?.let { a.kargolar = com.bilgin.soz.Kargo.ekle(a.kargolar, it); return }; if (!a.harcama || pak in a.harcamaYok) return; val h = com.bilgin.soz.Harcama.bul(b, y) ?: return; if (h.yabanci) return
        if (Masraf.geldi(this, h, pak, System.currentTimeMillis()) || h.yer.isNotEmpty()) ana.post { uyariCiz() } }
    private fun uygulamaAdi(p: String) = try { packageManager.getApplicationLabel(packageManager.getApplicationInfo(p, 0)).toString() } catch (_: Exception) { "" }
    /** Onay bekleyen harcamalar: «Migros, 245,50 TL · Masrafa yaz · ✕». Onaysız hiçbir şey yazılmaz. */
    private fun harcamaSatir(s: LinearLayout, b: Masraf.Bekleyen, cizgi: Boolean) { if (cizgi) s.addView(View(this).apply { setBackgroundColor(R_.KENAR) }, LinearLayout.LayoutParams(-1, 1).apply { topMargin = cz.dp(6); rightMargin = cz.dp(10) }); val ad = uygulamaAdi(b.pak)
        s.addView(LinearLayout(this).apply { gravity = Gravity.CENTER_VERTICAL; addView(cz.sutun().apply { addView(cz.yazi("Harcama" + (if (ad.isNotEmpty()) " · $ad" else "") + ", " + Hatirlat.saatYaz(b.an), 12.5f, R_.SOLUK)); addView(cz.yazi(b.ad.ifEmpty { "Kart harcaması" } + ", ${b.tutar} TL", 17f, R_.YAZI).apply { typeface = android.graphics.Typeface.create("sans-serif-medium", 0); maxLines = 2; ellipsize = android.text.TextUtils.TruncateAt.END }) }, LinearLayout.LayoutParams(0, -2, 1f)); addView(cz.dugme("✕") { Masraf.birak(this@EkranServisi, b); uyariCiz() }.apply { textSize = 20f; background = null; minWidth = cz.dp(52); minHeight = cz.dp(52); contentDescription = "Harcamayı yazma" }) })
        s.addView(LinearLayout(this).apply { addView(cz.dugme("Masrafa yaz", true) { val y = Masraf.onayla(this@EkranServisi, b); uyariCiz(); if (y == null) bildir("Yazılamadı.") else cipGoster("Yazıldı: ${y.second}", "Geri al", 7000) { y.third() } }, LinearLayout.LayoutParams(-2, -2).apply { rightMargin = cz.dp(8) }); if (ad.isNotEmpty()) addView(cz.dugme("Bu uygulamadan sorma") { a.harcamaYok = a.harcamaYok + b.pak; for (q in Masraf.bekleyenler(this@EkranServisi)) if (q.pak == b.pak) Masraf.birak(this@EkranServisi, q); uyariCiz() }) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = cz.dp(4) }) }
    override fun onAccessibilityEvent(e: AccessibilityEvent) {
        if (e.eventType == AccessibilityEvent.TYPE_NOTIFICATION_STATE_CHANGED) { try { bildirimGeldi(e) } catch (_: Exception) {}; return }
        if (e.eventType == AccessibilityEvent.TYPE_VIEW_TEXT_CHANGED) { try { izle(e) } catch (x: Exception) { android.util.Log.w("Egemen", "izle", x) }; return }
        if (perde != null) { ana.postDelayed({ perdeBoy() }, 150); if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED && e.className?.contains("inputmethod") != true) e.packageName?.let { val p = it.toString(); if (izlenen == null) ana.postDelayed({ if (perde != null && izlenen == null) EkranOku(this).paket.let { q -> if (q.isNotEmpty() && q != "com.android.systemui" && (Komut.yasak(q) || q in evPaketleri)) perdeKapat() } }, 500) else izPencere(p) } }
        if (e.eventType == AccessibilityEvent.TYPE_WINDOWS_CHANGED || e.eventType == AccessibilityEvent.TYPE_VIEW_FOCUSED) { if (a.yazMik) yazSor(); return }
        if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) { if (a.yazMik) yazSor() }
        if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) { if (e.packageName != packageName && e.className?.contains("inputmethod") != true) onPak = e.packageName?.toString() ?: ""; if (e.packageName != packageName && sec == null) secSon = ""; return }
        if (!a.secince || e.packageName == packageName || e.isPassword || sec != null) return
        val n = e.source; if (n?.isPassword == true) return
        val t = (e.text?.joinToString("")?.takeIf { it.isNotEmpty() } ?: n?.text?.toString() ?: return)
        var i = e.fromIndex; var j = e.toIndex
        if (n != null && n.textSelectionStart >= 0 && n.textSelectionEnd > n.textSelectionStart) { i = n.textSelectionStart; j = n.textSelectionEnd }
        if (i > j) { val k = i; i = j; j = k }
        ana.removeCallbacksAndMessages("sec")
        if (i < 0 || j > t.length || j - i < 2) { secSon = ""; return }
        val s = t.substring(i, j).trim(); val duzen = n?.isEditable == true
        if (s.length < 2 || s == secSon) return
        secPak = e.packageName?.toString() ?: ""
        ana.postAtTime({      // parmak kalkıp seçim durulunca
            secSon = s; val o = EkranOku(this).json()
            if (a.hemen && !duzen && !Komut.yasak(secPak)) notaGonder(s, null, o)
            else cipGoster("Seçili: " + s.replace("\n", " ").take(40) + if (s.length > 40) "…" else "", "Nota gönder", 7000) { notaGonder(s, null, o) }
        }, "sec", android.os.SystemClock.uptimeMillis() + if (a.hemen) 1600 else 700)
    }

    // ------------------------------------------------------------------ yazı seç (resmin içindeki de)
    fun secKapat() { at(sec); at(secCubuk); sec = null; secCubuk = null; halkaGor() }
    fun secAc() {
        hepsiniKapat(); val e = EkranOku(this).json()
        resimAl { b, h ->
            if (b == null) { bildir(h); return@resimAl }
            val v = SecGorunum(this, cz, b); sec = v; halka?.visibility = View.GONE
            koy(v, lp(-1, -1, ek = LP.FLAG_LAYOUT_NO_LIMITS))
            val on = cz.yazi("Yazılar okunuyor…", 14f).apply { maxLines = 3; setPadding(cz.dp(6), 0, cz.dp(6), cz.dp(6)); ellipsize = android.text.TextUtils.TruncateAt.END; contentDescription = "Seçilen yazı" }
            fun al(f: (String) -> Unit): (View) -> Unit = { val y = v.yazi(); if (y.isEmpty()) bildir("Önce parmağınızla yazının üstünden geçin.") else f(y) }
            val d = cz.satir(cz.dugme("Nota gönder", true, f = al { y -> secKapat(); notaGonder(y, null, e) }), cz.dugme("Kopyala", f = al { y -> secKapat(); kopyala(y) }), cz.dugme("Sor", f = al { y -> secKapat(); panelAc(y) }), if (a.ceviri) cz.dugme("Çevir", f = al { y -> secKapat(); panelAc(); panel?.cevir("tr", y, "", false) }) else View(this),
                cz.dugme("Resmini nota al") { val k = v.kirp(); val y = v.yazi(); secKapat(); cipGoster("Nota gönderiliyor…", null) {}; notaGonder(y, k, e) }, cz.dugme("Hepsi") { v.hepsi() }, cz.dugme("Kapat") { secKapat() })
            val c = cz.sutun().apply { background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(10), cz.dp(10), cz.dp(10), cz.dp(10)); addView(on); addView(HorizontalScrollView(context).apply { isHorizontalScrollBarEnabled = false; addView(d) }) }
            secCubuk = c; koy(c, lp(boy().first - cz.dp(16), -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply { y = cz.dp(28) })
            v.degisti = { val y = v.yazi(); on.text = if (y.isEmpty()) "Parmağınızla yazının üstünden geçin ya da kelimelere dokunun." else y }
            yaziOku(b) { k -> if (sec === v) { v.kelimeler = k; on.text = if (k.isEmpty()) "Bu ekranda yazı bulunamadı. «Resmini nota al» yine çalışır." else "Parmağınızla yazının üstünden geçin ya da kelimelere dokunun." } }
        }
    }

    // ------------------------------------------------------------------ kalem
    private fun kalemKapat() { at(kalem); at(kalemCubuk); kalem = null; kalemCubuk = null }
    private fun kalemAc() {
        hepsiniKapat(); val v = KalemGorunum(this, cz); val p = lp(-1, -1, ek = LP.FLAG_LAYOUT_NO_LIMITS); kalem = v; kalemLp = p; koy(v, p)
        lateinit var mod: TextView; lateinit var rk: View; var kay = false; var ri = 0
        fun modYaz() { mod.text = if (kay) "✋ Kaydır" else "✎ Kalem"; mod.contentDescription = if (kay) "Kaydırma açık, kaleme geç" else "Kalem açık, kaydırmaya geç"; mod.background = cz.kutu(if (kay) R_.YUZEY else R_.VURGU, 12); mod.setTextColor(if (kay) R_.YAZI else R_.KOYU) }
        mod = cz.dugme("") { kay = !kay; p.flags = if (kay) p.flags or LP.FLAG_NOT_TOUCHABLE else p.flags and LP.FLAG_NOT_TOUCHABLE.inv(); try { wm.updateViewLayout(v, p) } catch (_: Exception) {}; modYaz() }; modYaz()
        rk = cz.dugme("●") { ri = (ri + 1) % KalemGorunum.RENK.size; v.renk = KalemGorunum.RENK[ri]; (rk as TextView).setTextColor(v.renk) }.apply { setTextColor(v.renk); textSize = 20f; contentDescription = "Renk" }
        val d = cz.satir(mod, rk, cz.dugme("↶") { v.geri() }.apply { contentDescription = "Son çizgiyi geri al" }, cz.dugme("Temizle") { v.temizle() },
            cz.dugme("Nota al") { val e = EkranOku(this).json(); resimAl(true) { b, h -> if (b == null) bildir(h) else { cipGoster("Nota gönderiliyor…", null) {}; notaGonder("", b, e) } } }, cz.dugme("Kapat") { kalemKapat() })
        val c = HorizontalScrollView(this).apply { isHorizontalScrollBarEnabled = false; background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(8), cz.dp(8), cz.dp(8), cz.dp(8)); addView(d) }
        kalemCubuk = c; koy(c, lp(-2, -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply { y = cz.dp(28) })
    }

    // ------------------------------------------------------------------ konuş / sor
    /** [kucuk]: asistan kipi (mikrofona basılı tutunca). Altta yazıların aktığı kart; yazı kutusu yoktur. */
    fun panelAc(secili: String = "", kucuk: Boolean = false) { Tema.sec(this); menuKapat(); cipKapat(); secKapat(); kalemKapat(); panel?.kapat(true); if (okuyucu == null) okuyucu = Okuyucu(this); panel = Panel(secili, kucuk).also { it.ac() }; if (a.sesli) SesUret.sicak(this) }

    inner class Panel(private var secili: String, val kucuk: Boolean = false) {
        lateinit var kok: LinearLayout; private lateinit var p: LP
        private val gecmis = ArrayList<JSONObject>(); private lateinit var akis: LinearLayout; private lateinit var kay: ScrollView
        private lateinit var giris: EditText; private lateinit var mik: MikDugme; private lateinit var durumY: TextView; private lateinit var durD: TextView; private lateinit var gondD: TextView; private var hemen = false
        private var dinle: Dinleyici? = null; private var dur = AtomicBoolean(false); private var kisi: JSONObject? = null; private var mesgul = false

        fun ac() {
            val g = boy()
            akis = cz.sutun(); kay = ScrollView(this@EkranServisi).apply { addView(akis); isVerticalFadingEdgeEnabled = true; visibility = View.GONE }
            durumY = cz.yazi(if (secili.isEmpty()) "Ne yapayım?" else "Seçtiğiniz yazı bende. Ne yapayım?", 13f, R_.SOLUK).apply { setPadding(cz.dp(4), 0, cz.dp(4), cz.dp(6)); contentDescription = "Durum" }
            gondD = cz.dugme("Gönder", true) { hemenGonder() }.apply { visibility = View.GONE; contentDescription = "Sözümü gönder" }
            durD = cz.dugme("Durdur", renk = R_.TEHLIKE) { durdur() }.apply { visibility = View.GONE }
            val kapD = cz.dugme("✕") { kapat() }.apply { textSize = 18f; minWidth = cz.dp(48); contentDescription = "Paneli kapat" }      // 1.0.9: hep görünür; önceden kaydırılan sıranın en sonundaydı
            val sesD = cz.dugme(sesYazi()) {}; sesD.setOnClickListener { a.sesli = !a.sesli; sesD.text = sesYazi(); if (!a.sesli) okuyucu?.sus() }
            cipler = cz.satir(); cipSes = sesD; cipleriKur()
            mik = MikDugme(this@EkranServisi, cz).apply { contentDescription = "Konuş"; setOnClickListener { if (dinle != null) dinle?.dur() else dinleBasla() } }
            giris = EditText(this@EkranServisi).apply {
                hint = "Yazın…"; setHintTextColor(R_.SOLUK); setTextColor(R_.YAZI); textSize = 16f; maxLines = 4; background = cz.kutu(R_.YUZEY, 12); setPadding(cz.dp(12), cz.dp(10), cz.dp(12), cz.dp(10)); contentDescription = "Soru kutusu"
                imeOptions = EditorInfo.IME_ACTION_SEND; setRawInputType(android.text.InputType.TYPE_CLASS_TEXT or android.text.InputType.TYPE_TEXT_FLAG_CAP_SENTENCES)
                setOnTouchListener { v, e -> if (e.action == MotionEvent.ACTION_UP) odak(true); v.onTouchEvent(e) }
                setOnKeyListener { _, k, e -> if (k == KeyEvent.KEYCODE_BACK && e.action == KeyEvent.ACTION_UP) { kapat(); true } else false }
                setOnEditorActionListener { _, k, _ -> if (k == EditorInfo.IME_ACTION_SEND) { yolla(); true } else false }
            }
            val alt = LinearLayout(this@EkranServisi).apply { gravity = Gravity.CENTER_VERTICAL; addView(mik, LinearLayout.LayoutParams(cz.dp(58), cz.dp(58))); addView(giris, LinearLayout.LayoutParams(0, -2, 1f).apply { leftMargin = cz.dp(4); rightMargin = cz.dp(8) }); addView(cz.dugme("Gönder", true) { if (dinle != null && giris.text.isBlank()) hemenGonder() else yolla() }) }
            if (kucuk) { val ses = cz.dugme(if (a.sesli) "🔊" else "🔇") {}; ses.apply { textSize = 15f; background = null; minWidth = cz.dp(48); contentDescription = "Sesli cevap"; setOnClickListener { a.sesli = !a.sesli; text = if (a.sesli) "🔊" else "🔇"; if (!a.sesli) okuyucu?.sus() } }
                val x = cz.dugme("✕") { kapat(true) }.apply { textSize = 18f; background = null; minWidth = cz.dp(48); contentDescription = "Asistanı kapat" }; kay.visibility = View.VISIBLE
                akis.addView(cz.yazi("Buyurun.", 16f, R_.SOLUK).apply { setPadding(cz.dp(6), cz.dp(2), cz.dp(6), cz.dp(8)); tag = "ilk" }); durumY.apply { text = ""; visibility = View.GONE; setPadding(cz.dp(6), cz.dp(4), cz.dp(6), cz.dp(8)); textSize = 15f; maxLines = 3; ellipsize = android.text.TextUtils.TruncateAt.START
                    addTextChangedListener(object : android.text.TextWatcher { override fun afterTextChanged(e: android.text.Editable) { visibility = if (e.isBlank() || e.toString() in listOf("Başka?", "Tamam.")) View.GONE else View.VISIBLE }; override fun beforeTextChanged(q: CharSequence?, i: Int, j: Int, k: Int) {}; override fun onTextChanged(q: CharSequence?, i: Int, j: Int, k: Int) {} }) }
                kok = cz.sutun().apply { background = cz.kutu(R_.ZEMIN, 22, R_.KENAR); elevation = cz.dp(8).toFloat(); setPadding(cz.dp(14), cz.dp(2), cz.dp(14), cz.dp(8))
                    addView(LinearLayout(context).apply { gravity = Gravity.CENTER_VERTICAL; addView(cz.yazi("Egemen", 14f, R_.VURGU).apply { typeface = android.graphics.Typeface.create("sans-serif-medium", 0); setPadding(cz.dp(6), 0, 0, 0) }, LinearLayout.LayoutParams(0, -2, 1f)); addView(durD); addView(ses); addView(x) }); addView(kay, LinearLayout.LayoutParams(-1, -2)); addView(LinearLayout(context).apply { gravity = Gravity.CENTER_VERTICAL or Gravity.END; addView(durumY, LinearLayout.LayoutParams(0, -2, 1f)); addView(gondD, LinearLayout.LayoutParams(-2, -2).apply { leftMargin = cz.dp(8); topMargin = cz.dp(4) }) }, LinearLayout.LayoutParams(-1, -2)) }
                p = lp(g.first.coerceAtMost(cz.dp(560)) - cz.dp(16), -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL).apply { y = cz.dp(16); title = "EgemenKart" }; koy(kok, p); yazSor(60); return }
            kok = cz.sutun().apply {
                background = cz.kutu(R_.ZEMIN, 18, R_.KENAR); setPadding(cz.dp(12), cz.dp(12), cz.dp(12), cz.dp(12))
                addView(LinearLayout(context).apply { gravity = Gravity.CENTER_VERTICAL; addView(durumY, LinearLayout.LayoutParams(0, -2, 1f)); addView(durD); addView(kapD) }); addView(kay, LinearLayout.LayoutParams(-1, -2))
                addView(HorizontalScrollView(context).apply { isHorizontalScrollBarEnabled = false; addView(cipler); setPadding(0, cz.dp(6), 0, cz.dp(8)) }); addView(alt)
                var by = 0f      // paneli aşağı çekmek de kapatır
                setOnTouchListener { _, e -> when (e.action) { MotionEvent.ACTION_OUTSIDE -> { odak(false); if (bosta()) ana.postDelayed({ if (panel === this@Panel && bosta()) kapat() }, 200); false }; MotionEvent.ACTION_DOWN -> { by = e.rawY; true }; MotionEvent.ACTION_UP -> { if (e.rawY - by > cz.dp(60)) kapat(); true }; else -> false } }
            }
            p = lp(g.first.coerceAtMost(cz.dp(560)) - cz.dp(12), -2, Gravity.BOTTOM or Gravity.CENTER_HORIZONTAL, LP.FLAG_WATCH_OUTSIDE_TOUCH).apply { y = cz.dp(24); softInputMode = LP.SOFT_INPUT_ADJUST_RESIZE }
            koy(kok, p); halka?.visibility = View.GONE
        }
        /** Sorulan, yazılan, dinlenen bir şey yoksa dışarı dokununca panel kapanır. */
        private fun bosta() = dinle == null && !mesgul && giris.text.isBlank() && bekleyen == null && zamanBekle == null && yakinBekle == null && sehirBekle == null && !notBekle && secili.isBlank()
        private fun sesYazi() = if (a.sesli) "🔊 Sesli cevap" else "🔇 Yazılı cevap"

        /** Yazarken klavye için odak alınır; bitince alttaki uygulamaya geri verilir. */
        private fun odak(v: Boolean) {
            val f = if (v) p.flags and LP.FLAG_NOT_FOCUSABLE.inv() else p.flags or LP.FLAG_NOT_FOCUSABLE
            if (f == p.flags) return
            p.flags = f; try { wm.updateViewLayout(kok, p) } catch (_: Exception) {}
            val im = getSystemService(INPUT_METHOD_SERVICE) as InputMethodManager
            if (v) { giris.requestFocus(); ana.postDelayed({ im.showSoftInput(giris, 0) }, 150); klavyeIzle() } else { im.hideSoftInputFromWindow(giris.windowToken, 0); yukselt(cz.dp(24)) }
        }
        private fun yukselt(y: Int) { if (p.y != y) { p.y = y; try { wm.updateViewLayout(kok, p) } catch (_: Exception) {} } }
        /** Klavye açıkken panel klavyenin üstünde durur. */
        private fun klavyeIzle() { ana.postDelayed({
            if (panel === this && p.flags and LP.FLAG_NOT_FOCUSABLE == 0) {
                val r = Rect(); val k = try { windows.firstOrNull { it.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_INPUT_METHOD } } catch (e: Exception) { null }
                val h = boy().second; k?.getBoundsInScreen(r); yukselt(if (k != null && r.top in h / 4 until h - cz.dp(60)) h - r.top + cz.dp(6) else cz.dp(24)); klavyeIzle()
            }
        }, 260) }
        /** Asistan kipinde iş bitince, sayfa açılınca kapanmaz; yalnız ✕, «kapat» sözü ya da [kesin] kapatır. */
        fun kapat(kesin: Boolean = false) { if (kucuk && !kesin) return; konusma = false; ana.removeCallbacks(tur); if (kucuk) yazMik?.asistanHal(false); durdur(); at(kok); panel = null; halkaGor(); if (a.yazMik) yazSor() }

        // ---- 1.0.36: asistan kipi
        /** Karşılıklı konuşma sürüyor mu. Mikrofona basınca durur, yazılar kalır; yine basınca sürer. */
        var konusma = false; private set
        private var sonSoz = 0L; private var duyulan = ""; private var anlamadi = 0; private var bosTur = 0L; private var cozuyor = false      // söz yazıya dökülürken yeniden dinlemeye başlamasın
        /** Cevap bitince kendiliğinden yeniden dinler. Hangi yoldan cevap verilirse verilsin buradan sürer. */
        private val tur = object : Runnable { override fun run() { ana.removeCallbacks(this); if (panel !== this@Panel || !konusma) return; val z = android.os.SystemClock.uptimeMillis(); if (CalServisi.su.isNotEmpty()) { sonSoz = z; bosTur = 0; ana.postDelayed(this, 500); return }
            val bos = dinle == null && !cozuyor && !mesgul && okuyucu?.konusuyor != true && kuyruk.isEmpty(); if (!bos) bosTur = 0 else if (bosTur == 0L) bosTur = z
            if (bos && z - bosTur > 450) { val am = getSystemService(AUDIO_SERVICE) as android.media.AudioManager; if (z - sonSoz > 120000 || am.isMusicActive || am.mode != android.media.AudioManager.MODE_NORMAL || anlamadi >= 4) { duraklat(); return }; bosTur = 0; dinleBasla(30, 1300) }      // video, müzik ya da görüşme başladıysa onların sesini dinlemez
            ana.postDelayed(this, 200) } }
        /** Tam sayfa alarmda kart «Sustur» düğmesinin üstünü örtmesin; alarm sayfası kapanınca geri gelir. */
        fun ortul(v: Boolean) { val g = if (v) View.GONE else View.VISIBLE; if (kok.visibility != g) kok.visibility = g }
        fun alarm() { okuyucu?.sus(); if (dinle != null) { sesBirak = true; dinle?.dur() } }
        fun duraklat() { konusma = false; ana.removeCallbacks(tur); if (dinle != null) { sesBirak = true; dinle?.dur() }; durumY.text = ""; yazMik?.asistanHal(false) }
        fun surdur() { konusma = true; sonSoz = android.os.SystemClock.uptimeMillis(); anlamadi = 0; bosTur = 0; yazMik?.asistanHal(true); okuyucu?.sus(); if (dinle == null && !mesgul && !cozuyor) dinleBasla(30, 1300); ana.removeCallbacks(tur); ana.postDelayed(tur, 300) }
        /** Mikrofona dokunuş. Söz söylendiyse o söz bitmiş sayılır, cevabı verilir; sonra susar. */
        fun bas() { iz("bas konusma=$konusma dinle=${dinle != null} soyluyor=${okuyucu?.konusuyor} duyulan=${duyulan.length} mesgul=$mesgul"); if (!konusma && calisiyor) { durdur(); return }; if (!konusma && okuyucu?.konusuyor == true) { okuyucu?.sus(); return }; if (!konusma) { surdur(); return }
            if (calisiyor) { durdur(); duraklat() } else if (dinle != null && duyulan.isNotBlank()) { konusma = false; ana.removeCallbacks(tur); yazMik?.asistanHal(false); dinle?.dur() } else { okuyucu?.sus(); duraklat() } }
        private fun enCok() = boy().second * (if (klavyeUstte) 14 else 30) / 100; private var klavyeUstte = false
        /** Kartın kaplayabileceği en üst nokta: mikrofon bunun üstünde durur ki yazıyı örtmesin, kart büyüdükçe yerinden oynamasın. */
        fun kartUst() = boy().second - p.y - enCok() - cz.dp(100)
        fun klavye(ust: Int?) { if (!kucuk) return; val h = boy().second; val v = ust != null && ust in h / 4 until h - cz.dp(60); if (v != klavyeUstte) { klavyeUstte = v; kayBoy() }; yukselt(maxOf(if (v) h - ust!! + cz.dp(6) else cz.dp(16), cekilAlt())) }
        /** 1.0.42: yazı yazılan kutunun ve gönder düğmesinin üstünü örtmez; kart kutunun üstüne çıkar, kutu gidince yerine iner. */
        private var cekil: AccessibilityNodeInfo? = null
        private fun cekilAlt(): Int { val n = cekil ?: return 0; if (!n.refresh() || !n.isVisibleToUser) { cekil = null; return 0 }; val r = Rect(); n.getBoundsInScreen(r); val h = boy().second; return if (r.top > h * 35 / 100) h - r.top + cz.dp(22) else 0 }
        private fun kutudanCekil(n: AccessibilityNodeInfo) { if (!kucuk) return; cekil = n; klavye(try { klavyeUst() } catch (_: Exception) { null }) }
        private fun kayBoy() { val en = if (kucuk) enCok() else boy().second * 38 / 100; kay.post { kay.layoutParams = kay.layoutParams.apply { height = if (akis.height > en) en else -2 } } }
        /** 1.0.48: konuşurken basılan «Gönder»: susma beklenmez, uzun ikinci denetim yapılmaz. Sohbet sürer. */
        private fun hemenGonder() { iz("gonder"); gondD.visibility = View.GONE; if (dinle == null) return; hemen = true; dinle?.dur() }
        val calisiyor get() = mesgul && durD.visibility == View.VISIBLE
        fun durdur() { val cal = calisiyor; kuyruk.clear(); dur.set(true); dinle?.dur(); okuyucu?.sus(); mesgul = false; durD.visibility = View.GONE; durumY.text = if (kucuk) "" else "Durduruldu."; if (kucuk && cal && panel === this) balon("Durdurdum.", false) }
        private fun yolla() { val m = giris.text.toString().trim(); if (m.isEmpty()) return; giris.setText(""); odak(false); kisi = null; gonder(m) }

        val bosMu get() = kucuk && gecmis.isEmpty() && !mesgul
        val dinliyor get() = dinle != null; val cevapBekliyor get() = bekleyen != null || zamanBekle != null || yakinBekle != null || sehirBekle != null || notBekle
        /** Panelde durum satırına, küçük kartta karta yazılır ki söylenmeden kalmasın. */
        private fun uyar(m: String) { if (kucuk && m.isNotEmpty()) { durumY.text = ""; balon(m, false); soyle(m) } else durumY.text = m }
        /** Üst üste anlaşılmayan sözde (yanda konuşan biri, televizyon) her seferinde konuşmaz, yalnız yazar. */
        private fun soyle(m: String, sonra: () -> Unit = {}) { val y = m.startsWith("Anlayamadım") || m.startsWith("Bunu kendim yapamıyorum") || m.startsWith("Bir şey duymadım"); if (y) anlamadi++ else anlamadi = 0; if (a.sesli && okuDil.isNotEmpty()) okuyucu?.okuDil(m, okuDil) { sonra() } else if (a.sesli && (!y || anlamadi < 2)) okuyucu?.oku(m) { sonra() } else sonra() }
        private fun balon(m: String, ben: Boolean): TextView {
            kay.visibility = View.VISIBLE; if (kucuk) { sonSoz = android.os.SystemClock.uptimeMillis(); akis.findViewWithTag<View>("ilk")?.let { akis.removeView(it) }; while (akis.childCount > 60) akis.removeViewAt(0); if (ben) durumY.text = ""
                val t = cz.yazi(if (ben) m.substringAfter(": ") else m, 16f, R_.YAZI).apply { setLineSpacing(0f, 1.18f); setTextIsSelectable(false); if (ben) { background = cz.kutu(R_.SOZ, 14); setPadding(cz.dp(12), cz.dp(8), cz.dp(12), cz.dp(8)); contentDescription = m } else { setPadding(cz.dp(6), cz.dp(4), cz.dp(6), cz.dp(8)); contentDescription = "Cevap: $m"; setOnClickListener { kopyala(m) } } }
                akis.addView(t, LinearLayout.LayoutParams(-2, -2).apply { gravity = if (ben) Gravity.END else Gravity.START; if (ben) { leftMargin = cz.dp(44); topMargin = cz.dp(8); bottomMargin = cz.dp(4) } }); kayBoy(); kay.post { kay.post { kay.smoothScrollTo(0, t.top) } }; return t }
            val t = cz.yazi(m, 15f, if (ben) R_.SOLUK else R_.YAZI).apply { setPadding(cz.dp(6), cz.dp(4), cz.dp(6), cz.dp(6)); setTextIsSelectable(false); setLineSpacing(0f, 1.15f); if (!ben) { contentDescription = "Cevap: $m"; setOnClickListener { kopyala(m) } } }
            akis.addView(t); val en = boy().second * 38 / 100
            kay.post { kay.layoutParams = kay.layoutParams.apply { height = if (akis.height > en) en else -2 }; kay.post { kay.smoothScrollTo(0, t.top) } }
            return t
        }

        // ---- ses
        /** Hareket yinelenirse dinleme biter (kullanıcı «sustum» demiş olur). */
        fun denemeFiyat(x: List<String>) = zincirYap(listOf(com.bilgin.soz.Zincir.Adim.Adres("Deneme mağazası", listOf("com.android.chrome"), x[1], "Sayfa açıldı.", x[2])), x[2], false)
        private fun iz(m: String) { if (packageName.endsWith(".deneme")) android.util.Log.i("EgemenSure", m) }
        fun asistan() { if (kucuk) { if (!konusma) surdur() } else if (dinle != null) dinle?.dur() else dinleBasla() }
        fun dinleBasla(beklemeSn: Int = 8, ara: Int = 950) {
            if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) { startActivity(Intent(this@EkranServisi, AyarActivity::class.java).putExtra("mikrofon", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return }
            okuyucu?.sus(); duyulan = ""; ikinciSoz = ""; hemen = false; gondD.visibility = View.GONE; if (!kucuk) odak(false) else { konusma = true; yazMik?.asistanHal(true) }; mik.zemin(R_.DINLE); durumY.text = ""      // 1.0.33: «Dinliyorum» yazısı yok, düğmenin rengi yeter
            var tel: com.bilgin.yaz.SesYolu.Tanima? = null; val yerel = SesModeli.hazirMi(this@EkranServisi)      // 1.0.24: söz telefonda yazıya dökülür; işi telefon biliyorsa internete hiç çıkılmaz
            sesBirak = false; var sonCanli = ""; if (yerel) SesModeli.arka { tel = SesModeli.ac(this@EkranServisi, ipucu()) }
            iz("basladi"); dinle = Dinleyici({ s -> mik.seviye(s); if (kucuk) yazMik?.asistanSes(s) }, dosya = if (packageName.endsWith(".deneme")) java.io.File(filesDir, "soz.pcm").takeIf { it.exists() } else null, temiz = temizAc(), parca = if (!yerel) null else { b -> SesModeli.arka { tel?.ses(b)?.let { SesKaynagi.adDuzelt(it) }?.let { y -> if (y.isNotBlank() && y != sonCanli) { sonCanli = y; duyulan = y; sonSoz = android.os.SystemClock.uptimeMillis(); dinle?.duyuldu(); if (ara < 3000) dinle?.sus = com.bilgin.soz.SozSonu.sus(y, ara); ana.post { if (dinle != null && panel === this) { durumY.text = y; if (kucuk && !hemen) gondD.visibility = View.VISIBLE } } } } } }) { ses, h ->
                iz("bitti"); val hizli = hemen; hemen = false; gondD.visibility = View.GONE; dinle = null; mik.zemin(R_.MIK); if (kucuk && !konusma) yazMik?.asistanHal(false)
                if (panel !== this || ses == null || sesBirak) { SesModeli.arka { tel?.kapat() }; if (panel === this && !sesBirak) { if (kucuk && h.isEmpty()) durumY.text = "" else { if (kucuk) duraklat(); uyar(h.ifEmpty { "Bir şey duymadım." }) } }; return@Dinleyici }
                if (yerel) { val d = AtomicBoolean(false); dur = d; cozuyor = true
                    SesModeli.arka { val m = try { val x = tel; if (x == null) "" else { val c = x.bitir(); SesKaynagi.adDuzelt(com.bilgin.soz.Isler.duyus(x.iyilestir { d.get() } ?: c)) } } catch (e: Exception) { "" }.trim().let { y -> if (y.isEmpty() || !Kulak.gerekMi(y)) y else { ikinciSoz = Kulak.bekle(this@EkranServisi, ses, SesKaynagi.ipucular(), if (hizli) 500 else 1500) ?: ""; SesKaynagi.birles(y, ikinciSoz) } }; tel?.kapat()
                        ana.post { cozuyor = false; if (panel === this && !d.get()) { if (hizli && m.isNotEmpty()) gonder(m, true) else if (m.isNotEmpty() && sesSunucuda() && yazili(m) && !com.bilgin.soz.Yaygin.belli(zincir(m))) { ondenAc(m); sunucuyaCevir(ses, m, if (zincir(m)?.any { it is com.bilgin.soz.Zincir.Adim.Yaz && it.metin.length > 40 } == true) 4000 else 2500) } else if (m.isNotEmpty() && (!sesSunucuda() || telefonBilir(m))) gonder(m, true) else if (sesSunucuda()) sunucuyaCevir(ses, m) else uyar("Anlayamadım, bir daha söyler misiniz?") } } }
                } else sunucuyaCevir(ses, "")
            }.also { it.acildi = { iz("dinliyor") }; it.basla(beklemeSn, ara = ara) }
        }
        /** 1.0.43: söz bilgisayarda bir daha okunurken açılacak uygulama önden açılır; bekleme üst üste binmez. */
        private var ondenAcilan: Pair<String, Long>? = null
        private fun ondenAc(m: String) { val z = zincir(m) ?: return; if (z.size < 2 || z.any { it is com.bilgin.soz.Zincir.Adim.Bilinmez }) return; val x = z[0] as? com.bilgin.soz.Zincir.Adim.Ac ?: return; if (z[1] !is com.bilgin.soz.Zincir.Adim.Yaz) return
            val p = Komut.uygulama(x.ad, uygulamalar())?.second ?: return; if (Komut.yasak(p)) return; if (uygulamaAc(x.ad) != null) ondenAcilan = p to android.os.SystemClock.uptimeMillis() }
        @Volatile private var ikinciSoz = ""      // 1.0.46: ikinci kulağın son sözden duyduğu
        private var yalniz = false      // Sunucu denendi, olmadı: yeniden ona gönderilmez
        private fun cevrimici() = !yalniz && a.bagli && SesModeli.internetVar(this@EkranServisi)
        /** 1.0.48: «Hep telefonda yaz» açıksa asistanda da ses telefondan çıkmaz. */
        private fun sesSunucuda() = cevrimici() && !(a.mikTelefonda && SesModeli.hazirMi(this@EkranServisi))
        /** [yedek]: telefonun kendi yazdığı; bilgisayara ulaşılamazsa onunla sürer. */
        /** Not, mesaj ve «oraya … yaz» gibi, sözün kendisi yazıya geçecek işler: internet varsa daha doğru yazan Sunucu'ya da okutulur, 4 saniyede gelmezse telefonunkiyle sürülür. */
        private fun yazili(m: String): Boolean { val z = zincir(m); if (z != null) return z.any { it is com.bilgin.soz.Zincir.Adim.Yaz || it is com.bilgin.soz.Zincir.Adim.Cal || it is com.bilgin.soz.Zincir.Adim.Adres || it is com.bilgin.soz.Zincir.Adim.Yerel && it.k is Komut.Ara || it is com.bilgin.soz.Zincir.Adim.Bilinmez }; val i = com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi()); return i is Is.Not || i is Is.Mesaj && izinliKisi(i.kime) }
        private fun sunucuyaCevir(ses: ByteArray, yedek: String, enCok: Long = 0) {
                val d = AtomicBoolean(false); dur = d; var oldu = false; fun ver(m: String) { if (!oldu && !d.get() && panel === this) { oldu = true; gonder(m, true) } }
                if (enCok > 0) ana.postDelayed({ ver(yedek) }, enCok)
                durumY.text = "Yazıya çevriliyor…"
                ag.ham("ses", ses, { j -> if (!oldu) { kisi = j.optJSONObject("kim"); val m = SesKaynagi.birles(SesKaynagi.adDuzelt(j.optString("metin").trim()), ikinciSoz); if (m.isNotEmpty()) ver(m) else if (yedek.isNotEmpty()) ver(yedek) else uyar("Anlayamadım, bir daha söyler misiniz?") } }, { if (yedek.isNotEmpty()) ver(yedek) else if (!oldu) uyar(it) })
        }

        // ---- soru / iş
        private lateinit var cipler: LinearLayout; private var cipSes: View? = null
        /** Bilgisayar kapalıyken «Özetle» gibi yapılamayacak düğmeler yerine telefonun kendi yapabildikleri durur. */
        private fun cipleriKur() { cipler.removeAllViews(); for (m in if (a.beyinKapali()) listOf("Not al", "Notlarım", "Hatırlatmalarım neler?", "Bu sayfayı oku", "Neler yapabilirsin?") else listOf("Özetle", "Ne önerirsin?", "Bunu not al", "Cevap yaz")) cipler.addView(cz.dugme(m) { gonder(if (m == "Cevap yaz") "Buna kısa ve nazik bir cevap yaz; yalnız cevabı yaz." else m) }, LinearLayout.LayoutParams(-2, -2).apply { marginEnd = cz.dp(6) }); cipSes?.let { cipler.addView(it, LinearLayout.LayoutParams(-2, -2)) } }
        private var bekleyenHayir = "Aramadım."; private var zamanBekle: String? = null; private var yakinBekle: Pair<String, String>? = null; private var onayKutu: View? = null; private var sesBirak = false
        private fun dinlemeyiBirak() { if (dinle != null) { sesBirak = true; dinle?.dur() }; okuyucu?.sus() }      // düğmeye dokunulduysa söz beklenmez
        private var bekleyen: (() -> Unit)? = null      // 1.0.10: yalnız telefon aramasında «evet» sözüyle de onay verilir
        fun gonder(m0: String, sesle: Boolean = false) { iz("SURE soz");
            if (mesgul && arastiriyor) { dur?.set(true); arastiriyor = false; mesgul = false; durD.visibility = View.GONE }      // 1.0.46: araştırma sürerken yeni söz söylenirse araştırma bırakılır, söz boşa gitmez
            if (mesgul) { if (sesle && !kuyruktan && m0.isNotBlank() && kuyruk.lastOrNull() != m0 && kuyruk.size < 8) { kuyruk.addLast(m0); balon("Sıraya aldım: «$m0»", false) }; return }; val m = com.bilgin.soz.Duzelt.coz(m0).let { if (zamanBekle != null || yakinBekle != null || sehirBekle != null || notBekle || dogruBekle != null || adBekle != null) (if (sehirBekle != null && it.trim().split(Regex("\\s+")).size > 3) rahat(it) else it) else rahat(it) }      // cevap yazılırken yeni söz söylenirse eskisi bırakılır      // «yedide, yok pardon sekizde»: sonuncusu geçerlidir
            bekleyen?.let { b -> bekleyen = null; val y = Komut.duz(m); if (Regex("^(evet|ara|olur|tamam|yap|gonder|yolla)( .{0,12})?$").matches(y) || com.bilgin.soz.Isler.onay(m) == true) { balon("Siz: $m", true); b(); return }; onayKutu?.let { akis.removeView(it) }; onayKutu = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir(bekleyenHayir, sesle, m); return } }
            val ad = kisi?.optString("ad")?.takeIf { it.isNotEmpty() && it != "null" }
            balon((ad ?: "Siz") + ": " + m0, true); if (zamanBekle == null && yakinBekle == null && sehirBekle == null && !notBekle && a.sehir.split("|").size != 3 && com.bilgin.soz.Ezan.mi(com.bilgin.soz.Duzelt.coz(m0))) { sehirBekle = Is.EzanKur(com.bilgin.soz.Duzelt.coz(m0)) to m0; sorSoz("Hangi şehrin ezan vaktine göre? Bir kez söyleyin, sonra sormam.", m, sesle); return }; if (ogrenmeSozu(m, sesle)) return; if (!kuyruktan && com.bilgin.soz.Isler.onay(m) == null && zamanBekle == null && yakinBekle == null && sehirBekle == null) kuyruk.clear()
            if (zamanBekle == null && yakinBekle == null && sehirBekle == null && !notBekle && !kuyruktan && (yapaya(m, sesle) || devam(m, sesle) || ayikla(m, sesle) || bolYap(m, sesle))) return
            if (kuyruktan) parca(m, sesle) else isle(m, sesle)
        }
        // ---- 1.0.40: düzeltmeyi hatırlama, işi ezberleme
        private var ezanBir = false
        /** 1.0.54: «akşam ezanında haber ver» → «bugün saat 17:33'te hatırlat»; şehir biliniyorsa. */
        private fun ezanla(m: String): String { ezanBir = false; val y = a.sehir.split("|"); if (y.size != 3 || !com.bilgin.soz.Ezan.mi(m)) return m; val e = com.bilgin.soz.Ezan.coz(m, com.bilgin.soz.An.simdi(), y[1].toDouble(), y[2].toDouble()) ?: return m; ezanBir = e.bir; return e.soz }
        /** 1.0.53: «telefonun sesini kapat, uyuyacağım» → «telefonun sesini kapat». */
        private fun rahat(m: String): String = try { val t0 = android.os.SystemClock.uptimeMillis(); val x = com.bilgin.soz.Dolgu.at(com.bilgin.soz.Rahat.coz(ezanla(m))); if (bekleyen != null || onayKutu != null) x else { val u = uygulamalar(); com.bilgin.soz.Rahat.sec(x, com.bilgin.soz.An.simdi()) { Komut.varMi(it, u) } ?: x }.also { if (packageName.endsWith(".deneme")) android.util.Log.i("EgemenSoz", "rahat " + (android.os.SystemClock.uptimeMillis() - t0) + " ms") } } catch (e: Exception) { android.util.Log.w("Egemen", "rahat", e); m }
        private var ogSoz = ""; private var sonAn = 0L; private var sonAnlasilmadi = false; private var dogruBekle: String? = null; private var adBekle: List<com.bilgin.soz.Beceri.Adim>? = null; private var ogrenilenden = false
        private fun ogrenmeSozu(m: String, sesle: Boolean): Boolean { val c = this@EkranServisi; val h = Ogrenme.hatira(c); val simdi = android.os.SystemClock.uptimeMillis(); val once = ogSoz.takeIf { it.isNotEmpty() && simdi - sonAn < 180_000 }; val beklemede = zamanBekle != null || yakinBekle != null || sehirBekle != null || notBekle
            adBekle?.let { l -> adBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) bitir("Peki, kaydetmedim.", sesle, m) else isKaydet(l, m.trim().trimEnd('.', '!').take(40), sesle); return true }
            dogruBekle?.let { s -> dogruBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir("Peki.", sesle, m); return true }; hatirla(s, m); ogSoz = m; sonAn = simdi; return false }
            if (beklemede || kuyruktan || ogrenilenden) return false
            if (com.bilgin.soz.Beceri.bittiMi(m) && ogretiyor) { ogretBitti(); return true }
            com.bilgin.soz.Beceri.izle(m)?.let { ad -> bitir("Siz yapın, ben izleyeyim. Bitince ekrandaki «Bitti»ye basın.", sesle, m); ana.postDelayed({ if (panel === this) ogret(ad) }, if (sesle && a.sesli) 3200 else 1500); return true }
            com.bilgin.soz.Beceri.sec(com.bilgin.soz.Zincir.temizle(m), Ogrenme.isler(c))?.let { (i, ek) -> beceriYap(i, ek, m, sesle); return true }
            if (once != null) com.bilgin.soz.Hatira.duzeltme(m)?.let { d -> h.oldu(once, false); Ogrenme.hatiraYaz(c); if (d.isEmpty()) { dogruBekle = once; sorSoz("Özür dilerim. Ne yapmamı istemiştiniz?", m, sesle) } else { hatirla(once, d); ogSoz = d; sonAn = simdi; sonAnlasilmadi = false; isle(d, sesle) }; return true }
            if (once != null && sonAnlasilmadi && simdi - sonAn < 90_000 && com.bilgin.soz.Hatira.ayniIstek(once, m) && telefonBilir(m)) hatirla(once, m)
            ogSoz = m; sonAn = simdi; sonAnlasilmadi = false
            h.ayni(m)?.let { x -> if (!telefonBilir(x.dogru)) return@let; durumY.text = ""; balon("Geçen sefer düzelttiğiniz gibi: «${x.dogru}»", false); ogrenilenden = true; try { isle(x.dogru, sesle) } finally { ogrenilenden = false }; return true }
            return false }
        /** Yalnız telefonun gerçekten yapabildiği söz «doğrusu» diye saklanır. */
        private fun hatirla(soz: String, dogru: String) { if (telefonBilir(dogru) && Ogrenme.hatira(this@EkranServisi).ekle(soz, dogru, System.currentTimeMillis())) { Ogrenme.hatiraYaz(this@EkranServisi); if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenOgren", "düzeltme «$soz» → «$dogru»") } }
        fun ogrendim(l: List<com.bilgin.soz.Beceri.Adim>, ad: String) { if (ad.isEmpty()) { adBekle = l; sorSoz(adimlari(l) + "\nBu işe ne ad vereyim?", "", false) } else isKaydet(l, ad, false) }
        private fun adimlari(l: List<com.bilgin.soz.Beceri.Adim>) = "Şunları gördüm:\n" + l.withIndex().joinToString("\n") { (i, x) -> "${i + 1}. " + com.bilgin.soz.Beceri.tarif(x, uygulamaAdi(x.paket)) }
        private fun isKaydet(l: List<com.bilgin.soz.Beceri.Adim>, ad0: String, sesle: Boolean) { val ad = com.bilgin.soz.ZamanSoz.buyut(ad0.trim()); val c = this@EkranServisi; fun koy(x: List<com.bilgin.soz.Beceri.Adim>) { Ogrenme.isKoy(c, com.bilgin.soz.Beceri.Is(ad, x, ms = System.currentTimeMillis())); bitir("«$ad» işini öğrendim, ${x.size} adım. " + (if (x.any { it.degisir }) "«$ad: …» deyip yazılacak sözü söyleyin." else "«$ad» deyince yaparım."), sesle, ad) }
            val y = l.indexOfLast { it.tur == com.bilgin.soz.Beceri.Tur.YAZ }; if (y < 0) { koy(l); return }
            balon(adimlari(l), false); secTir("«${l[y].metin.take(60)}» yazısı her seferinde aynı mı olsun?", listOf("Hep bunu yaz" to { koy(l) }, "Her seferinde ben söyleyeyim" to { koy(l.mapIndexed { i, a -> if (i == y) a.copy(degisir = true) else a }) }), "Peki, kaydetmedim.", ad, sesle) }
        /** Ezberlenen işi yapar: düğmeyi yerinden değil adından bulur, öndeki reklamı kapatır, gönderen ve ödeyen düğmede sorar, takılınca nerede takıldığını söyler. */
        private fun beceriYap(i0: com.bilgin.soz.Beceri.Is, ek: String, m: String, sesle: Boolean) { if (i0.adimlar.any { it.degisir } && ek.isEmpty()) { sorSoz("Ne yazayım? «${i0.ad}: …» diye söyleyin.", m, sesle); return }
            var i = i0; val d = AtomicBoolean(false); dur = d; mesgul = true; durD.visibility = View.VISIBLE; ortuSay = 0; val takil = com.bilgin.soz.Takilma(40); var sifreden = false
            fun adim(k: Int) { if (d.get() || panel !== this) return; val l = i.adimlar; if (k >= l.size) { val y = i.copy(kez = i.kez + 1); Ogrenme.isKoy(this@EkranServisi, y); bitir("«${i.ad}» tamam.", sesle, m); return }
                val x = l[k]; durumY.text = "${k + 1}/${l.size} · ${com.bilgin.soz.Beceri.tarif(x, uygulamaAdi(x.paket))}"; val t0 = android.os.SystemClock.uptimeMillis(); var kay = 0; var girdi = false; val enCok = if (sifreden) 120_000 else 15_000
                if (x.tur == com.bilgin.soz.Beceri.Tur.AC) { val n = packageManager.getLaunchIntentForPackage(x.paket); if (n == null) { bitir("${uygulamaAdi(x.paket).ifEmpty { "Uygulama" }} telefonda yok; «${i.ad}» yapılamadı.", sesle, m); return }; val iz = izi(EkranOku(this@EkranServisi)); startActivity(n.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TOP)); oturunca(iz, 6000, d) { adim(k + 1) }; return }
                if (x.tur == com.bilgin.soz.Beceri.Tur.SIFRE) { sifreden = true; durumY.text = "Şifrenizi siz yazın, sonra sürdürürüm."; ana.postDelayed({ adim(k + 1) }, 800); return }
                if (x.tur == com.bilgin.soz.Beceri.Tur.KAYDIR || x.tur == com.bilgin.soz.Beceri.Tur.GERI) { adim(k + 1); return }
                fun takildi(neden: String) { mesgul = false; durD.visibility = View.GONE; bitir("${k + 1}. adımda takıldım: ${com.bilgin.soz.Beceri.tarif(x)}. $neden Doğru yere siz basın; öğrenip sürdüreyim.", sesle, m)
                    birDokunus(60) { _, y -> i = i.copy(adimlar = l.mapIndexed { j, z -> if (j == k && x.tur == com.bilgin.soz.Beceri.Tur.BAS && y.tur == com.bilgin.soz.Beceri.Tur.BAS && (y.paket == x.paket || x.paket.isEmpty())) y else z }); if (panel === this) { mesgul = true; durD.visibility = View.VISIBLE; durumY.text = "Öğrendim, sürdürüyorum…"; ana.postDelayed({ adim(k + 1) }, 1500) } } }
                fun sonra(e: EkranOku) { val iz = izi(e); sifreden = false; oturunca(iz, 2500, d) { val n = takil.adim(x.tur.name + x.kimlik + x.yazi + k, izi(EkranOku(this@EkranServisi))); if (n == com.bilgin.soz.Takilma.Neden.YOK) adim(k + 1) else takildi(com.bilgin.soz.Takilma.soz(n)) } }
                fun bak() { if (d.get() || panel !== this) return; val g = android.os.SystemClock.uptimeMillis() - t0; val e = EkranOku(this@EkranServisi); if (Komut.yasak(e.paket)) { bitir("Ekranda banka ya da ayar sayfası var; orada iş yapmam.", sesle, m); return }
                    val (o, b) = ogeler(e); val n = if (e.paket != x.paket) -1 else com.bilgin.soz.Beceri.bul(x, b)
                    if (e.paket == x.paket && x.tur == com.bilgin.soz.Beceri.Tur.BAS && x.kimlik.isEmpty() && x.yazi.isEmpty() && x.sinif.isEmpty()) { if (g < 1500) { ana.postDelayed({ bak() }, 500); return }; val (gn, yk) = boy(); if (noktadaki(e, (x.x * gn).toInt(), (x.y * yk).toInt()).let { it.yazi.isNotEmpty() || it.kimlik.isNotEmpty() }) { takildi("Orada artık başka bir düğme var."); return }; gecir(kok, 500); ana.postDelayed({ dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(Path().apply { moveTo(x.x * gn, x.y * yk) }, 0, 60)).build(), null, null); sonra(e) }, 80); return }
                    if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenBeceri", "$k $g ms paket=${e.paket} bulunan=$n ${com.bilgin.soz.Beceri.tarif(x)} / ${o.map { it.yazi.take(16) }}")
                    if (n >= 0) { if (x.tur == com.bilgin.soz.Beceri.Tur.YAZ) { val y = if (x.degisir) ek else x.metin; uygula(JSONObject().put("eylem", "yaz").put("metin", y), o[n], e); ana.postDelayed({ o[n].dugum.refresh(); if (Komut.sade(y).take(30) in Komut.sade(KutuYazi.ham(o[n].dugum))) { if (k + 1 >= l.size && !SOHBETCI.containsMatchIn(e.paket) && Build.VERSION.SDK_INT >= 30) o[n].dugum.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id); ana.postDelayed({ adim(k + 1) }, 300) } else if (g < 8000) bak() else takildi("Kutuya yazamadım.") }, 500) }
                        else if (com.bilgin.soz.Beceri.riskli(x)) onaySor("«${x.yazi.lines()[0].take(40)}» düğmesine basayım mı?", { uygula(JSONObject().put("eylem", "tikla"), o[n], e); sonra(e) }, { bitir("Basmadım; «${i.ad}» burada durdu.", sesle, m) }) else { uygula(JSONObject().put("eylem", "tikla"), o[n], e); sonra(e) }; return }
                    // bu kez gerekmeyen adım (reklam çıkmadı, iki kez basılmıştı): sonraki adımın düğmesi ekrandaysa atlanır
                    if (g > 1500 && e.paket == x.paket && x.tur == com.bilgin.soz.Beceri.Tur.BAS && com.bilgin.soz.Beceri.atlanir(l, k, b)) { adim(k + 1); return }
                    if (g > enCok) { takildi("Ekranda bulamadım."); return }
                    if (g > 2000 && e.paket == x.paket && !sifreden) { if (ortuSay < 3 && ortuKapat(e, false) { ana.postDelayed({ bak() }, 900) }) return
                        val once = l.getOrNull(k - 1); if (!girdi && once?.tur == com.bilgin.soz.Beceri.Tur.YAZ && !SOHBETCI.containsMatchIn(e.paket) && Build.VERSION.SDK_INT >= 30) { girdi = true; e.ogeler.firstOrNull { it.yaz && it.dugum.isFocused }?.dugum?.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id); ana.postDelayed({ bak() }, 1500); return }
                        if (g > 4000 && kay < 5) { kay++; if (e.kaydirilan.maxByOrNull { it.second }?.first?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD) == true) { ana.postDelayed({ bak() }, 700); return } } }
                    ana.postDelayed({ bak() }, 450) }
                bak() }
            adim(0) }
        // ---- 1.0.34: bir solukta birkaç iş. Her parça tek başına anlaşılıyorsa sırayla yapılır; biri bile anlaşılmazsa söz bütün olarak ele alınır.
        private val kuyruk = ArrayDeque<String>(); private var kuyruktan = false
        private fun siradaki(sesle: Boolean): Boolean { if (kuyruk.isEmpty() || bekleyen != null || onayKutu != null || zamanBekle != null || sehirBekle != null || yakinBekle != null) return false; ana.postDelayed({ if (panel === this && !mesgul && bekleyen == null) kuyruk.removeFirstOrNull()?.let { kuyruktan = true; try { gonder(it, sesle) } finally { kuyruktan = false } } }, 700); return true }
        /** Komut söylemeden anlatılan işler («Ali ustaya 1500 verdim, salı yine gelecek, malzeme listesi…»): çıkarılanlar gösterilir, onaylanınca hepsi yazılır. */
        private fun ayikla(m: String, sesle: Boolean): Boolean { val s = com.bilgin.soz.An.simdi(); val l = com.bilgin.soz.Ayikla.oneri(com.bilgin.soz.Zincir.temizle(m), s); if (l.isEmpty()) return false
            fun ad(o: com.bilgin.soz.Ayikla.Oneri) = when (o) { is com.bilgin.soz.Ayikla.Oneri.Masraf -> "Masraf: ${o.kayit} TL"; is com.bilgin.soz.Ayikla.Oneri.Hatirlat -> "Hatırlatma: " + o.l.joinToString("; ") { com.bilgin.soz.ZamanSoz.tarif(it, s) }; is com.bilgin.soz.Ayikla.Oneri.Liste -> "${o.ad}: ${o.kalemler.joinToString(", ")}" }
            onayla("Şunları çıkardım, yazayım mı?\n" + l.joinToString("\n") { "• " + ad(it) }, "Hepsini yaz", "Peki, yazmadım.", m, sesle) { val geri = ArrayList<() -> Unit>(); val oldu = ArrayList<String>(); val c = this@EkranServisi
                l.let { x -> Masraf.yaz(c, x.filterIsInstance<com.bilgin.soz.Ayikla.Oneri.Masraf>().mapNotNull { com.bilgin.tablo.SatirKoy.coz(it.kayit + " TL") })?.let { oldu.add("masrafı tabloya"); geri.add(it.third) }
                    x.filterIsInstance<com.bilgin.soz.Ayikla.Oneri.Hatirlat>().flatMap { it.l }.takeIf { it.isNotEmpty() }?.let { h -> for (q in h) Hatirlat.ekle(c, q.metin, q.zaman!!.ms(), q.tekrar); oldu.add(if (h.size == 1) "hatırlatmayı" else "${h.size} hatırlatmayı"); geri.add { val g = Hatirlat.gruplar(c); for (q in h) g.filter { it.metin == q.metin && it.id == 0 && it.ms == q.zaman!!.ms() }.forEach { Hatirlat.sil(c, it) } } }
                    x.filterIsInstance<com.bilgin.soz.Ayikla.Oneri.Liste>().forEach { q -> val n = defter.yeni(q.ad, q.kalemler.map { com.bilgin.defter.Paragraf(it, "todo") }); oldu.add("«${q.ad}» notunu"); geri.add { defter.sil(n.k) } } }
                bitir("Yazdım: ${oldu.joinToString(", ")}." + (if (l.any { it is com.bilgin.soz.Ayikla.Oneri.Hatirlat }) kurUyari() else ""), sesle, m); geriAl { geri.forEach { it() } } }
            return true }
        fun ayiklaNot(m: String) = ayikla(m, false)
        /** 1.0.48: söz bütün olarak bölünür (Plan). Kaç iş anlaşıldıysa sırayla yapılır; iş olmayan cümle öteki işin adına karışmaz, söylenir. */
        private fun planla(m: String, sesle: Boolean): Boolean { val simdi = com.bilgin.soz.An.simdi(); if (com.bilgin.soz.Duzelt.ikiSaat(com.bilgin.soz.Zincir.temizle(m)) != null) return false; val u = uygulamalar(); val p = try { com.bilgin.soz.Plan.coz(m, simdi) { Komut.varMi(it, u) } } catch (e: Exception) { android.util.Log.w("Egemen", "plan", e); null } ?: return false
            iz("plan " + p.isler.size); if (p.atlanan.any { com.bilgin.soz.Plan.bosNot(it) }) balon("Not almadım, ne yazacağımı söylemediniz. «Not al» deyip arkasından söyleyin.", false); val at = p.atlanan.filter { it.trim().contains(' ') && it.length > 7 && !it.contains(trR("(?iu)teşekkür|sağ ol|hadi bakalım|kolay gelsin|merhaba|egemen")) }; val (ks, dg) = at.partition { com.bilgin.soz.Plan.kosulMu(it) }; if (dg.isNotEmpty()) balon("Bunu iş saymadım: " + dg.joinToString(", ") { "«${it.trim()}»" }, false); if (ks.isNotEmpty()) balon("Bunu yapamam, o zaman siz söyleyin: " + ks.joinToString(", ") { "«${it.trim()}»" }, false)
            val k = p.isler.map { com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(it), simdi) as? Is.Kur }; if (k.size > 1 && k.none { it == null } && isYap(Is.Kur(k.flatMap { it!!.l }, k.map { it!!.suphe }.filter { it.isNotEmpty() }.joinToString()), m, sesle)) return true      // hepsi hatırlatmaysa tek cevap, tek «Geri al»
            kuyruk.clear(); kuyruk.addAll(p.isler.drop(1)); parca(p.isler[0], sesle); return true }
        /** Bölünen sözün bir parçası: içinde birbirine bağlı adımlar varsa («sesi kıs, feneri kapat») hepsi yapılır. */
        private fun parca(x: String, sesle: Boolean) { val z = zincir(x); if (z != null && z.size > 1 && z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } && z.none { it is com.bilgin.soz.Zincir.Adim.Yap && it.i !is Is.Ses && it.i !is Is.Fener && it.i !is Is.Medya && it.i !is Is.Cevap && it.i != Is.Pil }) zincirYap(z, x, sesle) else isle(x, sesle) }
        private fun bolYap(m: String, sesle: Boolean): Boolean { if (planla(m, sesle)) return true; val s = com.bilgin.soz.Zincir.temizle(m); val b = com.bilgin.soz.Bol.coz(s) ?: return false; val simdi = com.bilgin.soz.An.simdi()
            if (com.bilgin.soz.Duzelt.ikiSaat(s) == null) zincir(m)?.let { z -> if (z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } && z.dropLast(1).none { it is com.bilgin.soz.Zincir.Adim.Yap && it.i !is Is.Ses && it.i !is Is.Fener && it.i !is Is.Medya && it.i !is Is.Cevap && it.i != Is.Pil }) { if (z.size < b.l.size) return false; zincirYap(z, m, sesle); return true } }
            val p = b.l.map { com.bilgin.soz.Bol.yalin(it) }; val ne = arrayOfNulls<Any>(p.size); val butun = com.bilgin.soz.Isler.coz(s, simdi); val icerik = butun is Is.Mesaj || butun is Is.Not      // mesajın, notun içindeki «bir de» başka iş olmayabilir
            for ((k, x) in p.withIndex()) { val i = com.bilgin.soz.Isler.coz(x, simdi); ne[k] = if (i != null && i !is Is.NotYeni && i !is Is.NeZaman && i !is Is.Bas) i.javaClass else zincir(x)?.takeIf { z -> z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } }?.let { it.first().javaClass } }
            p.map { com.bilgin.soz.Isler.coz(it, simdi) }.let { l -> if (l.all { it is Is.Kur }) { val k = l.map { it as Is.Kur }; if (isYap(Is.Kur(k.flatMap { it.l }, k.map { it.suphe }.filter { it.isNotEmpty() }.joinToString()), m, sesle)) return true } }      // hepsi hatırlatmaysa tek cevapta, tek «Geri al» ile
            fun karar(): Boolean { if (ne.any { it == null } || !b.acik && ne.toSet().size < ne.size) return false; kuyruk.clear(); kuyruk.addAll(p.drop(1)); isle(p[0], sesle); return true }
            val eksik = p.indices.filter { ne[it] == null }; if (eksik.isEmpty()) return karar(); if (icerik || !Kafa.hazirMi(this@EkranServisi)) return false
            mesgul = true; durumY.text = "Düşünüyorum…"; fun bak(n: Int) { if (n >= eksik.size) { mesgul = false; if (!karar()) isle(m, sesle); return }; val x = p[eksik[n]]
                Kafa.sor(this@EkranServisi, x) { l -> if (panel === this) { val (ad, g) = l.firstOrNull() ?: ("" to 0f); val r = if (g < (if (b.acik) .7f else .85f) || ad == "soru") null else try { com.bilgin.soz.Anla.isle(ad, x, simdi, uygulamalar().map { it.first }) } catch (_: Exception) { null }; ne[eksik[n]] = r?.let { it.i?.takeIf { i -> i !is Is.NeZaman }?.javaClass ?: it.z?.first()?.javaClass ?: it.k?.javaClass }; if (ne[eksik[n]] == null) { mesgul = false; isle(m, sesle) } else bak(n + 1) } } }
            bak(0); return true }
        /** «Claude'a … sor»: içindeki söz telefonun başka bir işine benzese de («hava nasıl») olduğu gibi yazılır. */
        private fun yapaya(m: String, sesle: Boolean): Boolean { val z = com.bilgin.soz.YapayaSoz.coz(m) { Komut.varMi(it, uygulamalar()) } ?: return false; zincirYap(z, m, sesle); return true }
        private var yonetBakti = false
        private fun isle(m: String, sesle: Boolean) {
            if (nottan(m, sesle, true)) return
            if (aramaSozu(m, sesle)) return; if (tarayiciSozu(m, sesle)) return; if (gunluk(m, sesle)) return
            // 1.0.48: «altın fiyatlarını ara»: «ara» dendiyse sayı okunmaz, tarayıcıda aranır
            if (a.araTarayici && com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi()) is Is.Bak && trR("(?iu)(?<!\\p{L})(?:ara|arat|araştır)(?:r mısın|sana|)[.! ]*$").containsMatchIn(m)) com.bilgin.soz.AraSoz.coz(m)?.let { x -> if (tarayicidaAra(x.aranan, m, sesle)) return }
            if (telefondaYap(m, sesle)) return
            // 1.0.50: «dişçi randevum ne zaman»: önce kendi hatırlatmaları
            com.bilgin.soz.BenimIsim.coz(m)?.let { q -> val l = Hatirlat.gruplar(this@EkranServisi).sortedBy { it.ms }; val i = com.bilgin.soz.BenimIsim.bul(q, l.map { it.metin }); if (i >= 0) { bitir("${l[i].metin}: ${Hatirlat.saatYaz(l[i].ms)}.", sesle, m); return }; if (q.benim) { bitir("«${q.ad}» için kayıtlı bir hatırlatma bulamadım. «Yarın onda dişçi randevum var» gibi söylerseniz tutarım.", sesle, m); return } }
            com.bilgin.soz.AraSoz.coz(m)?.let { x -> if ((!x.kisi || Komut.coz(com.bilgin.soz.Zincir.temizle(m)).let { it == Komut.Soru || it is Komut.Yonet }) && Komut.arama(com.bilgin.soz.Zincir.temizle(m)) == null && Komut.konusma(com.bilgin.soz.Zincir.temizle(m)) == null && tarayicidaAra(x.aranan, m, sesle)) return }
            when (val k = Komut.coz(com.bilgin.soz.Zincir.temizle(m))) {
                Komut.Kapat -> { okuyucu?.sus(); if (Komut.kucuk(m) in listOf("sus", "dur")) { durumY.text = "Tamam."; if (kucuk) duraklat() } else kapat(true) }
                is Komut.Yerel -> if (k.eylem == "ac" && !Komut.varMi(k.deger, uygulamalar())) { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; adim(m, ArrayList(), sesle, 0, "") } else bitir(yerel(k), sesle, m)      // uygulama adı değilse ekrandaki bir şeydir
                is Komut.Ara -> araAc(k)?.let { bitir(it, sesle, m) } ?: run { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; adim(m, ArrayList(), sesle, 0, "") }
                is Komut.KisiAra -> kisiAra(k, m, sesle)
                is Komut.KisiKonus -> kisiAra(Komut.KisiAra(k.ad, Komut.Yonet(m)), m, sesle, k.istek)
                is Komut.Yonet -> if (!yonetBakti && Kafa.hazirMi(this@EkranServisi)) { mesgul = true; durumY.text = "Düşünüyorum…"      // «masrafa geç» ekrandaki bir düğme sanılmasın: önce telefonun kendi işi mi diye bakılır
                    Kafa.sor(this@EkranServisi, com.bilgin.soz.Zincir.temizle(m)) { l -> if (panel === this) { mesgul = false; val (ad, g) = l.firstOrNull() ?: ("" to 0f); if (g < .85f || ad in setOf("soru", "uygulama_ac", "uygulamada_ara") || !kafaYap(l, m, sesle)) { yonetBakti = true; try { isle(m, sesle) } finally { yonetBakti = false } } } } } else { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; adim(k.istek, ArrayList(), sesle, 0, "") }
                Komut.Soru -> if (nottan(m, sesle, false)) {} else if (com.bilgin.soz.Isler.onay(m) == false && m.trim().split(" ").size <= 2) bitir("Peki.", sesle, m) else if (!a.beyin || !Kafa.hazirMi(this@EkranServisi)) sor(m, sesle) else { mesgul = true; durumY.text = "Düşünüyorum…"      // uzaktaki bilgisayara sormadan önce telefondaki kafaya bakılır
                    Kafa.sor(this@EkranServisi, com.bilgin.soz.Zincir.temizle(m)) { l -> if (panel === this) { mesgul = false; if ((l.firstOrNull()?.second ?: 0f) < .5f || l.first().first == "soru" || !kafaYap(l, m, sesle)) sor(m, sesle) } } }
            }
        }
        // ---- 1.0.24: internetsiz sesle iş. İşi telefon biliyorsa internet varken de telefonda yapılır (bekletmez).
        /** Bu sözü telefon tek başına, emin olarak yapabilir mi (yapmaz, yalnız bakar). */
        private fun telefonBilir(m0: String): Boolean { val m = rahat(com.bilgin.soz.Duzelt.coz(m0))
            if (bekleyen != null && com.bilgin.soz.Isler.onay(m) != null || zamanBekle != null || yakinBekle != null || sehirBekle != null || NOT_BUNU.matches(com.bilgin.soz.Isler.sade(m))) return true
            if (com.bilgin.soz.NottanSoru.coz(m)?.let { it.eski && com.bilgin.soz.NottanSoru.bul(it, satirlar()).isNotEmpty() } == true || neydi(m) != null || com.bilgin.soz.Gunluk.coz(m) != null || com.bilgin.soz.TarayiciSoz.coz(m) != null || com.bilgin.soz.AramaYeri.sec(m) != null || a.araTarayici && (com.bilgin.soz.AramaYeri.coz(m) != null || com.bilgin.soz.AramaYeri.haber(m) != null) || a.araTarayici && com.bilgin.soz.AraSoz.coz(m)?.kisi == false) return true; sonIs?.let { (i, z) -> if (android.os.SystemClock.uptimeMillis() - z < com.bilgin.soz.Devam.SURE && com.bilgin.soz.Devam.coz(i, m, com.bilgin.soz.An.simdi()) != null) return true }; if (GERI_AL.matches(com.bilgin.soz.Isler.sade(m))) return true; zincir(m)?.let { z -> if (z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } || a.beyinKapali()) return true }
            return when (val i = com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi()) ?: adla(com.bilgin.soz.Zincir.temizle(m))) { null -> Komut.coz(com.bilgin.soz.Zincir.temizle(m)).let { it is Komut.Kapat || it is Komut.Ara || it is Komut.KisiAra && izinliKisi(it.ad) || it is Komut.Yerel && (it.eylem != "ac" || Komut.varMi(it.deger, uygulamalar())) }
                is Is.Kur -> i.suphe.isEmpty() || a.beyinKapali(); is Is.Mesaj -> izinliKisi(i.kime); is Is.Bas -> basilacak(i.yazi) != null; else -> true }
        }
        private fun izinliKisi(ad: String) = checkSelfPermission(Manifest.permission.READ_CONTACTS) == PackageManager.PERMISSION_GRANTED && Komut.kisiBul(ad, rehber()).isNotEmpty()
        private fun basilacak(y: String): Pair<EkranOku.Oge, EkranOku>? { val e = EkranOku(this@EkranServisi); val s = Komut.sade(y); if (s.length < 2) return null; val l = e.ogeler.filter { it.tikla && !it.sifre }; return (l.filter { Komut.sade(it.yazi) == s }.ifEmpty { l.filter { Komut.sade(it.yazi).startsWith(s) } }).singleOrNull()?.let { it to e } }

        /** «Dişçi ne zamandı»: kurulu ya da az önce çalmış hatırlatmadan cevaplanır. */
        private fun neydi(m: String): String? { if (zamanBekle != null || yakinBekle != null || sehirBekle != null || notBekle) return null; if (com.bilgin.soz.Kargo.soruMu(m)) return if (!a.kargo) "Kargonuzu bilmem için kargo bildirimlerine bakmam gerekiyor. Ayarlar'dan «Kargo bildirimlerini izle»yi açın." else com.bilgin.soz.Kargo.cevap(a.kargolar) { Hatirlat.saatYaz(it) }; val (w, kesin) = com.bilgin.soz.Isler.neydi(m) ?: return null; val l = Hatirlat.gruplar(this@EkranServisi).filter { com.bilgin.soz.Isler.neydiUyar(w, it.metin) }.take(4); if (l.isNotEmpty()) return l.joinToString("\n") { i -> satir(i).replaceFirstChar { if (it == 'i') "İ" else it.uppercase() } + "." }
            Hatirlat.gecmis(this@EkranServisi).firstOrNull { com.bilgin.soz.Isler.neydiUyar(w, it.metin) }?.let { i -> val g = com.bilgin.soz.An.ms(i.ms); return "«${i.metin}» " + (if (simdiGun() - g.gun == 1) "dün " + g.saatYazi else Hatirlat.saatYaz(i.ms)) + " çalmıştı, yenisi kurulu değil." }
            return if (kesin) "«${com.bilgin.soz.ZamanSoz.buyut(w.joinToString(" "))}» için kurulu hatırlatma bulamadım." else null }
        private fun simdiGun() = com.bilgin.soz.An.simdi().gun
        /** Söz telefonun kendi işiyse yapar ve true döner; değilse eski yoldan sürer. */
        private fun telefondaYap(m: String, sesle: Boolean): Boolean {
            val simdi = com.bilgin.soz.An.simdi()
            if (CalServisi.su.isNotEmpty()) com.bilgin.soz.Gunluk.calarken(m)?.let { ne -> val c = this@EkranServisi; Hatirlat.ekranda(c).firstOrNull { it.anahtar == CalServisi.su }?.let { i -> val son = Hatirlat.birinci(c, i.metin) || !AlarmSes.ikiTamam(c); if (ne == "sus") { Hatirlat.sustur(c, i); bitir(if (son) "Kapattım." else "Susturdum. Üç dakika sonra bir daha çalar.", false, m) } else { Hatirlat.basildi(c, i, if (ne == "10") Hatirlat.ERTELE else Hatirlat.ERTELE1); bitir(if (ne == "10") "10 dakika sonra yeniden çalar." else "1 saat sonra yeniden çalar.", false, m) }; return true } }
            neydi(m)?.let { bitir(it, sesle, m); return true }
            yakinBekle?.let { (y, ilk) -> yakinBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir("Peki.", sesle, m); return true }
                val ad = m.trim().trimEnd('.', '!', '?').replace(trR("(?iu)^(?:adı|onun adı|rehberde)\\s+|\\s+(?:diye|olarak|adıyla|ismiyle)(?:\\s+kayıtlı.*)?$|\\s+kayıtlı.*$"), ""); val l = Komut.kisiBul(ad, rehber()); val yaz = { x: Pair<String, String> -> a.yakinlar = a.yakinlar + (y to x); balon("Tamam, $y: ${x.first}.", false); gonder(ilk, sesle) }
                if (l.isEmpty()) { yakinBekle = y to ilk; sorSoz("Rehberde «$ad» yok. Rehberde yazan adını söyler misiniz?", m, sesle) } else if (l.size == 1) yaz(l[0]) else secTir("Hangisi?", l.take(6).map { x -> "${x.first} · ${x.second}" to { yaz(x) } }, "Peki.", m, sesle); return true }
            com.bilgin.soz.Yakin.degis(m)?.let { y -> if (y in a.yakinlar) { a.yakinlar = a.yakinlar - y; bitir("Unuttum. Bir dahaki sefere «$y» deyince kim olduğunu sorarım.", sesle, m); return true } }
            zamanBekle?.let { h -> zamanBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir("Peki, kurmadım.", sesle, m); return true }
                com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), simdi).let { y -> if (y == null || y is Is.Kur || y is Is.NeZaman) com.bilgin.soz.Isler.birlestir(h, m, simdi) else null }?.let { return isYap(it, m, sesle) }
                if (com.bilgin.soz.Isler.coz(m, simdi) == null && Komut.coz(m) == Komut.Soru) { zamanBekle = h; sorSoz("Zamanı anlayamadım. «Yarın sekizde» ya da «yarım saat sonra» gibi söyleyin.", m, sesle); return true } }
            sehirBekle?.let { (h, ilk) -> sehirBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir("Peki.", sesle, m); return true }; if (m.trim().split(Regex("\\s+")).size <= 3 && com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), simdi) == null && Komut.coz(com.bilgin.soz.Zincir.temizle(m)) == Komut.Soru && zincir(m) == null) { sehirGeldi(h, ilk, m, sesle); return true } }
            val s = com.bilgin.soz.Zincir.temizle(m)
            if (notBekle) { notBekle = false; if (com.bilgin.soz.Isler.onay(m) == false) bitir("Yazmadım.", sesle, m) else notAl(m.trim(), m, sesle); return true }
            if (NOT_BUNU.matches(com.bilgin.soz.Isler.sade(s))) { if (secili.isNotBlank()) { val y = secili; secili = ""; notAl(y, m, sesle) } else { notBekle = true; sorSoz("Ne yazayım?", m, sesle) }; return true }
            fiyatSon?.let { x -> if (trR("(?iu)^(?:şimdi )?(?:fiyat(?:lar)?(?:a|ları|larına|lara)? (?:bak|oku|göster)|devam(?: et)?|geçtim)\\p{L}*[.! ]*$").matches(s)) { fiyatSon = null; zincirYap(listOf(x), m, sesle); return true } }
            if (com.bilgin.soz.EkranTarih.istekMi(s) && ekrandanKur(s, m, sesle)) return true
            val i = com.bilgin.soz.Cekirdek.temiz(com.bilgin.soz.Isler.coz(s, simdi) ?: adla(s), s, simdi)
            if (i == null || i is Is.Mesaj || i is Is.Bas || i is Is.Ekran) zincir(m)?.let { z -> if (z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } || !beyinVar()) { zincirYap(z, m, sesle); return true } }
            if (i == null && aldim(s, m, sesle)) return true
            return i?.let { isYap(it, m, sesle) } ?: false
        }
        /** «Sütü aldım»: son listede varsa işaretlenir. */
        private fun aldim(s: String, m: String, sesle: Boolean): Boolean { val n = sonListe() ?: return false; val p = com.bilgin.defter.Metin.paragraflar(n.satirlar); val l = com.bilgin.defter.Kalem.alinan(s, p.map { it.metin to (it.tamam || it.bicim != "todo" && !com.bilgin.defter.Metin.listeMi(n.baslik)) }); if (l.isEmpty()) return false
            defter.kaydet(n.k, n.baslik, p.mapIndexed { j, x -> if (j in l) com.bilgin.defter.Paragraf(x.metin, "todo", true) else x }); val k = p.filterIndexed { j, x -> j !in l && !x.tamam && x.metin.isNotBlank() }.map { it.metin.trim() }
            bitir("İşaretledim: ${l.joinToString(", ") { p[it].metin.trim() }}." + (if (k.isEmpty()) " Listede kalan yok." else " Kalan: ${k.take(8).joinToString(", ")}" + (if (k.size > 8) "…" else ".")), sesle, m); notDugme(n.k) { defter.kaydet(n.k, n.baslik, p) }; return true }
        /** Bir solukta söylenen birkaç iş; tek işse null. «YouTube'u aç, oraya … yaz» doğrudan arama sayfasını açar. */
        private fun zincir(m: String): List<com.bilgin.soz.Zincir.Adim>? { com.bilgin.soz.YapayaSoz.coz(m) { Komut.varMi(it, uygulamalar()) }?.let { return it }; com.bilgin.soz.Uygulamada.coz(m) { Komut.varMi(it, uygulamalar()) }?.let { return it }; if (Komut.arama(com.bilgin.soz.Zincir.temizle(m)) != null) return null; val u = uygulamalar(); return com.bilgin.soz.Zincir.coz(m, com.bilgin.soz.An.simdi()) { Komut.varMi(it, u) } }
        /** Adımları sırayla yapar. Bir adım olmazsa durur, hangisinin olduğu ve hangisinin olmadığı söylenir. */
        private fun zincirYap(l: List<com.bilgin.soz.Zincir.Adim>, m: String, sesle: Boolean) {
            val d = AtomicBoolean(false); dur = d; mesgul = true; durD.visibility = View.VISIBLE; val oldu = ArrayList<String>(); ortuSay = 0
            fun bitti(ek: String = "") { bitir((oldu + ek).filter { it.isNotEmpty() }.joinToString(" "), sesle, m) }
            fun adim(k: Int) {
                if (d.get() || panel !== this) return; if (k >= l.size) { bitti(); if (l.any { it is com.bilgin.soz.Zincir.Adim.Yaz }) ana.postDelayed({ if (panel === this && !mesgul && dinle == null) { kapat(); cipGoster(oldu.last(), null, 6000) {} } }, 1200); return }
                val e = EkranOku(this@EkranServisi); val iz = izi(e); fun sonra(ms: Int) = oturunca(iz, ms, d) { adim(k + 1) }
                when (val x = l[k]) {
                    is com.bilgin.soz.Zincir.Adim.Ac -> { durumY.text = "${x.ad} açılıyor…"; val on = ondenAcilan; ondenAcilan = null; val c = if (on != null && android.os.SystemClock.uptimeMillis() - on.second < 9000 && on.first == Komut.uygulama(x.ad, uygulamalar())?.second) x.ad.let { q -> uygulamalar().firstOrNull { it.second == on.first }?.first ?: q } + " açıldı." else uygulamaAc(x.ad); if (c == null) bitti("«${x.ad}» uygulamasını açamadım.") else { val p = Komut.uygulama(x.ad, uygulamalar())?.second; oldu.add(c); acilinca(p, (l.getOrNull(k + 1) as? com.bilgin.soz.Zincir.Adim.Yaz)?.ara == false, iz, if (p == e.paket) 900 else 5000, d) { val g = EkranOku(this@EkranServisi); if (p != null && g.paket != p && g.paket.isNotEmpty() && !Komut.yasak(p) && k + 1 < l.size) { oldu.removeAt(oldu.size - 1); bitti("${x.ad} açılmadı; ekranda ${g.uygulama} duruyor.") } else adim(k + 1) } } }
                    is com.bilgin.soz.Zincir.Adim.Yaz -> { iz("SURE acildi"); durumY.text = "Yazılıyor…"; kutuyaYaz(x.metin, d, 0, ara = x.ara) { y -> if (y == null) { kopyala(x.metin); kapatmayiOgren(ogSoz); bitti("Yazacak yer bulamadım; «${x.metin.take(80)}» yazısını kopyaladım, kutuya basılı tutup yapıştırabilirsiniz.") } else if (x.ara) { oldu.add("«${x.metin.take(80)}» arandı."); adim(k + 1) } else { oldu.add("«${x.metin.take(120)}» yazdım."); iz("SURE yazildi"); if (x.gonder) gonderSor(d, x.metin) { if (it == "Gönderdim." && l.size == 2 && k == 1 && l[0] is com.bilgin.soz.Zincir.Adim.Ac) oldu.clear(); oldu.add(it); adim(k + 1) } else { oldu[oldu.size - 1] += " Göndermeye siz basın."; adim(k + 1) } } } }
                    is com.bilgin.soz.Zincir.Adim.Yerel -> { val y = x.k; oldu.add(if (y is Komut.Yerel) yerel(y) else if (y is Komut.Ara) araAc(y) ?: "Arama açılamadı." else ""); sonra(1500) }
                    is com.bilgin.soz.Zincir.Adim.Yap -> { val sonuncu = k == l.size - 1; val t = TelefonIsi(this@EkranServisi); val c = when (val i = x.i) { is Is.Ses -> t.ses(i); is Is.Fener -> t.fener(i.ac); is Is.Medya -> t.medya(i.ne, i.kez); is Is.Cevap -> i.soz; Is.Pil -> t.pil(); else -> null }
                        if (c != null) { oldu.add(c); ana.postDelayed({ adim(k + 1) }, 250) } else if (sonuncu) { mesgul = false; durD.visibility = View.GONE; if (oldu.isNotEmpty()) balon(oldu.joinToString(" "), false); if (!isYap(x.i, m, sesle)) bitir("Son işi yapamadım.", sesle, m) } else bitti("Kalanını birlikte yapamadım; onu ayrıca söyleyin.") }
                    is com.bilgin.soz.Zincir.Adim.Model -> { durumY.text = "Model seçiliyor…"; modelSec(x.ne, d, 0, false) { y -> if (y.isNotEmpty()) oldu.add(y); adim(k + 1) } }
                    is com.bilgin.soz.Zincir.Adim.Arastir -> if (!tarayicidaAra(x.ne, m, sesle)) arastir(x.ne, d, m, sesle)
                    is com.bilgin.soz.Zincir.Adim.Adres -> if (x.fiyat.isNotEmpty() && !SesModeli.internetVar(this@EkranServisi)) { bitti("İnternet yok, fiyatlara bakamıyorum."); altDugme("İnternet gelince haber ver") { Kuyruk.fiyat(this@EkranServisi, x.fiyat, x.uri); durumY.text = "İnternet gelince bildirim vereceğim." } } else { val c = adresAc(x); if (c == null) bitti("${x.ad} açılamadı.") else if (x.fiyat.isNotEmpty() && k + 1 == l.size) fiyatlar(x, c, d, m, sesle) else if (k + 1 == l.size && x.uri.startsWith("http")) gozle(com.bilgin.soz.Goz.aranan(x), c, iz, d) { oldu.add(it); adim(k + 1) } else { oldu.add(c); if (k + 1 < l.size) sonra(6000) else adim(k + 1) } }
                    is com.bilgin.soz.Zincir.Adim.Cal -> { val c = cal(x); if (c != null) { oldu.add(c); adim(k + 1) } else { oldu.add(araAc(Komut.Ara("youtube", x.aranan)) ?: "YouTube açılamadı."); oturunca(iz, 6000, d) { siraBas(1, "video", d, 0) { y -> oldu.add(y ?: "Çıkan videolardan birine siz dokunun."); adim(k + 1) } } } }
                    is com.bilgin.soz.Zincir.Adim.Sira -> { durumY.text = "Ekrana bakıyorum…"; siraBas(x.n, x.ne, d, 0) { y -> if (y == null) bitti("Ekranda ${if (x.n < 0) "sonuncuyu" else "${x.n}. sırayı"} seçemedim; siz dokunun.") else { oldu.add(y); if (k + 1 < l.size) sonra(3000) else adim(k + 1) } } }
                    is com.bilgin.soz.Zincir.Adim.Sohbet -> sohbetAc(x.kim, d, m, sesle) { y -> if (y == null) bitti() else { oldu.add(y + if (x.arama) " Yukarıdaki telefon simgesine siz basın." else ""); adim(k + 1) } }
                    is com.bilgin.soz.Zincir.Adim.TabloSatir -> tabloyaEkle(x, m, sesle)
                    is com.bilgin.soz.Zincir.Adim.Yapilacak -> { val y = defter.acikIsler(); val h = y.flatMap { it.isler }.map { it.second }; if (h.isEmpty()) bitti("Notlarınızda yapılmamış iş yok.") else { bitti("${h.size} iş duruyor: " + h.take(5).joinToString(", ") { it.trimEnd('.') } + if (h.size > 5) " ve ${h.size - 5} tane daha." else "."); altDugme("Hepsini aç, işaretle") { evAc("yapilacak"); kapat() } } }
                    is com.bilgin.soz.Zincir.Adim.TabloAc -> { val t = tabloBul(x.ad); if (t == null) bitti("«${x.ad}» adında bir tablo bulamadım.") else { bitti("${t.ad} açıldı."); evAc("tablo", t.k); kapat() } }
                    is com.bilgin.soz.Zincir.Adim.Haber -> { durumY.text = "Haberlere bakıyorum…"; Bilgi.haber(x.konu) { l -> if (!d.get() && panel === this) if (l.isNullOrEmpty()) { bitti(if (l == null) "Haberlere ulaşamadım; internete bakın." else "«${x.konu}» için son günlerde haber bulamadım."); if (l == null) netGelince(true, x.konu) else { altDugme("Bütün haberler") { gonder("Haberler neler?") }; altDugme("Tarayıcımda ara") { araAc(Komut.Ara("ara", x.konu + " haberleri")); kapat() } } } else haberGoster(x.konu, l, m, sesle) } }
                    is com.bilgin.soz.Zincir.Adim.Bilgi -> { durumY.text = "Bakıyorum…"; Bilgi.ozet(x.ne) { o, ag -> if (!d.get() && panel === this) if (o == null) { bitti(if (ag) "Vikipedi'de «${x.ne}» için uygun bir sayfa bulamadım." else "Bilgiye ulaşamadım; internete bakın."); if (!ag) netGelince(false, x.ne); altDugme("Tarayıcımda ara") { araAc(Komut.Ara("ara", x.ne)); kapat() } } else { bitir("${o.yazi}\n(Vikipedi: ${o.ad})", sesle, m); altDugme("Sayfayı aç") { adresAc(com.bilgin.soz.Zincir.Adim.Adres(o.ad, emptyList(), o.adres, "")); kapat() }; altDugme("Nota kaydet") { notaYaz(o.ad, o.yazi, o.adres) } } } }
                    is com.bilgin.soz.Zincir.Adim.Sayfa -> bitti(try { startActivity(Intent(x.eylem).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); "${x.ad} ayarları açıldı." } catch (_: Exception) { try { startActivity(Intent(android.provider.Settings.ACTION_SETTINGS).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); "Ayarlar açıldı; ${x.ad} bölümünü oradan seçin." } catch (_: Exception) { "Ayarlar açılamadı." } })
                    is com.bilgin.soz.Zincir.Adim.Kamera -> bitti(try { startActivity(Intent(if (x.video) android.provider.MediaStore.INTENT_ACTION_VIDEO_CAMERA else android.provider.MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); ana.postDelayed({ if (panel === this) kapat() }, 1800); if (x.video) "Kamera açıldı, kaydı siz başlatın." else "Kamera açıldı, düğmesine siz basın." } catch (_: Exception) { "Kamera açılamadı." })
                    is com.bilgin.soz.Zincir.Adim.Bilinmez -> bitti("«${x.soz.take(80)}» kısmını anlayamadım.")
                }
            }
            adim(0)
        }
        /** Ekrandaki listenin [n]. öğesine dokunur. Sayfa daha yükleniyorsa bekler; dokunduktan sonra ekranın değiştiğine bakar. */
        private fun siraBas(n: Int, ne: String, d: AtomicBoolean, kez: Int, son: (String?) -> Unit) {
            if (d.get() || panel !== this) return; val e = EkranOku(this@EkranServisi); if (Komut.yasak(e.paket)) { son(null); return }; val (g, y) = boy()
            val l = e.ogeler.filter { it.tikla && !it.yaz && !it.sifre }; val i = com.bilgin.soz.Uygulamada.sec(l.map { com.bilgin.soz.Uygulamada.Oge(it.yazi, it.yer.left, it.yer.top, it.yer.right, it.yer.bottom) }, n, ne, g, y, cz.y, kez < 8)
            if (i < 0) { if (kez < 12) ana.postDelayed({ siraBas(n, ne, d, kez + 1, son) }, 500) else son(null); return }
            val o = l[i]; val iz = izi(e); val ad = o.yazi.lines()[0].split(" · ")[0].trim().take(70); val bas = { zorla: Boolean -> if (zorla) { panel?.kok?.let { gecir(it, 500) }; val r = Rect(o.yer); r.intersect(0, 0, g, y); dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(Path().apply { moveTo(r.exactCenterX(), r.top + r.height() * .35f) }, 0, 60)).build(), null, null) } else uygula(JSONObject().put("eylem", "tikla"), o, e) }
            fun bak(z: Int, zorla: Boolean) { if (d.get() || panel !== this) return; if (izi(EkranOku(this@EkranServisi)) != iz) son("«$ad» açıldı.") else if (z < 6) ana.postDelayed({ bak(z + 1, zorla) }, 350) else if (!zorla) { bas(true); ana.postDelayed({ bak(0, true) }, 400) } else son(null) }
            bas(false); ana.postDelayed({ bak(0, false) }, 450)
        }
        // ---- 1.0.37: açılan alışveriş sayfasındaki ürünler okunur, ucuzdan pahalıya gösterilir. Siteye ayrı istek gitmez; sepete eklenmez, satın alınmaz.
        /** [web]: tarayıcı sayfanın ekranda görünmeyen kısmını da verir; hepsi okunur. */
        private fun dal(n: AccessibilityNodeInfo, d: Int, say: IntArray, web: Boolean): com.bilgin.soz.Fiyat.Dal? { if (d > 60 || say[0]++ > 5000 || !n.isVisibleToUser && !web) return null; val r = Rect(); n.getBoundsInScreen(r); val y = if (n.isPassword || n.isEditable) "" else (n.text?.toString()?.takeIf { it.isNotBlank() } ?: n.contentDescription?.toString() ?: "")
            return com.bilgin.soz.Fiyat.Dal(y, r.top, (0 until n.childCount).mapNotNull { i -> n.getChild(i)?.let { dal(it, d + 1, say, web || it.className == "android.webkit.WebView") } }) }
        /** Alttaki uygulamanın yazıları. Tarayıcının «Çevrilsin mi?» gibi küçük pencereleri de uygulama penceresi sayılır; en çok yazısı olan alınır, eski görüntü kullanılmaz. */
        private fun sayfaDal(): com.bilgin.soz.Fiyat.Dal? { if (Build.VERSION.SDK_INT >= 33) clearCache(); val l = ArrayList<AccessibilityNodeInfo>(); try { rootInActiveWindow?.let { l.add(it) }; for (w in windows) if (w.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_APPLICATION) w.root?.let { l.add(it) } } catch (_: Exception) {}
            fun boy(x: com.bilgin.soz.Fiyat.Dal): Int { return x.yazi.length + x.cocuk.sumOf { boy(it) } }; val y = l.filter { it.packageName != packageName }.distinctBy { it.windowId }.mapNotNull { n -> dal(n, 0, intArrayOf(0), false)?.let { it to boy(it) } }; iz("sayfa pencere=${y.size} yazi=${y.map { it.second }}"); return y.maxByOrNull { it.second }?.first }
        private fun fiyatlar(x: com.bilgin.soz.Zincir.Adim.Adres, acildi: String, d: AtomicBoolean, m: String, sesle: Boolean) {
            durumY.text = "Fiyatlara bakıyorum…"; val l = ArrayList<com.bilgin.soz.Fiyat.Urun>(); val t0 = android.os.SystemClock.uptimeMillis(); var kaydi = 0; var bosKay = 0; var once = -1; var paket = ""
            fun son() { val u = com.bilgin.soz.Fiyat.uygun(l, x.fiyat); if (u.isEmpty()) { bitir("$acildi Fiyatları okuyamadım; sayfa açık, oradan bakın.", sesle, m); return }
                bitir(com.bilgin.soz.Fiyat.soz(u, x.ad != "Akakçe"), sesle, m); for (y in u) altDugme("${y.yazi}\n${com.bilgin.soz.Fiyat.kisa(y.ad, 90)}") { urunAc(y, x) }
                altDugme("Nota kaydet") { notaYaz(com.bilgin.soz.ZamanSoz.buyut(x.fiyat) + " fiyatları", x.ad + ", " + java.text.SimpleDateFormat("d MMMM", java.util.Locale("tr")).format(java.util.Date()) + "\n" + u.joinToString("\n") { "• ${it.yazi}: ${it.ad}" }, x.uri) } }
            fun bak() { if (d.get() || panel !== this) return; if (Build.VERSION.SDK_INT >= 33) clearCache(); val e = EkranOku(this@EkranServisi); val g = android.os.SystemClock.uptimeMillis() - t0
                if (paket.isNotEmpty() && e.paket != paket) { son(); return }      // kullanıcı başka uygulamaya geçti
                if (com.bilgin.soz.Fiyat.engelMi(e.yazi)) { bitir("$acildi Sayfa insan olduğunuzu soruyor; onu siz geçin, sonra «fiyatlara bak» deyin.", sesle, m); fiyatSon = x; return }
                val y = sayfaDal()?.let { com.bilgin.soz.Fiyat.oku(it) } ?: emptyList(); val v = com.bilgin.soz.Fiyat.uygun(y, x.fiyat)
                if (v.isEmpty() && l.isEmpty()) { if (g > 4000 && ortuSay == 0 && ortuKapat(e, false) { ana.postDelayed({ bak() }, 900) }) return; if (g < 15000) ana.postDelayed({ bak() }, 600) else son(); return }; if (paket.isEmpty()) paket = e.paket
                if (y.size != once && kaydi == 0) { once = y.size; ana.postDelayed({ bak() }, 500); return }      // sayfa daha doluyor
                val n0 = l.size; l.addAll(v.filter { q -> l.none { it.ad == q.ad && it.kurus == q.kurus } }); if (l.size > n0) bosKay = 0 else bosKay++; if (kaydi < 6 && bosKay < 3 && l.size < 10 && g < 20000) { kaydi++; val s = e.kaydirilan.maxByOrNull { it.second }?.first; if (s?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD) == true) { ana.postDelayed({ bak() }, 800); return } }
                son() }
            ana.postDelayed({ bak() }, 1500) }
        /** Kartta görünen ürün: sayfada adıyla aranıp açılır; görünmüyorsa arama sayfası yeniden açılır. */
        private fun urunAc(u: com.bilgin.soz.Fiyat.Urun, x: com.bilgin.soz.Zincir.Adim.Adres) { val ad = u.ad.take(40); fun bak(kez: Int) { val n = try { rootInActiveWindow?.takeIf { it.packageName != packageName } ?: windows.firstOrNull { it.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_APPLICATION }?.root } catch (_: Exception) { null }
                var h: AccessibilityNodeInfo? = n?.let { bulDugum(it, ad, intArrayOf(0)) }; while (h != null && !h.isClickable) h = h.parent; if (h?.performAction(AccessibilityNodeInfo.ACTION_CLICK) == true) { kapat(); return }
                val s = EkranOku(this@EkranServisi).kaydirilan.maxByOrNull { it.second }?.first; if (kez < 4 && s?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD) == true) ana.postDelayed({ if (panel === this) bak(kez + 1) }, 700) else { adresAc(x); kapat() } }; bak(0) }
        private fun bulDugum(n: AccessibilityNodeInfo, ad: String, say: IntArray): AccessibilityNodeInfo? { if (say[0]++ > 3000 || !n.isVisibleToUser) return null; if ((n.text ?: n.contentDescription)?.toString()?.replace(Regex("\\s+"), " ")?.contains(ad) == true) return n; for (i in 0 until n.childCount) n.getChild(i)?.let { bulDugum(it, ad, say) }?.let { return it }; return null }

        // ---- 1.0.37: yapay zekâ uygulamasında model seçme
        private fun modelSec(ne: String, d: AtomicBoolean, kez: Int, menu: Boolean, son: (String) -> Unit) { if (d.get() || panel !== this) return; val e = EkranOku(this@EkranServisi); if (Komut.yasak(e.paket)) { son(""); return }
            val l = e.ogeler.filter { it.tikla && !it.yaz && !it.sifre }; val i = com.bilgin.soz.Uygulamada.modelSec(l.map { it.yazi }, ne, menu); val iz = izi(e)
            when { i == -2 -> son("${l.map { it.yazi }.let { y -> y[com.bilgin.soz.Uygulamada.modelSec(y, "", false).coerceAtLeast(0)] }.lines()[0].take(40)} zaten seçili.")
                i >= 0 -> { val ad = l[i].yazi.lines()[0].split(" · ")[0].take(40); uygula(JSONObject().put("eylem", "tikla"), l[i], e); if (menu) oturunca(iz, 2500, d) { son("Model: $ad.") } else oturunca(iz, 2500, d) { modelSec(ne, d, 0, true, son) } }
                kez < (if (menu) 5 else 10) -> ana.postDelayed({ modelSec(ne, d, kez + 1, menu, son) }, 500)
                menu -> { performGlobalAction(GLOBAL_ACTION_BACK); ana.postDelayed({ son("İstediğiniz modeli listede bulamadım; açık olan modelle sürdürdüm.") }, 700) }
                else -> son("Model düğmesini bulamadım; açık olan modelle sürdürdüm.") } }

        // ---- 1.0.46: günlük asistan sözleri
        private fun gunluk(m: String, sesle: Boolean): Boolean { val g = com.bilgin.soz.Gunluk.coz(m) ?: return false; val c = this@EkranServisi; val simdi = com.bilgin.soz.An.simdi(); fun git(i: Intent, s: String): Boolean { bitir(try { startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); s } catch (_: Exception) { "Bu telefonda açılamadı." }, false, m); return true }
            when (g) {
                is com.bilgin.soz.Gunluk.G.Tut -> { val b = com.bilgin.soz.An.simdi(); val y = g.metin.trimEnd('.') + " · " + com.bilgin.soz.Isler.uzunGun(b.gun) + " " + b.saatYazi; val n = aklim(); val once = n?.let { com.bilgin.defter.Metin.paragraflar(it.satirlar) }; val k = if (n == null) defter.yeni(AKLIM, listOf(com.bilgin.defter.Paragraf(y, "li"))).k else { defter.kaydet(n.k, n.baslik, once!! + com.bilgin.defter.Paragraf(y, "li")); n.k }
                    bitir("Aklımda. Sorunca söylerim.", sesle, m); notDugme(k) { if (once == null) defter.sil(k) else defter.kaydet(k, AKLIM, once) } }
                is com.bilgin.soz.Gunluk.G.Sor -> { val l = aklimdakiler(); val i = com.bilgin.soz.Gunluk.bul(g.sozler, l.map { it.substringBeforeLast(" · ") }); if (i < 0) return false; bitir(aklimSoz(l[i]), sesle, m) }
                com.bilgin.soz.Gunluk.G.Aklimdakiler -> { val l = aklimdakiler(); if (l.isEmpty()) bitir("Aklımda bir şey yok. «Anahtarı çekmeceye koydum» gibi söyleyin, sonra sorunca söylerim.", sesle, m) else { bitir("Aklımdakiler:\n" + l.takeLast(12).joinToString("\n") { "• " + it.substringBeforeLast(" · ") }, sesle, m); aklim()?.let { n -> altDugme("Hepsini aç") { evAc("not", n.k); kapat() } } } }
                com.bilgin.soz.Gunluk.G.Tekrar -> { if (sonCevap.isEmpty()) return false; bitir(sonCevap, sesle, m) }
                com.bilgin.soz.Gunluk.G.Kisaca -> { if (sonCevap.isEmpty()) return false; bitir(com.bilgin.soz.Ozetle.kisa(sonCevap), sesle, m) }
                com.bilgin.soz.Gunluk.G.Gunaydin, com.bilgin.soz.Gunluk.G.GunOzeti -> { mesgul = true; durumY.text = "Bakıyorum…"; val o = Sabah.ozet(c); val b = (if (g == com.bilgin.soz.Gunluk.G.Gunaydin) (if (simdi.dk < 12 * 60) "Günaydın. " else "Merhaba. ") else "") + "Bugün ${com.bilgin.soz.Isler.uzunGun(simdi.gun)}."; var oldu = false
                    fun son(hava: String) { if (oldu || panel !== this) return; oldu = true; mesgul = false; bitir(listOf(b, hava, if (o == null) "Bugün için hatırlatma yok." else o.first + ".\n" + o.second).filter { it.isNotBlank() }.joinToString("\n"), sesle, m); if (a.sehir.isBlank()) altDugme("Hava da söylensin") { gonder("Bugün hava nasıl") } }
                    if (a.sehir.isBlank() || !SesModeli.internetVar(c)) son("") else { ana.postDelayed({ son("") }, 5000); Bilgi.yer(a.sehir) { y, _ -> if (y == null) son("") else Bilgi.hava(y) { x -> son(if (x == null) "" else Bilgi.havaSoz(x, 0, simdi.gun)) } } } }
                com.bilgin.soz.Gunluk.G.IyiGeceler -> { val y = simdi.gun + 1; val l = Hatirlat.gruplar(c).filter { com.bilgin.soz.An.ms(it.ms).gun == y || com.bilgin.soz.An.ms(it.ms).gun == simdi.gun && it.ms > System.currentTimeMillis() }.sortedBy { it.ms }; bitir("İyi geceler." + if (l.isEmpty()) " Yarın için kurulu bir şey yok." else " Sırada:\n" + l.take(6).joinToString("\n") { "• " + satir(it) }, sesle, m); if (l.isEmpty()) altDugme("Alarm kur") { gonder("Alarm kur") } }
                com.bilgin.soz.Gunluk.G.SonAramalar -> return git(Intent(Intent.ACTION_VIEW, android.provider.CallLog.Calls.CONTENT_URI), "Son aramalar açıldı; aramak için dokunun.")
                com.bilgin.soz.Gunluk.G.Mesajlar -> { kapat(); performGlobalAction(GLOBAL_ACTION_NOTIFICATIONS) }
                com.bilgin.soz.Gunluk.G.Depolama -> { val s = android.os.StatFs(filesDir.path); val gb = { x: Long -> val y = x / 1e9; if (y < 10.0) String.format(java.util.Locale("tr", "TR"), "%.1f", y) else y.toLong().toString() }; bitir("Telefonda ${gb(s.availableBytes)} GB boş yer var, toplam ${gb(s.totalBytes)} GB.", sesle, m); altDugme("Depolama ayarları") { git(Intent("android.settings.INTERNAL_STORAGE_SETTINGS"), "Depolama açıldı.") } }
                com.bilgin.soz.Gunluk.G.Trafik -> return adresAc(com.bilgin.soz.Zincir.Adim.Adres("", listOf("com.google.android.apps.maps"), "https://www.google.com/maps/@?api=1&map_action=map&layer=traffic", "Haritada trafik açıldı."))?.let { bitir(it, false, m); true } ?: false
                com.bilgin.soz.Gunluk.G.SesKaydi -> return git(Intent(android.provider.MediaStore.Audio.Media.RECORD_SOUND_ACTION), "Ses kaydedici açıldı.")
                com.bilgin.soz.Gunluk.G.Reklam -> { val e = EkranOku(c); val d = e.ogeler.firstOrNull { it.tikla && trR("(?iu)^(?:reklam(?:ı|ları)? (?:geç|atla)|geç|atla|skip(?: ad| ads)?)(?:$|\\W)").containsMatchIn(it.yazi) }; if (d == null) bitir("Geçilecek reklam düğmesi daha çıkmamış.", false, m) else { uygula(JSONObject().put("eylem", "tikla"), d, e); bitir("Geçtim.", false, m) } }
                com.bilgin.soz.Gunluk.G.SayfaOzeti -> { val e = EkranOku(c); if (Komut.yasak(e.paket)) { bitir("Bu ekranı okumam.", false, m); return true }; val b = (try { sayfaDal()?.let { com.bilgin.soz.Ozetle.bloklar(it) } } catch (_: Exception) { null }) ?: emptyList(); val l = com.bilgin.soz.Ozetle.ozet(b.ifEmpty { e.yazi.lines() })
                    if (l.isEmpty()) bitir("Bu ekranda özetlenecek kadar yazı yok.", sesle, m) else { val y = l.joinToString("\n") { "• $it" }; bitir("Yazıdaki en önemli cümleler:\n$y", sesle, m); altDugme("Nota kaydet") { notaYaz("Sayfa özeti", y) } } }
                is com.bilgin.soz.Gunluk.G.Dugme -> { val e = EkranOku(c); val d = e.ogeler.filter { it.tikla }.firstOrNull { o -> val y = o.yazi.trim().lowercase(java.util.Locale("tr", "TR")).replace("lıke", "like"); g.adlar.any { y.startsWith(it) } }; if (d == null || Komut.yasak(e.paket)) bitir("Ekranda «${g.ad}» düğmesini göremiyorum.", false, m) else { uygula(JSONObject().put("eylem", "tikla"), d, e); bitir("«${g.ad}» düğmesine bastım.", false, m) } }
                is com.bilgin.soz.Gunluk.G.Uc -> { mesgul = true; var n = 0; fun git() { if (panel !== this) return; val n0 = EkranOku(c).kaydirilan.maxByOrNull { it.second }?.first; val oldu = n0?.performAction(if (g.alt) AccessibilityNodeInfo.ACTION_SCROLL_FORWARD else AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD) == true; if (oldu && ++n < 25) ana.postDelayed({ git() }, 280) else bitir(if (n == 0) "Zaten orada ya da bu sayfa kaymıyor." else if (oldu) "Epey kaydırdım, sayfa daha sürüyor." else if (g.alt) "En alta indim." else "En üste çıktım.", false, m) }; git() }
                is com.bilgin.soz.Gunluk.G.Masraf -> if (tabloBul("masraf") == null) zincirYap(listOf(com.bilgin.soz.Zincir.Adim.TabloSatir("masraf", g.kayit)), m, sesle) else onayla("Masraf tablosuna «${g.kayit}» yazayım mı?", "Evet, yaz", "Peki, yazmadım.", m, sesle) { zincirYap(listOf(com.bilgin.soz.Zincir.Adim.TabloSatir("masraf", g.kayit)), m, sesle) }
                is com.bilgin.soz.Gunluk.G.Zamanli -> { val i = g.i; val z = com.bilgin.soz.Sonra.an(i.zaman, com.bilgin.soz.An.simdi())?.ms()?.let { if (i.zaman.endsWith("sonra", true)) it + System.currentTimeMillis() % 60000 else it }; val zil = i.hemen == "sessiz" || i.sonra == "sessiz" || i.sonra == "sesac"
                    if (z == null || z <= System.currentTimeMillis()) bitir("Saatini anlayamadım. «Bir saat sessize al» ya da «Sabah yediye kadar sessize al» gibi söyleyin.", sesle, m)
                    else if (zil && !SonraIsi.zilIzni(c)) return git(Intent(android.provider.Settings.ACTION_NOTIFICATION_POLICY_ACCESS_SETTINGS), "Zil sesine dokunabilmem için bir kez izin gerekiyor. Açılan sayfada Egemen'i açın, sonra yeniden söyleyin.")
                    else { val once = if (i.hemen.isEmpty()) "" else SonraIsi.yap(c, i.hemen).substringBefore(". ").trimEnd('.') + ". "; SonraIsi.ekle(c, i.sonra, z); bitir(once + Hatirlat.saatYaz(z).replaceFirstChar { it.uppercase(java.util.Locale("tr")) }.replace(Regex("\\d\\d:\\d\\d$")) { "saat " + com.bilgin.soz.Isler.saatEki(it.value) } + " " + com.bilgin.soz.Sonra.yapilacak(i.sonra) + ".", sesle && i.hemen != "sessiz", m); geriAl { SonraIsi.sil(c, i.sonra); if (i.hemen.isNotEmpty()) SonraIsi.yap(c, i.sonra) } } }
                is com.bilgin.soz.Gunluk.G.YaptimMi -> { val l = aklimdakiler(); val x = l.lastOrNull { s -> val w = com.bilgin.soz.Isler.sade(s.substringBeforeLast(" · ")).split(Regex("[^\\p{L}\\d]+")); g.sozler.all { q -> w.any { it.take(minOf(q.length, 5)) == q.take(5) } } }; bitir(if (x != null) aklimSoz(x) else "Bilmiyorum, bana söylememişsiniz. Yapınca «${g.soz.replaceFirstChar { it.uppercase(java.util.Locale("tr")) }}» derseniz saatiyle aklımda tutarım.", sesle, m) }
                is com.bilgin.soz.Gunluk.G.SesliCevap -> { val once = a.sesli; a.sesli = g.ac; bitir(if (g.ac) "Tamam, cevapları sesli söylerim." else "Tamam, cevapları yalnız yazarım.", g.ac, m); geriAl { a.sesli = once } }
                com.bilgin.soz.Gunluk.G.BizimAyar -> return git(Intent(c, AyarActivity::class.java), "Egemen'in ayarları açıldı.")
                com.bilgin.soz.Gunluk.G.SesYanlis -> { startActivity(Intent(c, AyarActivity::class.java).putExtra("sesdene", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); kapat(true) }
                is com.bilgin.soz.Gunluk.G.Yazdir -> if (g.tablo) { val x = if (g.ad.isEmpty()) defter.tablolar().maxByOrNull { it.guncelleme } else tabloBul(g.ad); if (x == null) bitir(if (g.ad.isEmpty()) "Daha tablonuz yok." else "«${g.ad}» adında bir tablo bulamadım.", sesle, m) else { evAc("tablo_cikti", x.k); kapat(true) } }
                    else { val x = if (g.ad.isEmpty()) defter.liste(en = 40).filter { it.baslik != AKLIM }.maxByOrNull { it.guncelleme } else defter.bul(g.ad).firstOrNull(); if (x == null) bitir(if (g.ad.isEmpty()) "Daha notunuz yok." else "«${g.ad}» adında bir not bulamadım.", sesle, m) else { evAc("cikti", x.k); kapat(true) } }
                com.bilgin.soz.Gunluk.G.YedekAl -> if (a.yedekYeri.isEmpty()) return git(Intent(c, AyarActivity::class.java), "Yedek için önce bir klasör seçmelisiniz: açılan sayfada «Yedek»e dokunun, «Klasör seç» deyin. Sonra haftada bir kendiliğinden alınır.") else { durumY.text = "Yedekleniyor…"; Yedek.simdi(c) { h -> if (panel === this) bitir(h?.let { "Yedek alınamadı: $it" } ?: ("Yedek alındı" + (if (a.yedekOzet.isNotEmpty()) ": ${a.yedekOzet}" else "") + "."), sesle, m) } }
                com.bilgin.soz.Gunluk.G.Yanlis -> bitir("Özür dilerim. Ne istediğinizi bir daha, kısaca söyleyin.", sesle, m)
                com.bilgin.soz.Gunluk.G.Kopya -> { evAc("kopya"); kapat(true) }
                is com.bilgin.soz.Gunluk.G.KonumAt -> { balon("Konumunuzu ben gönderemiyorum. Sohbeti açıyorum: ataş işaretine, sonra Konum'a dokunun.", false); zincirYap(listOf(com.bilgin.soz.Zincir.Adim.Sohbet(g.kim)), m, sesle) }
                com.bilgin.soz.Gunluk.G.SayfaKaydet -> { val e = EkranOku(this@EkranServisi); if (e.adres.isEmpty()) bitir("Ekranda bir internet adresi göremedim. Sayfayı tarayıcıda açıp en üste kaydırın, yeniden söyleyin.", sesle, m) else { val ad = e.baslik.takeIf { it.length > 3 && !it.equals(e.uygulama, true) && !it.contains("Chrome") }?.take(120); val AD = "Kaydettiğim sayfalar"; val n = defter.liste().firstOrNull { it.baslik == AD }; val once = n?.let { com.bilgin.defter.Metin.paragraflar(it.satirlar) } ?: emptyList(); val yeni = com.bilgin.defter.Paragraf((if (ad != null) "$ad — " else "") + e.adres, "li")
                        val k = if (n == null) defter.yeni(AD, listOf(yeni)).k else { defter.kaydet(n.k, n.baslik, once + yeni); n.k }; bitir("Sayfanın adresini «$AD» notuna yazdım: ${e.adres.take(80)}", sesle, m); notDugme(k) { defter.kaydet(k, AD, once) } } }
                is com.bilgin.soz.Gunluk.G.YeniTablo -> { val v = defter.tablolar().firstOrNull { com.bilgin.defter.Metin.sade(it.ad) == com.bilgin.defter.Metin.sade(g.ad) }?.k; val k = v ?: defter.tabloYaz(null, g.ad, com.bilgin.tablo.Kitap().json(), "", ""); evAc("tablo", k); kapat() }
                is com.bilgin.soz.Gunluk.G.YeniNot -> { val n = defter.bul(g.ad).firstOrNull { com.bilgin.defter.Metin.sade(it.baslik) == com.bilgin.defter.Metin.sade(g.ad) }?.k ?: defter.yeni(g.ad).k; evAc("not", n); kapat() }
                com.bilgin.soz.Gunluk.G.Acil -> return git(Intent(Intent.ACTION_DIAL, android.net.Uri.parse("tel:112")), "112 yazıldı. Aramak için yeşil düğmeye basın.").also { kapat(true) }
                is com.bilgin.soz.Gunluk.G.Tusla -> return git(Intent(Intent.ACTION_DIAL, android.net.Uri.parse("tel:" + g.no)), "Numara yazıldı. Aramak için yeşil düğmeye basın.").also { kapat(true) }
                is com.bilgin.soz.Gunluk.G.Paylas -> { val n = (if (g.ad.isNotEmpty()) defter.bul(g.ad + (if (g.liste) " listesi" else "")).ifEmpty { defter.bul(g.ad) }.firstOrNull() else if (g.liste) sonListe() else defter.liste().filter { it.baslik.isNotBlank() || it.satirlar.isNotEmpty() }.maxByOrNull { it.guncelleme })
                    if (n == null) { bitir(if (g.ad.isEmpty()) (if (g.liste) "Daha bir listeniz yok." else "Daha notunuz yok.") else "«${g.ad}» adında bir ${if (g.liste) "liste" else "not"} bulamadım.", sesle, m); return true }; if (com.bilgin.defter.Kilit.kilitli(c, n.k)) { bitir("Bu not kilitli, göndermem.", sesle, m); return true }
                    val y = (n.baslik + "\n" + com.bilgin.defter.Metin.paragraflar(n.satirlar).filter { it.metin.isNotBlank() && !(g.liste && it.tamam) }.joinToString("\n") { if (g.liste) "• " + it.metin.trim() else com.bilgin.defter.Metin.paragrafYaz(it) }).trim()
                    if (g.kim.isNotEmpty()) return isYap(Is.Mesaj(g.kim, y, true), m, sesle); return git(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, y), n.baslik.ifBlank { "Paylaş" }), "Nereye gönderileceğini siz seçin.").also { kapat(true) } }
                is com.bilgin.soz.Gunluk.G.RehberEkle -> return git(Intent(Intent.ACTION_INSERT, android.provider.ContactsContract.Contacts.CONTENT_URI).putExtra(android.provider.ContactsContract.Intents.Insert.NAME, g.ad).putExtra(android.provider.ContactsContract.Intents.Insert.PHONE, g.no), "Ad ve numara yazıldı; «Kaydet»e basın.").also { kapat(true) }
                is com.bilgin.soz.Gunluk.G.Cagri -> { val k = (getSystemService(AUDIO_SERVICE) as android.media.AudioManager).mode; val cal = k == android.media.AudioManager.MODE_RINGTONE; val konusuluyor = k == android.media.AudioManager.MODE_IN_CALL || k == android.media.AudioManager.MODE_IN_COMMUNICATION
                    if (g.ac && cal || !g.ac && konusuluyor) { if (Build.VERSION.SDK_INT >= 31 && performGlobalAction(10)) bitir(if (g.ac) "Açtım." else "Kapattım.", false, m) else bitir("Bu telefonda aramayı ben açıp kapatamıyorum.", false, m) } else if (!g.ac && cal) bitir("Çalan aramayı reddedemem, ekrandan siz reddedin.", false, m) else if (g.ac) return git(Intent(Intent.ACTION_DIAL), "Çalan bir arama yok; telefon uygulamasını açtım.") else bitir("Şu an süren bir arama yok.", false, m) }
                com.bilgin.soz.Gunluk.G.Taksi -> return git(Intent(Intent.ACTION_VIEW, android.net.Uri.parse("geo:0,0?q=taksi")), "Haritada yakındaki taksiler açıldı.")
                com.bilgin.soz.Gunluk.G.Karekod -> return git(Intent(android.provider.MediaStore.INTENT_ACTION_STILL_IMAGE_CAMERA), "Kamera açıldı. Karekoda tutun, çıkan bağlantıya dokunun.")
                com.bilgin.soz.Gunluk.G.AlarmSesi -> return git(Kisayol.niyet(c, "alarm_ses"), "Alarm sesini buradan seçin.").also { kapat(true) }
                is com.bilgin.soz.Gunluk.G.SesliMesaj -> zincirYap(listOf(com.bilgin.soz.Zincir.Adim.Sohbet(g.kim)), m, sesle)
                is com.bilgin.soz.Gunluk.G.ListeBosalt -> { val n = if (g.ad.isEmpty()) sonListe() else defter.bul(g.ad + " listesi").ifEmpty { defter.bul(g.ad) }.firstOrNull(); if (n == null) bitir(if (g.ad.isEmpty()) "Daha bir listeniz yok." else "«${g.ad}» adında bir liste bulamadım.", sesle, m) else { val p = com.bilgin.defter.Metin.paragraflar(n.satirlar); val kalan = if (g.alinan) p.filter { !it.tamam } else emptyList(); val say = p.count { it.metin.isNotBlank() } - kalan.count { it.metin.isNotBlank() }
                    if (say == 0) bitir("«${n.baslik}» içinde silinecek satır yok.", sesle, m) else onayla("«${n.baslik}» içinden ${if (g.alinan) "aldığınız " else ""}$say satır silinsin mi?", "Evet, sil", "Silmedim.", m, sesle) { defter.kaydet(n.k, n.baslik, kalan); bitir("$say satır silindi.", sesle, m); notDugme(n.k) { defter.kaydet(n.k, n.baslik, p) } } } }
                com.bilgin.soz.Gunluk.G.Surum -> return git(Intent(c, AyarActivity::class.java).putExtra("guncelle", true), "Kurulu sürüm: ${Guncelleyici.surumum(c)}. Yenisi varsa açılan sayfada yazar.")
                com.bilgin.soz.Gunluk.G.Tablolar -> { evAc("tablolar"); kapat() }
                com.bilgin.soz.Gunluk.G.Internet -> bitir(if (SesModeli.internetVar(c)) "İnternet var." else "İnternet yok. Not, hatırlatma ve konuşarak yazma internetsiz de çalışır.", sesle, m)
                com.bilgin.soz.Gunluk.G.Konum -> return git(Intent(Intent.ACTION_VIEW, android.net.Uri.parse("geo:0,0?z=17")), "Harita açıldı; mavi nokta sizin yeriniz.")
                com.bilgin.soz.Gunluk.G.Buradayim -> bitir("Buradayım, sizi duyuyorum.", sesle, m)
                is com.bilgin.soz.Gunluk.G.Kronometre -> { val z = System.currentTimeMillis(); val b = a.kronometre; fun sure(): String { val t = (z - b) / 1000; return listOf(t / 3600 to "saat", t / 60 % 60 to "dakika", t % 60 to "saniye").filter { it.first > 0 }.joinToString(" ") { "${it.first} ${it.second}" }.ifEmpty { "0 saniye" } }
                    if (g.ne == "basla") { a.kronometre = z; bitir("Kronometre başladı. «Kronometreyi durdur» deyince söylerim.", sesle, m) } else if (b == 0L) bitir("Çalışan kronometre yok.", sesle, m) else { val s = sure(); if (g.ne == "dur") a.kronometre = 0; bitir(if (g.ne == "dur") "Durdu: $s." else "$s oldu.", sesle, m) } }
                is com.bilgin.soz.Gunluk.G.Adres -> { val once = a.adres(g.yer); a.adresYaz(g.yer, g.adres); bitir("Tamam, ${if (g.yer == "ev") "ev" else "iş yeri"} adresiniz: ${g.adres}. Yalnız bu telefonda durur.", sesle, m); geriAl { a.adresYaz(g.yer, once) } }
                is com.bilgin.soz.Gunluk.G.Yol -> { val d = a.adres(g.yer); if (d.isEmpty()) { val y = if (g.yer == "ev") "Evimin" else "İş yerimin"; bitir("Adresi bilmiyorum. «$y adresi …» deyin, aklımda tutayım.", sesle, m) } else { val u = "https://www.google.com/maps/dir/?api=1&destination=" + android.net.Uri.encode(d); bitir(adresAc(com.bilgin.soz.Zincir.Adim.Adres("", listOf("com.google.android.apps.maps"), u, "Yol haritada açıldı; süresi orada yazıyor.")) ?: "Harita açılamadı.", sesle, m) } }
                is com.bilgin.soz.Gunluk.G.MuzikKapat -> { val am = getSystemService(ALARM_SERVICE) as android.app.AlarmManager; uyku?.let { am.cancel(it) }; val f = android.app.AlarmManager.OnAlarmListener { uyku = null; TelefonIsi(c).medya("dur") }; uyku = f; val z = android.os.SystemClock.elapsedRealtime() + g.dk * 60000L; try { am.setExact(android.app.AlarmManager.ELAPSED_REALTIME_WAKEUP, z, "egemen:uyku", f, ana) } catch (_: SecurityException) { am.set(android.app.AlarmManager.ELAPSED_REALTIME_WAKEUP, z, "egemen:uyku", f, ana) }; bitir("${g.dk} dakika sonra müziği durduracağım.", sesle, m); geriAl { am.cancel(f); uyku = null } }
                is com.bilgin.soz.Gunluk.G.Sans -> { val n = (g.a..g.b).random(); bitir(when (g.ne) { "zar" -> "Zar: $n."; "yazi" -> if (n == 0) "Yazı." else "Tura."; else -> "$n." }, sesle, m) }
                is com.bilgin.soz.Gunluk.G.Sayfa -> return git(Intent(g.eylem), "${g.ad} ayarı açıldı; bunu ben değiştiremiyorum, düğmesine siz dokunun.")
                is com.bilgin.soz.Gunluk.G.Cevap -> bitir(g.soz, sesle, m)
            }
            return true }
        private val AKLIM = "Aklımdakiler"; private var sonCevap = ""
        private fun aklim() = defter.liste().firstOrNull { it.baslik == AKLIM }
        private fun aklimdakiler() = aklim()?.let { com.bilgin.defter.Metin.paragraflar(it.satirlar).map { p -> p.metin.trim() }.filter { p -> p.isNotEmpty() } } ?: emptyList()
        private fun aklimSoz(s: String): String { val x = s.substringBeforeLast(" · "); val b = com.bilgin.soz.An.simdi(); val z = (if (" · " in s) s.substringAfterLast(" · ") else "").replace(com.bilgin.soz.Isler.uzunGun(b.gun), "bugün").replace(com.bilgin.soz.Isler.uzunGun(b.gun - 1), "dün"); return "«$x»" + if (z.isEmpty()) " demiştiniz." else " demiştiniz ($z)." }
        // ---- 1.0.37: «şunu araştır»
        /** 1.0.45: «ara», «bak», «araştır» deyince sonuçlar kullanıcının tarayıcısında açılır. */
        private fun tarayicidaAra(ne: String, m: String, sesle: Boolean, on: String = ""): Boolean { if (!a.araTarayici || !SesModeli.internetVar(this@EkranServisi)) return false; val c = araAc(Komut.Ara("ara", ne)) ?: return false; durD.visibility = View.GONE; bitir(on + c, sesle, m); return true }
        private var arastiriyor = false
        private fun arastir(ne: String, d: AtomicBoolean, m: String, sesle: Boolean) { val b = com.bilgin.soz.ZamanSoz.buyut(ne)
            if (!SesModeli.internetVar(this@EkranServisi)) { bitir("İnternet yok, araştıramıyorum.", sesle, m); altDugme("İnternet gelince araştır") { Kuyruk.arastir(this@EkranServisi, ne); durumY.text = "İnternet gelince araştırıp notlarınıza yazacağım." }; return }
            durumY.text = "Araştırıyorum…"; mesgul = true; arastiriyor = true; Bilgi.arastir(ne) { l -> if (!d.get() && panel === this) { if ((l?.size ?: 0) >= 3) arastirGoster(ne, b, l!!, m, sesle) else ekrandanOku(ne, d) { k -> val h = (l ?: emptyList()) + k
                if (h.isEmpty()) bitir("«$b» için uygun bir bilgi çıkaramadım. Google sayfası açık, oradan bakabilirsiniz.", sesle, m) else arastirGoster(ne, b, h.filter { !it.ek }.take(6) + h.filter { it.ek }, m, sesle) } } } }
        private fun arastirGoster(ne: String, b: String, l0: List<Bilgi.Bulgu>, m: String, sesle: Boolean) { val l = l0.filter { !it.ek }; val g = "$b:\n" + l.joinToString("\n") { "• ${it.yazi}" } + "\nKaynak: " + l.map { it.kaynak }.distinct().joinToString(", "); val (nb, ny) = Kuyruk.arastirmaNotu(ne, l)
            fun dugmeler(kisa: String) { val y = if (kisa.isEmpty()) ny else kisa + "\n\n" + ny; altDugme("Tarayıcımda ara") { araAc(Komut.Ara("ara", ne)); kapat() }; altDugme("Nota kaydet") { notaYaz(nb, y) }; altDugme("A4 çıktı") { a4(nb, y) }; for (x in l.distinctBy { it.adres }.take(3)) altDugme("Aç: ${x.kaynak}") { adresAc(com.bilgin.soz.Zincir.Adim.Adres("", emptyList(), x.adres, "")); kapat() } }
            bitir(g, sesle, m); dugmeler("") }
        /** Google'ın sonuç sayfası telefonun kendi tarayıcısında açılır, ekranda yazanlardan sorulana uyan cümleler alınır. Ayrı bir istek gitmez. */
        private fun ekrandanOku(ne: String, d: AtomicBoolean, son: (List<Bilgi.Bulgu>) -> Unit) { val u = "https://www.google.com/search?q=" + android.net.Uri.encode(ne) + "&hl=tr"; if (adresAc(com.bilgin.soz.Zincir.Adim.Adres("", emptyList(), u, "")) == null) { son(emptyList()); return }
            val l = LinkedHashSet<String>(); val t0 = android.os.SystemClock.uptimeMillis(); var kay_ = 0
            fun bak() { if (d.get() || panel !== this) return; val e = EkranOku(this@EkranServisi); if (com.bilgin.soz.Fiyat.engelMi(e.yazi)) { son(emptyList()); return }; val y = sayfaDal()?.let { com.bilgin.soz.Ozetle.bloklar(it) } ?: emptyList(); val g = android.os.SystemClock.uptimeMillis() - t0
                if (y.size < 3 && g < (if (y.isEmpty()) 20_000 else 12_000) && kay_ == 0) { ana.postDelayed({ bak() }, 600); return }; l.addAll(y)
                if (kay_ < 4 && g < 22_000) { kay_++; if (e.kaydirilan.maxByOrNull { it.second }?.first?.performAction(AccessibilityNodeInfo.ACTION_SCROLL_FORWARD) == true) { ana.postDelayed({ bak() }, 800); return } }
                val sc = com.bilgin.soz.Ozetle.sec(l.toList(), ne, 4, true); val s = sc.map { Bilgi.Bulgu(it, "Google sonuçları", u) }; if (s.isNotEmpty()) son(s) else resimden(ne, d) { r -> son(r.map { Bilgi.Bulgu(it, "Google sonuçları", u) }) } }
            ana.postDelayed({ bak() }, 2000) }
        /** Tarayıcı sayfanın yazısını Android'e vermediyse (ara sıra oluyor) ekranın resmindeki yazı telefonda okunur. */
        private fun resimden(ne: String, d: AtomicBoolean, son: (List<String>) -> Unit) { resimAl { b, _ -> if (b == null || d.get()) { son(emptyList()); return@resimAl }; val c = TextRecognition.getClient(TextRecognizerOptions.DEFAULT_OPTIONS)
            c.process(InputImage.fromBitmap(b, 0)).addOnCompleteListener { r -> c.close(); val l = if (r.isSuccessful) r.result!!.textBlocks.map { it.text.replace("\n", " ") } else emptyList(); iz("resimden blok=${l.size}"); if (panel === this) son(com.bilgin.soz.Ozetle.sec(l, ne, 4, true)) } } }
        /** Önce nota yazılır, sonra o notun çıktı sayfası açılır. */
        private fun a4(b: String, y: String) { val n = defter.yeni(b, y.lines().map { com.bilgin.defter.Metin.paragrafOku(it) }); evAc("cikti", n.k); kapat() }
        private fun altDugme(ad0: String, f: () -> Unit) { val l = ad0.split("\n"); val s = cz.dugme(l[0]) {}
            if (l.size > 1) { s.gravity = Gravity.START or Gravity.CENTER_VERTICAL; s.typeface = android.graphics.Typeface.DEFAULT; s.contentDescription = ad0; s.text = android.text.SpannableStringBuilder(ad0).apply { setSpan(android.text.style.StyleSpan(android.graphics.Typeface.BOLD), 0, l[0].length, 0); if (l.size > 2) setSpan(android.text.style.ForegroundColorSpan(R_.SOLUK), ad0.lastIndexOf('\n'), ad0.length, 0) } }
            s.setOnClickListener { akis.removeView(s); f() }; akis.addView(s, LinearLayout.LayoutParams(-2, -2).apply { topMargin = cz.dp(4) }); kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        private fun notaYaz(baslik: String, yazi: String, adres: String = "") { val n = defter.yeni(baslik, yazi.lines().map { com.bilgin.defter.Metin.paragrafOku(it) }, if (adres.isEmpty()) "" else "Kaynak", adres); durumY.text = "Nota kaydettim."; notDugme(n.k) { defter.sil(n.k) } }
        private fun netGelince(haber: Boolean, soz: String) = altDugme("İnternet gelince bak") { Kuyruk.ekle(this@EkranServisi, haber, soz); durumY.text = "İnternet gelince bakıp notlarınıza yazacağım." }
        /** Haber başlıkları: dokununca haberin kendi sayfası açılır. */
        private fun haberGoster(konu: String, l: List<Bilgi.Haber>, m: String, sesle: Boolean) { val b = Kuyruk.haberBasligi(konu); val acik = a.haberTarayici && Tarayici.paket(this@EkranServisi) != null && haberSayfasi(konu) != null; bitir(b + ":" + if (sesle && a.sesli) " " + l.take(3).joinToString(" ") { it.baslik.trimEnd('.') + "." } else "", sesle, m)
            for (h in l) altDugme(h.baslik + "\n" + (if (h.ozet.isEmpty() || com.bilgin.soz.Ozetle.benzer(h.ozet, h.baslik) && h.ozet.length < h.baslik.length + 20) "" else h.ozet + "\n") + listOf(h.kaynak, Bilgi.once(h.an)).filter { it.isNotEmpty() }.joinToString(" · ")) { adresAc(com.bilgin.soz.Zincir.Adim.Adres("", emptyList(), h.adres, "")); kapat() }
            if (!acik) altDugme("Haberleri ${Tarayici.ad(this@EkranServisi)} uygulamasında aç") { haberSayfasi(konu); kapat() }; if (a.tarayici.isEmpty() && Tarayici.hepsi(this@EkranServisi).size > 1) altDugme("Tarayıcımı seç") { tarayiciSec(m, false) }
            altDugme("Başlıkları nota kaydet") { Kuyruk.haberNotu(konu, l).let { notaYaz(it.first, it.second) } }; altDugme("A4 çıktı") { Kuyruk.haberNotu(konu, l).let { a4(it.first, it.second) } } }
        private fun haberSayfasi(konu: String) = araAc(Komut.Ara("ara", com.bilgin.soz.AramaYeri.haberAranan(konu)))
        private fun aramaAdresi(y: com.bilgin.soz.AramaYeri.Yer, ne: String) = y.adres.replace("%s", android.net.Uri.encode(ne))
        private fun aramaYeriSec(m: String, sesle: Boolean) = secTir("Aramaları nerede yapayım?", com.bilgin.soz.AramaYeri.HEPSI.map { y -> y.ad to { a.aramaYeri = y.kod; bitir("Tamam. Artık ${y.de} arayacağım.", sesle, m) } }, "Değiştirmedim.", m, sesle)
        /** «Haberleri ara», «Yandex'te kek tarifi ara», «Firefox'ta kek tarifi ara», «arama motorumu Yandex yap». */
        private fun aramaSozu(m: String, sesle: Boolean): Boolean { val t = com.bilgin.soz.Zincir.temizle(m); com.bilgin.soz.AramaYeri.sec(t)?.let { k -> if (k.isEmpty()) aramaYeriSec(m, sesle) else { val y = com.bilgin.soz.AramaYeri.al(k); a.aramaYeri = y.kod; bitir("Tamam. Artık ${y.de} arayacağım.", sesle, m) }; return true }
            if (!a.araTarayici || !SesModeli.internetVar(this@EkranServisi)) return false; val x = com.bilgin.soz.AramaYeri.coz(t) ?: com.bilgin.soz.AramaYeri.haber(t)?.let { com.bilgin.soz.AramaYeri.A("", "", it) } ?: return false
            val y = com.bilgin.soz.AramaYeri.al(x.motor.ifEmpty { a.aramaYeri }); val u = android.net.Uri.parse(aramaAdresi(y, x.aranan)); val b = if (x.tarayici.isEmpty()) null else com.bilgin.soz.TarayiciSoz.bul(x.tarayici, Tarayici.hepsi(this@EkranServisi)); if (x.tarayici.isNotEmpty() && b == null) { bitir("Telefonunuzda «${x.tarayici}» tarayıcısı yok.", sesle, m); return true }
            val oldu = if (b != null) try { startActivity(Intent(Intent.ACTION_VIEW, u).setPackage(b.second).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); true } catch (_: Exception) { false } else Tarayici.ac(this@EkranServisi, u); if (!oldu) return false; bitir("${y.de} «${x.aranan}» arandı" + (if (b != null) ", ${b.first} açıldı." else "."), sesle, m); return true }
        /** «Tarayıcımı seç», «tarayıcım Firefox olsun», «haberleri tarayıcımda aç», «haberleri Firefox'ta aç». */
        private fun tarayiciSec(m: String, sesle: Boolean) { val l = Tarayici.hepsi(this@EkranServisi); if (l.isEmpty()) { bitir("Telefonunuzda tarayıcı bulamadım.", sesle, m); return }; secTir("Sayfaları hangi tarayıcıda açayım?", l.map { (ad, p) -> ad to { a.tarayici = p; bitir("Tamam. İnternet sayfalarını artık $ad uygulamasında açacağım.", sesle, m) } }, "Değiştirmedim.", m, sesle) }
        private fun tarayiciSozu(m: String, sesle: Boolean): Boolean { val s = com.bilgin.soz.TarayiciSoz.coz(m) ?: return false; val l = Tarayici.hepsi(this@EkranServisi); val b = if (s.ad.isEmpty()) null else com.bilgin.soz.TarayiciSoz.bul(s.ad, l) ?: return if (s.sec) { tarayiciSec(m, sesle); true } else false
            if (s.sec) { if (b == null) tarayiciSec(m, sesle) else { a.tarayici = b.second; bitir("Tamam. İnternet sayfalarını artık ${b.first} uygulamasında açacağım.", sesle, m) }; return true }
            if (b != null) { val u = aramaAdresi(com.bilgin.soz.AramaYeri.al(a.aramaYeri), com.bilgin.soz.AramaYeri.haberAranan(s.konu)); try { startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse(u)).setPackage(b.second).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } catch (_: Exception) { return false }; bitir("Haberler ${b.first} uygulamasında açıldı.", sesle, m) } else bitir(haberSayfasi(s.konu) ?: "Haber sayfası açılamadı.", sesle, m)
            return true }
        /** Tablo adı söylendiği gibi aranır: tam uyan, yoksa bütün sözleri geçen tek tablo. */
        private fun tabloBul(ad: String): com.bilgin.defter.Defter.Tablo? { val s = com.bilgin.defter.Metin.sade(ad).trim(); val l = defter.tablolar(); val w = s.split(" ").filter { it.length > 1 }; val y = { t: com.bilgin.defter.Defter.Tablo -> com.bilgin.defter.Metin.sade(t.ad).replace(Regex("\\s*tablosu$"), "").trim() }
            return l.firstOrNull { y(it) == s } ?: l.filter { t -> val p = y(t).split(" "); w.isNotEmpty() && w.all { x -> p.any { it == x || x.length >= 4 && it.startsWith(x) || it.length >= 4 && x.startsWith(it) } } }.let { if (it.size == 1) it[0] else null } ?: if (MASRAF.matches(s)) l.firstOrNull { MASRAF.matches(y(it)) } else null }
        private val MASRAF = Regex("(?:masraf|gider|harcama)(?:lar|ler)?(?:im|imiz)?")      // hepsi aynı deftere işaret eder
        private fun tabloyaEkle(x: com.bilgin.soz.Zincir.Adim.TabloSatir, m: String, sesle: Boolean) { val kayit = (if (MASRAF.matches(com.bilgin.defter.Metin.sade(x.ad).trim())) com.bilgin.soz.Anla.kayitlar(x.kayit) else listOf(com.bilgin.soz.Anla.kayitDuz(x.kayit))).map { com.bilgin.tablo.SatirKoy.coz(it) ?: return bitir("Ne ekleyeceğimi anlayamadım.", sesle, m) }
            fun koy(k: String, ad: String) { val (_, eski) = defter.tabloAl(k) ?: return bitir("Tablo açılamadı.", sesle, m); try { val kt = com.bilgin.tablo.Kitap.coz(eski); val gun = Math.floor(com.bilgin.tablo.Gun.simdi()); val ne = kayit.joinToString("; ") { com.bilgin.tablo.SatirKoy.ekle(kt, it, gun) }; defter.tabloYaz(k, ad, kt.json(), TabloEkrani.ozetle(kt), TabloEkrani.icerik(kt)); bitir("«$ad» tablosuna ekledim: $ne.", sesle, m)
                geriAl { val z = com.bilgin.tablo.Kitap.coz(eski); defter.tabloYaz(k, ad, eski, TabloEkrani.ozetle(z), TabloEkrani.icerik(z)) }; altDugme("Tabloyu aç") { evAc("tablo", k); kapat() } } catch (_: Exception) { bitir("Bu tabloya ekleyemedim; tabloyu açıp siz yazın.", sesle, m) } }
            val t = tabloBul(x.ad); if (t != null) koy(t.k, t.ad) else onayla("«${x.ad}» adında bir tablo yok. Yeni tablo açıp ekleyeyim mi?", "Evet, aç", "Eklemedim.", m, sesle) { val ad = com.bilgin.soz.ZamanSoz.buyut(x.ad); koy(defter.tabloYaz(null, ad, com.bilgin.tablo.Kitap().json(), "", ""), ad) } }
        /** «Kardeşim» rehberde yoksa kim olduğu bir kez sorulur, sonra söylenen iş yapılır. */
        private fun yakinSor(kim: String, m: String, sesle: Boolean): Boolean { val y = com.bilgin.soz.Yakin.bul(kim) ?: return false; yakinBekle = y to m; sorSoz(com.bilgin.soz.Yakin.soru(y), m, sesle); return true }
        /** WhatsApp sohbeti: kişi rehberden bulunur; birden çok kişi uyarsa sorulur. */
        private fun sohbetAc(kim: String, d: AtomicBoolean, m: String, sesle: Boolean, son: (String?) -> Unit) {
            if (checkSelfPermission(Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) { bitir("Kişiyi bulmak için rehbere bakma izni gerekiyor. Açılan sayfada izin verip yeniden söyleyin.", false, m); startActivity(Intent(this@EkranServisi, AyarActivity::class.java).putExtra("rehber", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return }
            val l = Komut.kisiBul(kim, rehber()); val ti = TelefonIsi(this@EkranServisi)
            if (l.isEmpty() && yakinSor(kim, m, sesle)) return
            if (l.isEmpty()) { val c = uygulamaAc("WhatsApp"); if (c == null) { son("WhatsApp açılamadı."); return }; ana.postDelayed({ kutuyaYaz(kim, d, 0, ara = true) { y -> son(if (y == null) "$c Rehberde «$kim» yok; oradan siz seçin." else "Rehberde «$kim» yok; WhatsApp'ta arattım.") } }, 1200); return }
            if (l.size == 1) son(ti.sohbet(l[0].second, l[0].first)) else secTir("Hangisi?", l.take(5).map { (ad, no) -> "$ad · $no" to { bitir(ti.sohbet(no, ad), false, m) } }, "Açmadım.", m, sesle)
        }
        /** Öndeki uygulamanın yazı kutusuna yazar: odaktaki kutu, yoksa en alttaki; kutu yoksa «Mesaj», «Ara» gibi bir yere dokunup yeniden bakar. Var olan yazı silinmez, sonuna eklenir. */
        private fun kutuyaYaz(metin: String, d: AtomicBoolean, kez: Int, dokundu: Boolean = false, ara: Boolean = false, son: (String?) -> Unit) {
            if (d.get() || panel !== this) return; val e = EkranOku(this@EkranServisi); if (Komut.yasak(e.paket)) { son(null); return }
            val o = e.ogeler.filter { it.yaz && !it.sifre }.let { l -> l.firstOrNull { it.dugum.isFocused } ?: l.maxByOrNull { it.yer.bottom } }
            if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenYaz", "kez=$kez paket=${e.paket} oge=${e.ogeler.size} kutu=${e.ogeler.count { it.yaz }} odak=${o?.dugum?.isFocused} sinif=${o?.dugum?.className} yer=${o?.yer?.toShortString()} ara=$ara")
            if (o != null) { val v = KutuYazi.oku(o.dugum); val y = if (v.isBlank() || ara) metin else v.trimEnd() + " " + metin
                if (uygula(JSONObject().put("eylem", "yaz").put("metin", y), o, e)) { val t0 = android.os.SystemClock.uptimeMillis(); fun yazBakildi() { if (!d.get() && panel === this) { o.dugum.refresh(); val g = KutuYazi.ham(o.dugum); val oldu = Komut.sade(metin).take(40) in Komut.sade(g); if (!oldu && android.os.SystemClock.uptimeMillis() - t0 < 450) { ana.postDelayed({ yazBakildi() }, 70); return }; if (oldu) { if (ara && Build.VERSION.SDK_INT >= 30) o.dugum.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id); if (!ara) kutudanCekil(o.dugum); son(y) } else if (!dokundu) kutuyaDokun(o, e, metin, d, kez, ara, son) else if (kez < 8) kutuyaYaz(metin, d, 8, true, ara, son) else son(null) } }; ana.postDelayed({ yazBakildi() }, if (ara) 450 else 70); return }
                // Google uygulamalarının arama çubuğu yazı kutusu gibi görünür ama yazı almaz: dokununca asıl kutu açılır.
                if (!dokundu) { kutuyaDokun(o, e, metin, d, kez, ara, son); return } }
            if (kez >= 8) { son(null); return }
            if (o == null && ara && kez in listOf(2, 4, 6) && ortuKapat(e, kez == 6) { ana.postDelayed({ kutuyaYaz(metin, d, if (it) 1 else 7, dokundu, true, son) }, if (it) 900 else 100) }) return
            if (o == null && kez >= 3 && !dokundu) { val b = e.ogeler.filter { it.tikla && !it.sifre && it.yazi.length <= 45 && !Komut.riskli(it.yazi, e.paket) }.let { l -> val en = { r: Regex -> l.filter { r.containsMatchIn(Komut.duz(it.yazi)) }.maxByOrNull { it.yer.bottom } }; val sohbet = SOHBETCI.containsMatchIn(e.paket); if (ara) en(ARA_YERI) else if (sohbet) en(YAZMA_YERI) ?: en(KUTU_YERI) else en(YAZMA_YERI) ?: en(ARA_YERI) }      // mesajlaşma uygulaması değilse mesaj simgesine basılmaz
                if (b != null) { uygula(JSONObject().put("eylem", "tikla"), b, e); ana.postDelayed({ kutuyaYaz(metin, d, kez + 1, true, ara, son) }, 900); return } }
            ana.postDelayed({ kutuyaYaz(metin, d, kez + 1, dokundu, ara, son) }, 500)
        }
        /** Açılan sayfaya bakar: öndeki reklamı kapatır, istenen gelene kadar bekler; gelmezse «oldu» demez, ne gördüğünü söyler. */
        private fun gozle(aranan: String, acildi: String, eski: String, d: AtomicBoolean, son: (String) -> Unit) { durumY.text = "Ekrana bakıyorum…"; val t0 = android.os.SystemClock.uptimeMillis(); var kere = 0
            fun bak() { if (d.get() || panel !== this) return; val e = EkranOku(this@EkranServisi); val g = android.os.SystemClock.uptimeMillis() - t0; if (Komut.yasak(e.paket)) { son(acildi); return }
                val y = e.yazi.lines().filter { it != e.adres && "https://$it" != e.adres }.joinToString("\n"); val r = com.bilgin.soz.Goz.bak(y, aranan); val degisti = izi(e) != eski
                if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenGoz", "$g ms paket=${e.paket} $r degisti=$degisti")
                if (degisti && g > 700 && ortuKapat(e, false) { ana.postDelayed({ bak() }, 800) }) return
                if (degisti && r == com.bilgin.soz.Goz.Durum.GELDI && ++kere >= 2) { son(acildi); return }; if (g > 9000) { son(com.bilgin.soz.Goz.soz(acildi, r, y)); if (r != com.bilgin.soz.Goz.Durum.GELDI) kapatmayiOgren(ogSoz); return }; ana.postDelayed({ bak() }, 400) }
            ana.postDelayed({ bak() }, 500) }
        /** Öne gelen reklam ya da «bildirimleri aç» sayfasını kapatır. Düğmeyi tanımazsa geri tuşunu dener; beyne sorulmaz, denemede «Kuponu kap» gibi yanlış düğme seçti. [sonra]: kapatmaya basıldı mı. Dönen false ise hiçbir şey yapılmadı. */
        private var ortuSay = 0
        private fun ortuKapat(e: EkranOku, sor: Boolean, sonra: (Boolean) -> Unit): Boolean { if (ortuSay >= 3 || Komut.yasak(e.paket)) return false; val l = e.ogeler.filter { it.tikla && !it.sifre && !it.yaz }; val m = resources.displayMetrics
            val i = com.bilgin.soz.Ortu.bul(l.map { com.bilgin.soz.Ortu.D(it.yazi, it.dugum.viewIdResourceName ?: "", it.yer.left, it.yer.top, it.yer.right, it.yer.bottom) }, m.widthPixels, m.heightPixels)
            val (ol, bo) = ogeler(e); val og = if (i >= 0) -1 else Ogrenme.kapatici(this@EkranServisi).bul(e.paket, bo)
            if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenOrtu", "secilen=$i ogrenilen=$og ${l.map { it.yazi.take(20) }}")
            fun bas(o: EkranOku.Oge) { ortuSay++; durumY.text = "Öndeki sayfayı kapatıyorum…"; uygula(JSONObject().put("eylem", "tikla"), o, e); sonra(true) }
            if (i >= 0) { bas(l[i]); return true }
            if (og >= 0) { val iz = izi(e); val say = e.ogeler.count { it.tikla }; bas(ol[og]); ana.postDelayed({ val iyi = izi(EkranOku(this@EkranServisi)) != iz; Ogrenme.kapatici(this@EkranServisi).oldu(e.paket, bo[og], say, iyi); Ogrenme.kapaticiYaz(this@EkranServisi) }, 900); return true }
            if (!sor || !com.bilgin.soz.Ortu.araSayfa(l.map { com.bilgin.soz.Ortu.D(it.yazi, "", 0, 0, 0, 0) })) return false
            // düğmesi tanınmayan ara sayfa: geri tuşu; uygulamadan çıkıldıysa yeniden açılır
            ortuSay = 3; performGlobalAction(GLOBAL_ACTION_BACK); ana.postDelayed({ if (panel === this) { val y = EkranOku(this@EkranServisi).paket; if (y != e.paket) try { packageManager.getLaunchIntentForPackage(e.paket)?.let { startActivity(it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) } } catch (_: Exception) {}; sonra(true) } }, 700); return true }
        private fun kutuyaDokun(o: EkranOku.Oge, e: EkranOku, metin: String, d: AtomicBoolean, kez: Int, ara: Boolean, son: (String?) -> Unit) { uygula(JSONObject().put("eylem", "tikla"), o, e); ana.postDelayed({ kutuyaYaz(metin, d, minOf(kez + 1, 5), true, ara, son) }, 900) }
        private val NOT_BUNU = Regex("^(?:bunu|sunu|burayi|bu yaziyi|secileni|sectigimi|bana|bir)?\\s*(?:bir\\s*)?(?:not al|not et|nota ekle|nota yaz|notlarima ekle|notlara ekle)(?:ir misin|sana|er misin|iver)?$")
        private val ARA_YERI = Regex("(^|\\b)(ara|arama|arayin|search)(\\b|$)"); private val YAZMA_YERI = Regex("\\b(yaz|yazin|sorun|sor|ask|type|write)\\b")
        private val SOHBETCI = Regex("whatsapp|telegram|messag|mms|orca|signal|viber|discord|slack|teams|claude|anthropic|openai|bard|gemini|deepseek|perplexity|copilot|grok|instagram|bip|skype")
        private val KUTU_YERI = Regex("\\b(mesaj|sohbet|yaz|yazin|sor|sorun|ara|arama|message|chat|reply|search|ask|type|write)\\b")
        /** İnsana giden mesajda göndermeden önce hep sorar. Yapay zekâ uygulamasında (kullanıcının kararı, 27.12.2026; ayarı var) düğme kesin biliniyorsa ve kutuda yalnız söylenen yazı varsa sormadan gönderir. Düğme yazıdan biraz sonra çıkabilir; iki saniye beklenir. Bastıktan sonra kutu boşaldı mı bakılır, boşalmadıysa «gönderdim» denmez. */
        private fun gonderSor(d: AtomicBoolean, metin: String, son: (String) -> Unit) { val G = com.bilgin.soz.GonderDugme; val dp = resources.displayMetrics.density; val c = this@EkranServisi; var kez = 0; val t0 = android.os.SystemClock.uptimeMillis()
            fun dd(o: EkranOku.Oge) = com.bilgin.soz.GonderDugme.D(o.yazi, o.dugum.viewIdResourceName ?: "", o.yer.left, o.yer.top, o.yer.right, o.yer.bottom)
            fun kutu(e: EkranOku) = e.ogeler.filter { it.yaz && !it.sifre }.let { l -> l.firstOrNull { it.dugum.isFocused } ?: l.maxByOrNull { it.yer.bottom } }
            fun dolu(k: EkranOku.Oge?): Boolean { k ?: return false; return k.dugum.refresh() && KutuYazi.oku(k.dugum).isNotBlank() }
            fun bak() { if (d.get() || panel !== this) return; val e = EkranOku(c); if (Komut.yasak(e.paket)) { son("Banka ve ayar sayfalarında düğmeye basmam, siz basın."); return }; val k = kutu(e); val l = e.ogeler.filter { it.tikla && !it.yaz && !it.sifre }; val og = Ogrenme.gonder(c, e.paket); val r = G.bul(l.map { dd(it) }, k?.let { dd(it) }, dp, boy().first, og)
                if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenGonder", "kez=$kez paket=${e.paket} i=${r.i} emin=${r.emin} ogrenilen=${og != null} oge=${e.ogeler.size} kutu=${k?.yer?.toShortString()} p.y=${p.y} ${l.takeLast(8).map { it.yazi.take(16) + it.yer.toShortString() }}")
                // adında «gönder» yazan düğmeye beklemeden güvenilir; yeriyle bulunan düğme yazıdan sonra değişebilir, biraz beklenir
                val g = android.os.SystemClock.uptimeMillis() - t0; kez++; val hazir = r.i >= 0 && l[r.i].dugum.isEnabled && (k == null || dolu(k)) && (r.emin && og == null || r.emin && g >= 450 || g >= 1000); if (!hazir && g < 2400) { ana.postDelayed({ bak() }, 120); return }
                if (r.i < 0) { son("Gönder düğmesini bulamadım. Siz basın; yerini öğreneyim."); if (k != null) birDokunus(40) { _, x -> val z = l.firstOrNull { it.yer.exactCenterX().let { q -> Math.abs(q / boy().first - x.x) < .02f } && Math.abs(it.yer.exactCenterY() / boy().second - x.y) < .02f }; val kd = dd(k); val y = z?.let { dd(it) } ?: com.bilgin.soz.GonderDugme.D(x.yazi, x.kimlik, (x.x * boy().first).toInt(), (x.y * boy().second).toInt(), (x.x * boy().first).toInt(), (x.y * boy().second).toInt()); ana.postDelayed({ if (!dolu(k)) G.ogren(e.paket, y, kd, dp)?.let { q -> Ogrenme.gonderKoy(c, q, e.paket); cipGoster("Gönder düğmesinin yerini öğrendim.", null, 5000) {} } }, 1300) }; return }
                val b = l[r.i]; iz("SURE soruldu"); val git: () -> Unit = { iz("SURE onay"); if (!uygula(JSONObject().put("eylem", "tikla"), b, e)) son("Gönder düğmesine basamadım, siz basın.") else { val eski = k?.let { KutuYazi.oku(it.dugum) } ?: metin; val tb = android.os.SystemClock.uptimeMillis(); fun gittiMi() { if (panel === this && !d.get()) { val yeni = kutu(EkranOku(c)); val v = yeni?.let { KutuYazi.oku(it.dugum) } ?: ""; val gb = android.os.SystemClock.uptimeMillis() - tb; if (gb < 1500 && (k == null && gb < 1000 || k != null && (v == eski || yeni == null && gb < 700))) { ana.postDelayed({ gittiMi() }, 110); return }; if (k != null && v.isNotBlank() && v == eski) { if (og != null) Ogrenme.gonderKoy(c, null, e.paket); son("Bastım ama yazı kutuda duruyor; siz basın.") } else { iz("SURE gonderildi"); if (!r.emin && k != null) G.ogren(e.paket, dd(b), dd(k), dp)?.let { q -> Ogrenme.gonderKoy(c, q, e.paket) }; son("Gönderdim.") } } }; ana.postDelayed({ gittiMi() }, 120) } }
                val yalniz = k != null && Komut.sade(KutuYazi.oku(k.dugum)) == Komut.sade(metin)      // kutuda eskiden kalmış yazı varsa sorulur
                if (a.yzSormadan && r.emin && yalniz && com.bilgin.soz.GonderDugme.yapayMi(e.paket)) git() else onaySor(if (r.emin) "Göndereyim mi?" else "Yazıldı. Kutunun sağındaki düğme gönder gibi duruyor. Basayım mı?", git, { son("Göndermedim.") }, "Göndermedim.") }
            ana.postDelayed({ bak() }, 130) }
        private fun sorSoz(c: String, m: String, sesle: Boolean) { mesgul = false; durD.visibility = View.GONE; durumY.text = if (kucuk) "" else c; balon(c, false); gecmis.add(JSONObject().put("role", "user").put("content", m)); gecmis.add(JSONObject().put("role", "assistant").put("content", c)); val yine = { if (sesle && panel === this && dinle == null) dinleBasla(8) }; if (a.sesli && sesle) okuyucu?.oku(c) { yine() } else yine() }
        /** Anladığını geri okur, «evet» sözü ya da dokunuş bekler. */
        private fun onayla(soz: String, evetYazi: String, hayirSoz: String, m: String, sesle: Boolean, evet: () -> Unit) {
            var k: LinearLayout? = null; bekleyenHayir = hayirSoz; val yap = { bekleyen = null; onayKutu = null; k?.let { akis.removeView(it) }; dinlemeyiBirak(); evet() }; bekleyen = yap
            sorSoz(soz, m, sesle); k = cz.satir(cz.dugme(evetYazi, true) { yap() }, cz.dugme("Vazgeç") { dinlemeyiBirak(); bekleyen = null; onayKutu = null; akis.removeView(k); bitir(hayirSoz, false, m) }).apply { setPadding(0, cz.dp(4), 0, cz.dp(4)) }
            onayKutu = k; akis.addView(k); kay.post { kay.fullScroll(View.FOCUS_DOWN) }
        }
        private var sonGeri: Pair<View, Long>? = null; private var sonIs: Pair<Is, Long>? = null
        /** 1.0.43: «geri al» sözü ve az önceki işi sürdüren eksik söz («8 yap», «süt de», «peki yarın?»). */
        private fun devam(m: String, sesle: Boolean): Boolean { val t = android.os.SystemClock.uptimeMillis()
            if (GERI_AL.matches(com.bilgin.soz.Isler.sade(m))) { val g = sonGeri; sonGeri = null; sonIs = null; if (g != null && t - g.second < 180000 && g.first.isAttachedToWindow) { g.first.performClick(); bitir("Geri aldım.", sesle, m) } else bitir("Az önce yapılmış, geri alınacak bir iş yok.", sesle, m); return true }; sonGeri = null      // yalnız en son yapılan iş geri alınır
            val (i, z) = sonIs ?: return false; if (t - z > com.bilgin.soz.Devam.SURE) { sonIs = null; return false }
            val y = com.bilgin.soz.Devam.coz(i, m, com.bilgin.soz.An.simdi()) ?: return false; if (y is Is.Tasi && Hatirlat.gruplar(this@EkranServisi).none { it.metin == y.aranan }) return false; return isYap(y, m, sesle) }
        private val GERI_AL = Regex("^(?:(?:onu|bunu|sunu|yok|hayir|yanlis|son isi|yaptigini) )*geri al(?:ir misin|sana|iver)?$")
        private fun geriAl(f: () -> Unit) { val s = cz.dugme("Geri al") {}; sonGeri = s to android.os.SystemClock.uptimeMillis(); s.setOnClickListener { akis.removeView(s); f(); durumY.text = "Geri alındı." }; akis.addView(s, LinearLayout.LayoutParams(-2, -2)); kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        // ---- 1.0.33: gündelik sözler
        /** «Listeye ekle»: en son dokunulan liste. */
        private fun sonListe() = defter.liste().filter { n -> n.baslik.isNotBlank() && ("liste" in com.bilgin.defter.Metin.sade(n.baslik) || n.satirlar.any { it.bicim == "todo" }) }.let { l -> l.filter { n -> n.satirlar.any { it.bicim == "todo" } }.maxByOrNull { it.guncelleme } ?: l.maxByOrNull { it.guncelleme } }
        private fun kokleri(s: String) = com.bilgin.defter.Metin.sade(s).split(Regex("[^\\p{L}\\d]+")).filter { it.length > 1 }
        private fun uyar(a: String, b: String): Boolean { var n = 0; while (n < a.length && n < b.length && a[n] == b[n]) n++; return n >= 2 && (n == minOf(a.length, b.length) && Math.abs(a.length - b.length) <= 4 || n >= 4 && n >= maxOf(a.length, b.length) - 3) }
        private fun satirlar() = defter.liste().sortedByDescending { it.guncelleme }.flatMap { n -> com.bilgin.defter.Metin.paragraflar(n.satirlar).filter { it.metin.isNotBlank() }.map { com.bilgin.soz.NottanSoru.Satir(n.k, n.baslik, it.metin.trim()) }.ifEmpty { if (n.baslik.isBlank()) emptyList() else listOf(com.bilgin.soz.NottanSoru.Satir(n.k, n.baslik, n.baslik)) } }
        /** 1.0.52 — «Dolabın contası kaç santimdi»: cevabı kendi notunda duran soru internette aranmaz. [eski]: yalnız «neydi, gelecekti» gibi geçmişi soranlar (hatırlatması varsa o söylenir); değilse söz başka hiçbir işe uymayınca bakılır. */
        private fun nottan(m: String, sesle: Boolean, eski: Boolean): Boolean { if (bekleyen != null || zamanBekle != null || yakinBekle != null || sehirBekle != null || notBekle) return false
            val q = com.bilgin.soz.NottanSoru.coz(m) ?: return false; if (eski && !q.eski) return false; if (eski && (com.bilgin.soz.Gunluk.coz(m) != null || com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi()).let { it != null && it !is Is.Listele })) return false; if (eski) com.bilgin.soz.Isler.neydi(m)?.let { (w, _) -> if (Hatirlat.gruplar(this@EkranServisi).any { com.bilgin.soz.Isler.neydiUyar(w, it.metin) }) return false }
            val l = try { com.bilgin.soz.NottanSoru.bul(q, satirlar()) } catch (_: Exception) { emptyList() }; if (l.isEmpty()) return false
            bitir((if (l.size == 1) "Notunuzda: " else "Notlarınızda:\n") + l.joinToString("\n") { "«${it.metin.take(300)}»" }, sesle, m); for (x in l.distinctBy { it.k }) altDugme(if (l.size == 1) "Notu aç" else x.metin.take(24)) { evAc("not", x.k); kapat() }; return true }
        private fun notSor(ne: String, m: String, sesle: Boolean) { val w = kokleri(ne); class B(val k: String, val ad: String, val s: String)
            val l = defter.liste().flatMap { n -> val bk = kokleri(n.baslik); com.bilgin.defter.Metin.paragraflar(n.satirlar).filter { it.metin.isNotBlank() }.filter { p -> val pk = kokleri(p.metin); w.all { x -> (pk + bk).any { uyar(x, it) } } }.map { B(n.k, n.baslik, it.metin.trim()) }.ifEmpty { if (w.all { x -> bk.any { uyar(x, it) } }) listOf(B(n.k, "", n.baslik)) else emptyList() } }
            if (l.isEmpty() && Anlam.acik(this@EkranServisi)) { mesgul = true; durumY.text = "Notlara bakıyorum…"; Anlam.ara(this@EkranServisi, ne, 3) { r -> if (panel !== this) return@ara; mesgul = false; val b = r.firstOrNull(); val n = b?.let { defter.al(it.k) }; if (b == null || n == null) { bitir("Notlarınızda bununla ilgili bir şey bulamadım.", sesle, m); return@ara }
                bitir("Şu not bununla ilgili olabilir: " + (if (n.baslik.isBlank() || b.yazi.startsWith(n.baslik)) "" else "${n.baslik}. ") + b.yazi.take(300), sesle, m); altDugme("Notu aç") { evAc("not", b.k); kapat() }; for (x in r.drop(1)) defter.al(x.k)?.let { y -> altDugme(y.baslik.ifBlank { x.yazi }.take(30)) { evAc("not", x.k); kapat() } } }; return }
            if (l.isEmpty()) { bitir("Notlarınızda bununla ilgili bir şey bulamadım.", sesle, m); return }; bitir(l.take(3).joinToString("\n") { if (it.ad.isBlank() || it.s.startsWith(it.ad.trimEnd('…'))) it.s.take(300) else "${it.ad}: ${it.s.take(300)}" } + if (l.size > 3) "\n(${l.size - 3} yerde daha geçiyor)" else "", sesle, m)
            if (l.map { it.k }.distinct().size == 1) altDugme("Notu aç") { evAc("not", l[0].k); kapat() } else altDugme("Hepsini göster") { evAc("ara", ne); kapat() } }
        private fun listedenCikar(i: Is.ListeCikar, m: String, sesle: Boolean) { val w = kokleri(i.ne); val aday = if (i.ad.isEmpty()) listOfNotNull(sonListe()) else defter.bul(i.ad + " listesi").ifEmpty { defter.bul(i.ad) }; val n = aday.firstOrNull()
            if (n == null) { bitir(if (i.ad.isEmpty()) "Daha bir listeniz yok." else "«${i.ad}» adında bir liste bulamadım.", sesle, m); return }
            val p = com.bilgin.defter.Metin.paragraflar(n.satirlar); val b = p.indexOfFirst { x -> val k = kokleri(x.metin); k.isNotEmpty() && w.all { a -> k.any { uyar(a, it) } } }; if (w.isEmpty() || b < 0) { bitir("«${n.baslik}» içinde «${i.ne}» yok.", sesle, m); return }
            defter.kaydet(n.k, n.baslik, p.filterIndexed { j, _ -> j != b }); bitir("«${n.baslik}» içinden çıkardım: «${p[b].metin.trim()}».", sesle, m); notDugme(n.k) { defter.kaydet(n.k, n.baslik, p) } }
        /** «Toplantıyı yarına al», «Dişçiyi iptal et»: yalnız o adla kurulu hatırlatma varsa. */
        private fun adla(s: String): Is? { val i = com.bilgin.soz.Onceden.adla(s) ?: return null; val ad = when (i) { is Is.Sil -> i.aranan; is Is.Tasi -> i.aranan; else -> return null }; return if (ad.length > 2 && com.bilgin.soz.Isler.bul(ad, Hatirlat.gruplar(this@EkranServisi), { it.metin }, { com.bilgin.soz.An.ms(it.ms) }, com.bilgin.soz.An.simdi()).isNotEmpty()) i else null }
        private val ALARM_SOZ = trR("(?iu)(?<!\\p{L})alarm")
        /** «Alarmı kapat» denince yalnız alarmlar arasından seçilir; hiç alarm yoksa hatırlatmalara bakılır. */
        private fun alarmlar(m: String): List<HatirlatMantik.Is> { val h = Hatirlat.gruplar(this@EkranServisi); return if (!ALARM_SOZ.containsMatchIn(m) || trR("(?iu)hatırlat").containsMatchIn(m)) h else h.filter { Hatirlat.alarmMi(this@EkranServisi, it.metin) }.ifEmpty { h } }
        private fun tasi(i: Is.Tasi, m: String, sesle: Boolean) { val c = this@EkranServisi; val s = com.bilgin.soz.An.simdi(); val h = alarmlar(m); if (h.isEmpty()) { bitir("Kurulu hatırlatma yok.", sesle, m); return }
            val l = if (i.aranan.isEmpty()) h else com.bilgin.soz.Isler.bul(i.aranan, h, { it.metin }, { com.bilgin.soz.An.ms(it.ms) }, s)
            fun al(x: HatirlatMantik.Is) { val e = com.bilgin.soz.An.ms(x.ms); val on = com.bilgin.soz.Onceden.kaydir(x.metin, e, i.zaman, s); val ym = on?.second ?: x.metin; val y = on?.first ?: com.bilgin.soz.Gundelik.yeniZaman(e, i.zaman, s); if (y == null) return bitir("Hangi zamana alacağımı anlayamadım. «Dişçi hatırlatmasını yarın dokuza al» gibi söyleyin.", sesle, m); if (y <= s) return bitir("O saat geçmiş. Yerine başka bir saat söyleyin.", sesle, m)
                val kod = Hatirlat.kod(c, x); if (x.tekrar.isNotEmpty() && (kod == null || kod.startsWith("dk:") || y.gun != e.gun)) return bitir("«${x.metin}» tekrarlayan bir hatırlatma; gününü Hatırlatmalar'dan değiştirin.", sesle, m)
                Hatirlat.sil(c, x); Hatirlat.ekle(c, ym, y.ms(), kod); bitir("Aldım: " + com.bilgin.soz.ZamanSoz.tarif(com.bilgin.soz.ZamanSoz.Hatirlatma(y, ym, kod), s) + "." + kurUyari(), sesle, m)
                geriAl { Hatirlat.gruplar(c).filter { it.metin == ym && it.ms == y.ms() }.forEach { Hatirlat.sil(c, it) }; Hatirlat.ekle(c, x.metin, x.ms, kod) } }
            if (l.isEmpty()) bitir("«${i.aranan}» diye bir hatırlatma bulamadım.", sesle, m) else if (l.size == 1) al(l[0]) else secTir("Hangisi?", l.take(6).map { x -> satir(x) to { al(x) } }, "Değiştirmedim.", m, sesle) }
        private fun tabloTopla(i: Is.TabloTopla, m: String, sesle: Boolean): Boolean { val t = tabloBul(i.ad); if (t == null) { bitir("«${i.ad}» adında bir tablo bulamadım. «Masraf tablosuna 450 lira benzin ekle» derseniz açarım.", sesle, m); return true }
            val b = com.bilgin.soz.An.simdi().gun; val g = com.bilgin.soz.Gundelik.sureGun(i.sure, b)?.let { (it.first + 25569.0)..(it.last + 25569.0) }; val r = try { com.bilgin.tablo.Topla.coz(com.bilgin.tablo.Kitap.coz(defter.tabloAl(t.k)!!.second), g, i.suz) } catch (_: Exception) { null }
            val on = i.sure.replaceFirstChar { if (it == 'i') "İ" else it.uppercase() }
            bitir(if (r == null) "«${t.ad}» tablosunda toplanacak bir tutar yok." else if (r.adet == 0) "«${t.ad}» tablosunda ${i.sure}${if (i.sure.isEmpty()) "" else " için "}${if (i.suz.isEmpty()) "" else "«${i.suz}» diye "}kayıt yok." else listOf(on, if (i.suz.isEmpty()) "" else i.suz + ":", "toplam ${com.bilgin.tablo.Topla.yaz(r.toplam, r.para)} (${r.adet} kayıt, «${t.ad}» tablosu).").filter { it.isNotEmpty() }.joinToString(" ").replaceFirstChar { it.uppercase() } + if (r.tarihsiz) " Tabloda tarih olmadığı için hepsini topladım." else "", sesle, m)
            // tutarı boş kalmış satırlar toplama girmez: söylenir, yazısından çıkan tutar istenirse doldurulur
            val ek = try { com.bilgin.tablo.Topla.eksikler(com.bilgin.tablo.Kitap.coz(defter.tabloAl(t.k)!!.second), com.bilgin.soz.Anla::kayitDuz) } catch (_: Exception) { emptyList() }; val d = ek.filter { it.tutar != null }
            if (ek.isNotEmpty()) { balon("${ek.size} kaydın tutarı boş, toplama girmedi" + (if (d.isEmpty()) "." else ". " + d.take(3).joinToString(", ") { "«${it.yazi}» ${com.bilgin.tablo.Topla.yaz(it.tutar!!, true)}" } + (if (d.size > 3) " ve ${d.size - 3} tane daha" else "") + " doldurulabilir."), false)
                if (d.isNotEmpty()) altDugme("${d.size} tutarı doldur") { tutarDoldur(t.k, m) } }
            altDugme("Tabloyu aç") { evAc("tablo", t.k); kapat() }; return true }
        private fun tutarDoldur(k: String, m: String) { val (ad, eski) = defter.tabloAl(k) ?: return; try { val kt = com.bilgin.tablo.Kitap.coz(eski); val n = com.bilgin.tablo.Topla.doldur(kt, com.bilgin.tablo.Topla.eksikler(kt, com.bilgin.soz.Anla::kayitDuz)); defter.tabloYaz(k, ad, kt.json(), TabloEkrani.ozetle(kt), TabloEkrani.icerik(kt)); val r = com.bilgin.tablo.Topla.coz(kt, null, "")
                bitir("$n tutarı doldurdum." + if (r != null) " «$ad» toplamı şimdi ${com.bilgin.tablo.Topla.yaz(r.toplam, r.para)}." else "", false, m); geriAl { val z = com.bilgin.tablo.Kitap.coz(eski); defter.tabloYaz(k, ad, eski, TabloEkrani.ozetle(z), TabloEkrani.icerik(z)) } } catch (_: Exception) { bitir("Dolduramadım; tabloyu açıp siz yazın.", false, m) } }
        private var sehirBekle: Pair<Is, String>? = null
        private fun hava(i: Is.Hava, m: String, sesle: Boolean) { val s = com.bilgin.soz.An.simdi().gun
            fun bak(y: Bilgi.Yer) = Bilgi.hava(y) { h -> if (panel === this) bitir(if (h == null) "Havaya bakamadım; internete bakın." else Bilgi.havaSoz(h, i.gun, s) + "\n(Open-Meteo)", sesle, m) }
            if (!SesModeli.internetVar(this@EkranServisi)) { bitir("Havaya bakmak için internet gerekiyor.", sesle, m); return }
            if (i.yer.isEmpty()) { val y = a.sehir.split("|"); if (y.size == 3) { durumY.text = "Havaya bakıyorum…"; bak(Bilgi.Yer(y[0], y[1].toDouble(), y[2].toDouble())) } else { sehirBekle = i to m; sorSoz("Hangi şehir için? Bir kez söyleyin, sonra sormam.", m, sesle) }; return }
            durumY.text = "Havaya bakıyorum…"; Bilgi.yer(i.yer) { y, ag -> if (panel === this) if (y == null) bitir(if (ag) "«${i.yer}» diye bir yer bulamadım." else "Havaya bakamadım; internete bakın.", sesle, m) else bak(y) } }
        /** Sorulan şehrin cevabı: bulunursa saklanır, hava söylenir. */
        private fun sehirGeldi(i: Is, ilk: String, m: String, sesle: Boolean) { val ad = m.trim().trimEnd('.', '!', '?').replace(trR("(?iu)['’]?(?:da|de|ta|te|dayım|deyim|tayım|teyim|dayız|deyiz)$|\\s+(?:için|merkez|ili)$"), "").trim(); durumY.text = "Bakıyorum…"
            Bilgi.yer(ad) { y, ag -> if (panel === this) if (y == null) { if (ag) { sehirBekle = i to ilk; sorSoz("«$ad» diye bir yer bulamadım. İlin ya da ilçenin adını söyler misiniz?", m, sesle) } else bitir("Şehre bakamadım; internete bakın.", sesle, m) } else { a.sehir = "${y.ad}|${y.en}|${y.boy}"; isYap(i, ilk, sesle) } } }
        /** Sözde geçen yer ya da kayıtlı şehir; ikisi de yoksa bir kez sorulur. */
        private fun yerle(yer: String, i: Is, m: String, sesle: Boolean, f: (Bilgi.Yer) -> Unit) { val y = a.sehir.split("|"); val ev = if (y.size == 3) Bilgi.Yer(y[0], y[1].toDouble(), y[2].toDouble()) else null
            if (yer.isEmpty() || ev != null && com.bilgin.defter.Metin.sade(ev.ad) == com.bilgin.defter.Metin.sade(yer)) { if (ev != null) f(ev) else { sehirBekle = i to m; sorSoz("Hangi şehir için? Bir kez söyleyin, sonra sormam.", m, sesle) }; return }
            if (!SesModeli.internetVar(this@EkranServisi)) { bitir("«$yer» nerede, bulmak için internet gerekiyor." + if (ev != null) " ${ev.ad} için internetsiz söyleyebilirim." else "", sesle, m); return }
            durumY.text = "Bakıyorum…"; Bilgi.yer(yer) { q, ag -> if (panel === this) if (q == null) bitir(if (ag) "«$yer» diye bir yer bulamadım." else "Bakamadım; internete bakın.", sesle, m) else f(q) } }
        private fun namaz(i: Is.Namaz, m: String, sesle: Boolean) = yerle(i.yer, i, m, sesle) { y -> bitir(if (com.bilgin.soz.Namaz.turkiyeMi(y.en, y.boy)) com.bilgin.soz.Namaz.soz(i, y.ad, y.en, y.boy, com.bilgin.soz.An.simdi()) else "Vakitleri yalnız Türkiye için hesaplayabiliyorum.", sesle, m) }
        private fun deprem(i: Is.Deprem, m: String, sesle: Boolean) { if (!SesModeli.internetVar(this@EkranServisi)) { bitir("Depremlere bakmak için internet gerekiyor.", sesle, m); return }
            fun bak(y: Bilgi.Yer?) { durumY.text = "AFAD'a bakıyorum…"; Bilgi.deprem { l -> if (panel === this) bitir(if (l == null) "AFAD'ın listesine ulaşamadım. deprem.afad.gov.tr adresine bakabilirsiniz." else com.bilgin.soz.Deprem.soz(l, y?.let { Triple(it.ad, it.en, it.boy) }, i.yer.isNotEmpty(), i.yakin) { Hatirlat.saatYaz(it).replaceFirstChar { h -> h.uppercase() } }, sesle, m) } }
            if (i.yer.isEmpty()) bak(a.sehir.split("|").takeIf { it.size == 3 }?.let { Bilgi.Yer(it[0], it[1].toDouble(), it[2].toDouble()) }) else yerle(i.yer, i, m, sesle) { bak(it) } }
        private fun kurUyari() = if (Hatirlat.izinVar(this@EkranServisi)) "" else " Ama bildirim izni kapalı, çalamaz: Egemen ayarlarından «Bildirime izin ver»e dokunun."
        private fun hatirlatKur(l: List<com.bilgin.soz.ZamanSoz.Hatirlatma>, m: String, sesle: Boolean) { val s = com.bilgin.soz.An.simdi(); for (h in l) { Hatirlat.alarm(this@EkranServisi, h.metin, h.alarm); Hatirlat.sessiz(this@EkranServisi, h.metin, false); Hatirlat.saatSay(this@EkranServisi, h.zaman!!.dk); Hatirlat.ekle(this@EkranServisi, h.metin, h.zaman.ms(), h.tekrar) }
            val ha = l.filter { !it.alarm }.map { it.metin }; bitir((if (l.size == 1) (if (l[0].alarm) "Alarm kuruldu: " else "Hatırlatma kuruldu: ") else "${l.size} ${if (ha.isEmpty()) "alarm" else "hatırlatma"} kuruldu: ") + l.joinToString("; ") { com.bilgin.soz.ZamanSoz.tarif(it, s) } + "." + (if (ezanBir) " Ezan vakti her gün değişiyor; şimdilik yalnız sıradakini kurabiliyorum." else "") + kurUyari(), sesle, m); ezanBir = false; val sil = { val g = Hatirlat.gruplar(this@EkranServisi); for (h in l) g.filter { it.metin == h.metin && it.id == 0 && it.tekrar == com.bilgin.soz.Tekrar.yazi(h.tekrar) && (h.tekrar != null || it.ms == h.zaman!!.ms()) }.forEach { Hatirlat.sil(this@EkranServisi, it) } }
            l.singleOrNull()?.let { h -> com.bilgin.soz.Rahat.gunduz(h, m)?.let { z -> var b: View? = null; b = cz.dugme("Gündüz ${z.saatYazi} olsun", true) { b?.let { x -> akis.removeView(x) }; sil(); hatirlatKur(listOf(h.copy(zaman = z)), m, false) }; akis.addView(b, LinearLayout.LayoutParams(-2, -2).apply { topMargin = cz.dp(4) }) } }
            if (ha.isNotEmpty()) sessizDugme(ha); geriAl { sil() } }
        /** Hatırlatmayı sessiz yapmak iki dokunuş ister; aynı düğme sonra yeniden sesli yapar. */
        private fun sessizDugme(l: List<String>) { val s = cz.dugme("Sessiz olsun") {}; var sor = false; var sz = false; s.setOnClickListener { if (!sor && !sz) { sor = true; s.text = "Emin misiniz? Sessiz olacak"; ana.postDelayed({ if (sor) { sor = false; s.text = "Sessiz olsun" } }, 5000); return@setOnClickListener }; sor = false; sz = !sz; for (x in l) Hatirlat.sessiz(this@EkranServisi, x, sz); s.text = if (sz) "Bu hatırlatma sessiz · sesli yap" else "Sessiz olsun" }; s.addTextChangedListener(object : android.text.TextWatcher { override fun afterTextChanged(e: android.text.Editable) { s.contentDescription = e.toString() }; override fun beforeTextChanged(q: CharSequence?, i: Int, j: Int, k: Int) {}; override fun onTextChanged(q: CharSequence?, i: Int, j: Int, k: Int) {} }); akis.addView(s, LinearLayout.LayoutParams(-2, -2).apply { topMargin = cz.dp(4) }) }
        private fun satir(i: HatirlatMantik.Is) = "${Hatirlat.saatYaz(i.ms)} «${i.metin}»" + if (i.tekrar.isEmpty()) "" else ", ${i.tekrar}"

        private val defter get() = com.bilgin.defter.Defter.al(this@EkranServisi); private var notBekle = false
        /** Yalnız söylenen (ya da seçilmiş) söz yazılır; ekrandan kendiliğinden bir şey toplanmaz. Her not ayrı durur. */
        private fun notAl(metin: String, m: String, sesle: Boolean) { val n = defter.yazidan(metin); bitir("Not aldım: «${n.baslik}».", sesle, m); notDugme(n.k) { defter.sil(n.k) } }
        private fun notDugme(k: String, geri: () -> Unit) { val s = cz.satir(cz.dugme("Notu aç") { evAc("not", k); kapat() }, cz.dugme("Geri al") {}); s.getChildAt(1).setOnClickListener { akis.removeView(s); geri(); durumY.text = "Geri alındı." }; sonGeri = s.getChildAt(1) to android.os.SystemClock.uptimeMillis(); s.setPadding(0, cz.dp(4), 0, cz.dp(4)); akis.addView(s); kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        /** Bilgisayardaki yapay zekâ (1.0.26'dan beri kapalı): bilinmeyen söz ona gönderilmez. */
        private fun beyinVar() = a.beyin && !a.beyinKapali() && cevrimici()
        private fun isYap(i: Is, m: String, sesle: Boolean): Boolean { val eski = sonIs?.first; sonIs = if (i is Is.Tasi && eski is Is.Kur && eski.l.size == 1) Is.Kur(listOf(eski.l[0].copy(zaman = com.bilgin.soz.Gundelik.yeniZaman(eski.l[0].zaman ?: com.bilgin.soz.An.simdi(), i.zaman, com.bilgin.soz.An.simdi()) ?: eski.l[0].zaman))) to android.os.SystemClock.uptimeMillis() else i to android.os.SystemClock.uptimeMillis()
            val c = this@EkranServisi; val ti = TelefonIsi(c); val simdi = com.bilgin.soz.An.simdi()
            when (i) {
                is Is.Kur -> if (i.suphe.isEmpty()) hatirlatKur(i.l, m, sesle) else { if (beyinVar()) return false; if (i.l.any { it.zaman == null }) return false; onayla("Şöyle anladım: " + i.l.joinToString("; ") { com.bilgin.soz.ZamanSoz.tarif(it, simdi) } + ". Kurayım mı?", "Evet, kur", "Peki, kurmadım.", m, sesle) { hatirlatKur(i.l, m, sesle) } }
                is Is.NeZaman -> if (!kafaBakti && !com.bilgin.soz.Rahat.hatirlatMi(m) && Kafa.hazirMi(this@EkranServisi)) { mesgul = true; Kafa.sor(this@EkranServisi, com.bilgin.soz.Zincir.temizle(m)) { l -> if (panel === this) { mesgul = false; kafaBakti = true; try { val (x, g) = l.firstOrNull() ?: ("" to 0f); if (x == "hatirlat" || x == "soru" || g < .7f || !kafaYap(l, m, sesle)) isYap(i, m, sesle) } finally { kafaBakti = false } } } }      // zamanı olmayan «hatırlatma»: belki başka iştir
                    else { zamanBekle = i.ham; sorSoz(if (i.metin == "Hatırlatma") "Neyi, ne zaman hatırlatayım?" else "«${i.metin}» için ne zaman hatırlatayım?", m, sesle); if (i.metin == "Hatırlatma") zamanBekle = null }
                is Is.Listele -> { val l = Hatirlat.gruplar(c).filter { i.gun == null || com.bilgin.soz.An.ms(it.ms).gun in i.gun..(i.son ?: i.gun) }; val g = if (i.gun != null && i.son != i.gun) "O günler için " else when (i.gun) { null -> ""; simdi.gun -> "Bugün için "; simdi.gun + 1 -> "Yarın için "; else -> "O gün için " }
                    bitir(if (l.isEmpty()) (g + "kurulu hatırlatma yok.").replaceFirstChar { it.uppercase() } else (g + "${l.size} hatırlatma var:\n").replaceFirstChar { it.uppercase() } + l.take(12).joinToString("\n") { "• " + satir(it) } + if (l.size > 12) "\nve ${l.size - 12} tane daha." else "", sesle, m) }
                is Is.Sil -> { val h = alarmlar(m); val ne = if (h.all { Hatirlat.alarmMi(c, it.metin) } && ALARM_SOZ.containsMatchIn(m)) "alarm" else "hatırlatma"; if (h.isEmpty()) { bitir("Kurulu hatırlatma yok.", sesle, m); return true }
                    val l = if (i.hepsi && i.aranan.isEmpty()) h else if (i.son) listOf(h.filter { it.id == 0 }.ifEmpty { h }.last()) else if (i.aranan.isEmpty()) h else com.bilgin.soz.Isler.bul(i.aranan, h, { it.metin }, { com.bilgin.soz.An.ms(it.ms) }, simdi)
                    if (l.isEmpty()) bitir("Buna uyan kurulu alarm ya da hatırlatma yok.", sesle, m)
                    else if (l.size == 1 || i.hepsi) onayla((if (l.size == 1) satir(l[0]) else if (i.aranan.isEmpty()) "Kurulu ${l.size} ${if (ne == "alarm") "alarmın" else "hatırlatmanın"} hepsi" else "Buna uyan ${l.size} $ne") + " silinsin mi?", "Evet, sil", "Silmedim.", m, sesle) { l.forEach { Hatirlat.sil(c, it) }; bitir(if (l.size == 1) "Silindi." else "${l.size} $ne silindi.", sesle, m) }
                    else secTir("Hangisi silinsin?", l.take(6).map { x -> satir(x) to { Hatirlat.sil(c, x); bitir("Silindi: «${x.metin}».", false, m) } }, "Silmedim.", m, sesle) }
                is Is.Tasi -> tasi(i, m, sesle)
                is Is.Sayac -> { val ad = if (i.sn % 3600 == 0) "${i.sn / 3600} saat" else if (i.sn % 60 == 0) "${i.sn / 60} dakika" else "${i.sn} saniye"; val ms = System.currentTimeMillis() + i.sn * 1000L; Hatirlat.ekle(c, "Süre doldu: $ad", ms); bitir("$ad başladı, ${com.bilgin.soz.An.ms(ms).saatYazi}'de haber veririm.".replace(Regex("(\\d\\d:\\d\\d)'de")) { com.bilgin.soz.Isler.saatEki(it.groupValues[1]) } + kurUyari(), sesle, m); geriAl { Hatirlat.gruplar(c).filter { it.ms == ms && it.id == 0 }.forEach { Hatirlat.sil(c, it) } } }
                is Is.Not -> notAl(i.metin, m, sesle)
                Is.NotListe -> { evAc("notlar"); kapat() }
                Is.NotYeni -> { evAc("yeni"); kapat() }
                is Is.NotAra -> { val l = com.bilgin.soz.NottanSoru.notlar(i.aranan, satirlar()); if (l.size == 1) evAc("not", l[0]) else evAc("ara", com.bilgin.soz.NottanSoru.asil(m, i.aranan).replace(trR("(?iu)['’]?(?:yla|yle|la|le)? (?:ilgili|hakkında)$"), "")); kapat() }
                is Is.NotAc -> { val l = defter.bul(i.ad); if (l.isEmpty()) bitir("«${i.ad}» adında bir not bulamadım.", sesle, m) else { evAc("not", l[0].k); kapat() } }
                is Is.NotSor -> notSor(i.aranan, m, sesle)
                is Is.NotSil -> { val n = (if (i.ad.isEmpty()) defter.liste().filter { it.baslik.isNotBlank() || it.satirlar.isNotEmpty() }.maxByOrNull { it.guncelleme } else defter.bul(i.ad).firstOrNull()); if (n == null) bitir(if (i.ad.isEmpty()) "Daha notunuz yok." else "«${i.ad}» adında bir not bulamadım.", sesle, m) else if (com.bilgin.defter.Kilit.kilitli(this@EkranServisi, n.k)) bitir("Bu not kilitli; notun içinden silebilirsiniz.", sesle, m)
                    else { val ad = n.baslik.ifBlank { n.satirlar.firstOrNull { it.metin.isNotBlank() }?.metin?.take(40) ?: "Adsız not" }; onayla("«$ad» notu silinsin mi? Otuz gün çöpte durur.", "Evet, sil", "Silmedim.", m, sesle) { defter.sil(n.k); bitir("«$ad» silindi.", sesle, m); geriAl { defter.silmeyiGeriAl(n.k) } } } }
                is Is.NotSon -> { val n = defter.liste().filter { it.baslik.isNotBlank() || it.satirlar.isNotEmpty() }.maxByOrNull { it.guncelleme }; if (n == null) bitir("Daha notunuz yok.", sesle, m) else if (!i.oku) { evAc("not", n.k); kapat() } else { val y = com.bilgin.defter.Metin.paragraflar(n.satirlar).joinToString("\n") { com.bilgin.defter.Metin.paragrafYaz(it) }.trim(); bitir((if (y.startsWith(n.baslik)) y else (n.baslik + "\n" + y).trim()).let { if (it.length > 600) it.take(600) + "…" else it }, sesle, m); altDugme("Notu aç") { evAc("not", n.k); kapat() } } }
                is Is.ListeCikar -> listedenCikar(i, m, sesle)
                is Is.EnCok -> { val x = tabloBul("masraf"); if (x == null) bitir("Daha masraf tablonuz yok. «Mazota bin lira verdim» derseniz açarım.", sesle, m) else { val b = com.bilgin.soz.An.simdi().gun; val g = com.bilgin.soz.Gundelik.sureGun(i.sure, b)?.let { (it.first + 25569.0)..(it.last + 25569.0) }; val r = try { com.bilgin.tablo.Topla.gruplar(com.bilgin.tablo.Kitap.coz(defter.tabloAl(x.k)!!.second), g) } catch (_: Exception) { null }
                    if (r == null || r.second.isEmpty()) bitir("Masraf tablosunda ${i.sure.ifEmpty { "şimdilik" }} kayıt yok.", sesle, m) else { val y = { q: Triple<String, Double, Int> -> "${q.first} ${com.bilgin.tablo.Topla.yaz(q.second, true)}" }; bitir((if (i.sure.isEmpty()) "En çok " else i.sure.replaceFirstChar { it.uppercase() } + " en çok ") + y(r.second[0]) + (if (r.second[0].third > 1) " (${r.second[0].third} kayıt)" else "") + "." + (if (r.second.size > 1) " Sonra " + r.second.drop(1).take(3).joinToString(", ") { y(it) } + "." else ""), sesle, m); altDugme("Tabloyu aç") { evAc("tablo", x.k); kapat() } } } }
                is Is.TabloTopla -> return tabloTopla(i, m, sesle)
                is Is.Doviz -> { durumY.text = "Kura bakıyorum…"; Bilgi.doviz(i.kod) { k -> if (panel === this) { val ad = mapOf("USD" to "dolar", "EUR" to "euro", "GBP" to "sterlin", "CHF" to "İsviçre frangı", "SAR" to "Suudi riyali", "RUB" to "ruble", "JPY" to "Japon yeni", "AZN" to "manat", "BGN" to "leva")[i.kod]; val y = com.bilgin.soz.SayiSoz
                    if (k == null) bitir("Merkez Bankası kuruna ulaşamadım; internete bakın.", sesle, m) else bitir((if (i.ters) "${y.yaz(i.miktar)} lira = ${y.yaz(i.miktar.divide(k.satis, java.math.MathContext(12)))} $ad" else "${y.yaz(i.miktar)} $ad = ${y.yaz(i.miktar.multiply(k.satis))} lira") + ".\n(Merkez Bankası satış kuru ${y.yaz(k.satis)}, ${k.gun})", sesle, m) } } }
                is Is.Hava -> hava(i, m, sesle)
                is Is.EzanKur -> { val x = rahat(i.soz); if (x == i.soz) bitir("Ezan vaktini yalnız Türkiye için hesaplayabiliyorum.", sesle, m) else isle(x, sesle) }
                is Is.Namaz -> namaz(i, m, sesle)
                is Is.Deprem -> deprem(i, m, sesle)
                is Is.Bak -> { araAc(Komut.Ara("google", i.aranan)); kapat() }
                is Is.ListeOku -> { val n = if (i.ad.isEmpty()) sonListe() else defter.bul(i.ad).firstOrNull(); if (n == null) bitir(if (i.ad.isEmpty()) "Daha bir listeniz yok." else "«${i.ad}» adında bir liste bulamadım.", sesle, m) else { val p = com.bilgin.defter.Metin.paragraflar(n.satirlar).filter { it.metin.isNotBlank() }; val k = p.filter { !it.tamam }.map { it.metin.trim().trimEnd('.') }; val t = p.count { it.tamam }
                    bitir(if (k.isEmpty()) "«${n.baslik}» içinde kalan yok." + (if (t > 0) " Hepsi alınmış." else "") else "${n.baslik}: ${k.take(15).joinToString(", ")}" + (if (k.size > 15) " ve ${k.size - 15} tane daha" else "") + "." + (if (t > 0) " $t tanesi tamam." else ""), sesle, m); altDugme("Listeyi aç") { evAc("not", n.k); kapat() } } }
                is Is.ListeAc -> { if (defter.bul(i.ad).any { com.bilgin.defter.Metin.sade(it.baslik) == com.bilgin.defter.Metin.sade(i.ad) }) { if (i.metin.isEmpty()) return isYap(Is.ListeOku(i.ad), m, sesle); return isYap(Is.NotaEkle(i.ad, i.metin), m, sesle) }; val n = defter.yeni(i.ad); if (i.metin.isNotEmpty()) defter.ekle(n.k, i.metin); val y = defter.al(n.k)
                    bitir("«${i.ad}» açıldı" + (if (i.metin.isEmpty()) ". «Listeye … ekle» derseniz yazarım." else ": " + com.bilgin.defter.Metin.paragraflar(y?.satirlar ?: emptyList()).filter { it.metin.isNotBlank() }.joinToString(", ") { it.metin } + "."), sesle, m); altDugme("Listeyi aç") { evAc("not", n.k); kapat() }; geriAl { defter.sil(n.k) } }
                is Is.NotaEkle -> if (i.ad == "\u0001son") { val n = defter.liste().filter { it.baslik.isNotBlank() || it.satirlar.isNotEmpty() }.maxByOrNull { it.guncelleme }; if (n == null) notAl(i.metin, m, sesle) else { val once = defter.al(n.k); val y = defter.ekle(n.k, i.metin); val ad = n.baslik.ifBlank { "Son not" }; bitir("«$ad» notuna ekledim: «${i.metin}».", sesle, m); notDugme(n.k) { if (once != null && y != null) defter.kaydet(n.k, y.baslik, com.bilgin.defter.Metin.paragraflar(once.satirlar)) } } } else if (i.ad.isEmpty()) { val l = sonListe(); if (l == null) { val n = "Liste"; onayla("Daha bir listeniz yok. «$n» adında açıp içine «${i.metin}» yazayım mı?", "Evet, aç", "Yazmadım.", m, sesle) { defter.yeni(n); isYap(Is.NotaEkle(n, i.metin), m, sesle) } } else isYap(Is.NotaEkle(l.baslik, i.metin), m, sesle) } else { val l = defter.bul(i.ad); fun yaz(k: String, ad: String) { val once = defter.al(k); val y = defter.ekle(k, i.metin); bitir("«$ad» notuna ekledim: «${i.metin}».", sesle, m); notDugme(k) { if (once != null && y != null) defter.kaydet(k, y.baslik, com.bilgin.defter.Metin.paragraflar(once.satirlar)) } }
                    if (l.isNotEmpty()) yaz(l[0].k, l[0].baslik) else onayla("«${i.ad}» adında bir not yok. Açıp içine «${i.metin}» yazayım mı?", "Evet, aç", "Yazmadım.", m, sesle) { val n = defter.yeni(i.ad); yaz(n.k, n.baslik) } }
                is Is.Numara -> { if (checkSelfPermission(Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) { bitir("Numaraya bakmak için rehber izni gerekiyor. Açılan sayfada izin verip yeniden söyleyin.", false, m); startActivity(Intent(c, AyarActivity::class.java).putExtra("rehber", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true }
                    val l = Komut.kisiBul(i.kim, rehber()); if (l.isEmpty()) { notSor(i.kim, m, sesle); return true }; bitir(l.take(5).joinToString("\n") { "${it.first}: ${it.second}" }, false, m); altDugme("Kopyala") { kopyala(l[0].second); durumY.text = "Kopyalandı." }; if (l.size == 1) altDugme("Ara") { kisiAra(Komut.KisiAra(i.kim, Komut.Soru), m, false) } }
                is Is.Mesaj -> { if (checkSelfPermission(Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) { if (!i.kesin) return false; bitir("Kişiyi bulmak için rehbere bakma izni gerekiyor. Açılan sayfada izin verip yeniden söyleyin.", false, m); startActivity(Intent(c, AyarActivity::class.java).putExtra("rehber", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true }
                    val l = Komut.kisiBul(i.kime, rehber()); if (l.isEmpty()) { if (yakinSor(i.kime, m, sesle)) return true; if (!i.kesin) return false; bitir("Rehberde «${i.kime}» diye birini bulamadım.", sesle, m); return true }
                    fun nereye(ad: String, no: String) = secTir("$ad için: «${i.metin}». Nereden gönderelim?", listOf("WhatsApp" to { bitir(ti.mesaj(no, i.metin, true), false, m); ana.postDelayed({ if (panel === this) kapat() }, 1500); Unit }, "SMS" to { bitir(ti.mesaj(no, i.metin, false), false, m); ana.postDelayed({ if (panel === this) kapat() }, 1500); Unit }), "Göndermedim.", m, sesle)
                    if (l.size == 1) nereye(l[0].first, l[0].second) else secTir("Hangisine?", l.take(5).map { (ad, no) -> "$ad · $no" to { nereye(ad, no) } }, "Göndermedim.", m, sesle) }
                is Is.Ses -> bitir(ti.ses(i), sesle && i.yon != 0, m); is Is.Fener -> bitir(ti.fener(i.ac), sesle, m); is Is.Medya -> bitir(ti.medya(i.ne, i.kez), false, m); is Is.Cevap -> bitir(i.soz, sesle, m); Is.Pil -> bitir(ti.pil(), sesle, m)
                is Is.AyarSayfasi -> { bitir(ti.ayar(i.ne), false, m); ana.postDelayed({ if (panel === this) kapat() }, 2500) }
                is Is.Ekran -> when (i.ne) {
                    "resim" -> { if (Build.VERSION.SDK_INT < 28) return false; if (kucuk) { kok.visibility = View.INVISIBLE; ana.postDelayed({ kok.visibility = View.VISIBLE }, 2500) }; kapat(); ana.postDelayed({ performGlobalAction(GLOBAL_ACTION_TAKE_SCREENSHOT) }, 500) }
                    "guc" -> { kapat(); ana.postDelayed({ performGlobalAction(GLOBAL_ACTION_POWER_DIALOG) }, 300); if (kucuk) duraklat() }
                    "kilit" -> { if (Build.VERSION.SDK_INT < 28) return false; kapat(); ana.postDelayed({ performGlobalAction(GLOBAL_ACTION_LOCK_SCREEN) }, 300); if (kucuk) duraklat() }
                    "bildirim" -> { kapat(); performGlobalAction(GLOBAL_ACTION_NOTIFICATIONS) }
                    else -> { val e = EkranOku(c); if (Komut.yasak(e.paket)) { bitir("Bu ekranı okumam.", false, m); return true }; val y = e.yazi; if (y.isBlank()) bitir("Bu ekranda okuyacak yazı bulamadım.", sesle, m) else { bitir("Okuyorum. Susturmak için «Durdur» ya da ✕.", false, m); durD.visibility = View.VISIBLE; okuyucu?.oku(y) { if (panel === this) durD.visibility = View.GONE } } }
                }
                is Is.Bas -> { val (o, e) = basilacak(i.yazi) ?: run { if (beyinVar()) return false; bitir("Ekranda «${i.yazi}» yazan tek bir düğme bulamadım.", sesle, m); return true }
                    fun bas() = bitir(if (uygula(JSONObject().put("eylem", "tikla"), o, e)) "«${o.yazi.take(50)}» düğmesine bastım." else "Basamadım; buradan siz devam edin.", sesle, m)
                    if (Komut.riskli(o.yazi, e.paket)) onaySor("«${o.yazi.take(50)}» düğmesine basayım mı?", { bas() }, { bitir("Dokunmadım.", false, m) }) else bas() }
                Is.Tara -> { evAc("tara"); kapat() }
                is Is.Cevir -> { val y = i.metin.ifEmpty { secili }.ifEmpty { EkranOku(c).let { if (Komut.yasak(it.paket)) "" else it.yazi }.take(3000) }; secili = ""; if (a.ceviri) cevir(i.dil, y, m, sesle) else onayla("İnternetsiz çeviri kapalı. Açayım mı? İlk seferinde dil dosyası iner.", "Aç", "Peki.", m, sesle) { a.ceviri = true; cevir(i.dil, y, m, sesle) } }
                Is.Yardim -> bitir("Bana iş öğretebilirsiniz:\n• «Beni izle» deyin, işi bir kez yapın; sonra adını söyleyince ben yaparım\n• Yanlış anlarsam «Öyle demedim, …» deyin; bir dahakine hatırlarım\n\nİnternet olmadan şunları yaparım:\n• «Yarın sekizde un siparişini hatırlat»\n• «Yarın ikide toplantı var, on beş dakika önce hatırlat»\n• «Toplantıyı yarına al», «yarın beni uyandırma»\n• «Hatırlatmalarım neler», «un hatırlatmasını sil»\n• «10 dakikalık sayaç kur»\n• «Not al, Mehmet Bey 30 ekmek istedi»\n• «Alışveriş listesine süt ve yumurta ekle»\n• «Alışveriş listesini aç», «notlarımda un ara»\n• «Ahmet'i ara», «Ahmet'e geç kalacağım yaz»\n• «WhatsApp'ı aç», «geri dön», «Devam'a bas»\n• «Sesi kıs», «feneri aç», «müziği durdur»\n• «Masraf tablosuna 450 lira benzin ekle», «bu ay ne kadar harcadım»\n• «Listeye peynir ekle», «listeden sütü çıkar»\n• «Kapı ölçüsü neydi», «matkap kimdeydi»: notunuzda yazıyorsa bulurum\n• «Dişçiyi yarın dokuza ertele»\n• «480'e yüzde 20 zam», «saat kaç», «pilim ne kadar»\n• «İftar kaçta», «yarın namaz vakitleri»\n• «Anahtarı çekmeceye koydum», sonra «anahtar neredeydi»\n• «Günaydın», «iyi geceler», «tekrar söyle»\n• «Yarım saat sonra müziği kapat», «kronometre başlat»\n• «Evimin adresi …», sonra «eve git»\n• «Yarın 9'a alarm kur» deyip ardından «8 yap»; olmadıysa «geri al»\n• «Bu sayfayı özetle», «en alta in», «videoyu beğen», «on saniye ileri sar»\n• «Kargom nerede»\n• «Bunu İngilizceye çevir», «Almancada teşekkürler nasıl denir»\n• «Kâğıt tara»\n\nİnternet varken de:\n• «YouTube'da kek tarifi ara, ilk videoyu aç»\n• «Spotify'da Tarkan çal», «Trendyol'da powerbank ara»\n• «En yakın eczaneye yol tarifi ver»\n• «Hava nasıl», ardından «peki yarın?»; «50 dolar kaç lira»\n• «Deprem mi oldu?»\n• «Bugünkü haberler», «lityum pil nedir»\n• «Trendyol'da en ucuz powerbank»\n• «WhatsApp'ta kardeşimi aç», «Claude'a sor, hamur neden ekşir»", false, m)
            }
            return true
        }
        /** Birkaç seçenek düğmesi; hepsi alt alta. */
        private fun secTir(soz: String, l: List<Pair<String, () -> Unit>>, hayir: String, m: String, sesle: Boolean) {
            val kt = cz.sutun(); bekleyen = null; durumY.text = soz; balon(soz, false); mesgul = false; if (a.sesli && sesle) okuyucu?.oku(soz)
            for ((ad, f) in l) kt.addView(cz.dugme(ad, true) { dinlemeyiBirak(); akis.removeView(kt); f() }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = cz.dp(6) })
            kt.addView(cz.dugme("Vazgeç") { akis.removeView(kt); bitir(hayir, false, m) }, LinearLayout.LayoutParams(-2, -2)); akis.addView(kt)
            kay.post { kay.layoutParams = kay.layoutParams.apply { height = minOf(akis.height, boy().second * 38 / 100) }; kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        }
        /** İnternet (ya da Depo bağlantısı) yok ve hazır kurallar tanımadı: küçük model ne istendiğini tahmin eder; o da bilmezse dürüstçe söylenir. */
        private fun cevrimdisi(m: String, sesle: Boolean, neden: String = "") {
            if (Kafa.hazirMi(this@EkranServisi)) { durumY.text = "Düşünüyorum…"; Kafa.sor(this@EkranServisi, com.bilgin.soz.Zincir.temizle(m)) { l -> if (panel === this) { mesgul = false; if (!kafaYap(l, m, sesle)) bilinmedi(m, sesle, neden) } } } else bilinmedi(m, sesle, neden) }
        // ---- 1.0.34: kafanın anladığı söz
        private val NIYET = mapOf("hatirlat" to "Hatırlatma kur", "hatirlatma_liste" to "Hatırlatmalarımı göster", "hatirlatma_sil" to "Hatırlatma sil", "hatirlatma_tasi" to "Hatırlatmanın saatini değiştir", "sayac" to "Süre tut", "not_al" to "Not al", "listeye_ekle" to "Listeye ekle", "listeden_cikar" to "Listeden çıkar", "not_ara" to "Notlarımda bul", "tabloya_ekle" to "Masraf yaz", "tablo_toplam" to "Masraf toplamı", "hesap" to "Hesapla", "doviz" to "Kura bak", "hava" to "Havaya bak", "haber" to "Haberlere bak", "kisi_ara" to "Telefonla ara", "mesaj" to "Mesaj yaz", "uygulama_ac" to "Uygulama aç", "uygulamada_ara" to "Uygulamada ara", "harita" to "Haritada bul", "telefon_ayar" to "Telefon ayarı", "muzik" to "Müzik", "saat_tarih" to "Saat ya da tarih", "telefon_durum" to "Şarj durumu")
        private var kafaBakti = false; private val GOSTEREN = setOf("hatirlatma_liste", "not_ara", "tablo_toplam", "hesap", "doviz", "hava", "haber", "saat_tarih", "telefon_durum")      // yalnız gösterir, yanlışsa zararı yok
        /** Emin olunan niyet yapılır (değiştiren işte önce sorar); kararsızsa en yakın iki üç işten seçtirir. */
        private fun kafaYap(l: List<Pair<String, Float>>, m: String, sesle: Boolean): Boolean { val (ad, g) = l.firstOrNull() ?: return false; if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenKafa", "«$m» $l"); if (ad == "soru" && g >= .5f && Kafa.ogrenilen(this@EkranServisi, m) == null) return false
            val s = com.bilgin.soz.An.simdi(); val u = uygulamalar().map { it.first }; fun coz(x: String) = try { com.bilgin.soz.Anla.isle(x, com.bilgin.soz.Zincir.temizle(m), s, u) } catch (e: Exception) { android.util.Log.w("Egemen", "anla", e); null }
            fun yap(r: com.bilgin.soz.Anla.Sonuc): Boolean { if (r.yeni.isNotEmpty()) { if (r.yeni == m || !telefonBilir(r.yeni)) return false; isle(r.yeni, sesle); return true }; val i = r.i; val z = r.z; val k = r.k; return try { if (i != null) isYap(i, m, sesle) else if (z != null) { zincirYap(z, m, sesle); true } else if (k is Komut.KisiAra) { kisiAra(k, m, sesle); true } else false } catch (e: Exception) { android.util.Log.w("Egemen", "kafa işi", e); bitir("Bunu yaparken bir aksilik oldu; başka türlü söyler misiniz?", sesle, m); true } }
            val bilinen = Kafa.ogrenilen(this@EkranServisi, m); if (g >= (if (ad in GOSTEREN) .5f else .7f) || bilinen != null) { val r = coz(bilinen ?: ad) ?: return false; val kolay = (g >= .9f || bilinen != null) && (r.i is Is.NotaEkle || r.i is Is.Not || r.i is Is.ListeCikar)      // «Geri al» ile dönen işte sorulmaz
                if (r.sor.isNotEmpty() && !kolay) { val t = (r.z?.singleOrNull() as? com.bilgin.soz.Zincir.Adim.TabloSatir)?.ad?.let { x -> tabloBul(x)?.let { com.bilgin.soz.ZamanSoz.buyut(x) to it.ad } }; onayla(if (t == null) r.sor else r.sor.replaceFirst("«${t.first}»", "«${t.second}»"), "Evet", "Peki, yapmadım.", m, sesle) { if (!yap(r)) bilinmedi(m, sesle, "") }; return true }; return yap(r) }
            val aday = l.filter { it.second >= .12f && it.first != "soru" }.mapNotNull { (x, _) -> coz(x)?.let { x to it } }.distinctBy { (x, r) -> r.i?.toString() ?: r.z?.toString() ?: x }; if (aday.isEmpty()) return false
            aday.singleOrNull()?.let { (x, r) -> onayla(r.sor.ifEmpty { "«${NIYET[x] ?: x}»: bunu mu istediniz?" }, "Evet", "Peki, yapmadım.", m, sesle) { Kafa.ogren(this@EkranServisi, m, x); if (!yap(r)) bilinmedi(m, sesle, "") }; return true }
            Kafa.anlamadi(this@EkranServisi, m); secTir("Tam anlayamadım. Hangisini istediniz?", aday.map { (x, r) -> (NIYET[x] ?: x) to { Kafa.ogren(this@EkranServisi, m, x); if (!yap(r)) bilinmedi(m, sesle, ""); Unit } }, "Peki.", m, sesle); return true }
        private fun bilinmedi(m: String, sesle: Boolean, neden: String) {
            // kısa bilgi sorusu: internet varsa Vikipedi'deki cümle gösterilir, uydurulmaz
            if (SesModeli.internetVar(this@EkranServisi)) com.bilgin.soz.Soru.coz(com.bilgin.soz.Zincir.temizle(m))?.let { q -> mesgul = true; durumY.text = "Bakıyorum…"; Bilgi.soru(q) { o, _ -> if (panel === this) { mesgul = false; if (o == null) bilinmediSon(m, sesle, neden) else { bitir("${o.yazi}\n(Vikipedi: ${o.ad})", sesle, m); altDugme("Sayfayı aç") { adresAc(com.bilgin.soz.Zincir.Adim.Adres("Vikipedi", emptyList(), o.adres, "")); kapat() }; altDugme("Google'da ara") { araAc(Komut.Ara("google", com.bilgin.soz.Zincir.temizle(m).trimEnd('.', '?', '!'))); kapat() } } } }; return }
            bilinmediSon(m, sesle, neden) }
        private fun temizAc() = if (!a.gurultu) null else try { com.bilgin.yaz.Temiz(assets.open("egemen-temiz.onnx").use { it.readBytes() }) } catch (e: Throwable) { android.util.Log.w("Egemen", "temiz", e); null }
        // ---- 1.0.39: internetsiz çeviri
        private var okuDil = ""
        fun cevir(dil: String, y: String, m: String, sesle: Boolean) { if (y.isBlank()) { bitir("Çevrilecek yazı bulamadım.", sesle, m); return }; mesgul = true; durumY.text = "Çeviriyorum…"; val d = AtomicBoolean(false); dur = d; durD.visibility = View.VISIBLE
            Ceviri.cevir(this@EkranServisi, y, dil) { c, h, hata -> if (d.get() || panel !== this) return@cevir; if (c == null) { bitir(hata, sesle, m); return@cevir }
                okuDil = h; try { bitir(c, sesle, m.ifEmpty { "Çevir" }) } finally { okuDil = "" }; altDugme("Kopyala") { kopyala(c) }; if (h != "tr") altDugme("Dinle") { okuyucu?.okuDil(c, h) } } }
        // ---- 1.0.39: dağınık söz. Beyin sözü kısa ve açık hâle getirir; iş yine hazır kurallarla yapılır, uydurduğu söz kabul edilmez.
        
        /** Yalnız açan, arayan, gösteren iş mi: sorulmadan yapılabilir. */
        private fun yalnizGosterir(k: String): Boolean { val i = com.bilgin.soz.Isler.coz(k, com.bilgin.soz.An.simdi()); if (i != null) return false; val z = zincir(k) ?: return Komut.coz(k).let { it is Komut.Ara || it is Komut.Yerel && it.eylem == "ac" }; return z.all { it is com.bilgin.soz.Zincir.Adim.Adres || it is com.bilgin.soz.Zincir.Adim.Ac || it is com.bilgin.soz.Zincir.Adim.Haber || it is com.bilgin.soz.Zincir.Adim.Bilgi || it is com.bilgin.soz.Zincir.Adim.Cal || it is com.bilgin.soz.Zincir.Adim.Yaz && it.ara && !it.gonder || it is com.bilgin.soz.Zincir.Adim.Yerel && it.k is Komut.Ara } }
        /** Beynin çıkardığı açık söz yapılır; hiçbir kural tanımıyorsa ya da uydurma varsa false. */
        /** Öndeki uygulamanın yazısı; bankada ve ayarlarda null, ana ekranda boş. */
        private fun ekranYazisi(): String? { val e = EkranOku(this@EkranServisi); if (Komut.yasak(e.paket)) return null; if (e.paket in evPaketleri) return ""; val b = (try { sayfaDal() } catch (_: Exception) { null })?.let { com.bilgin.soz.Ozetle.bloklar(it) }?.joinToString("\n") ?: ""; val gor = e.yazi; return if (b.length > gor.length * 11 / 10) b else gor }
        /** 1.0.41: ekrandaki tarihten hatırlatma. Zamanı kullanıcı seçer; tarih yoksa eski yol sürer («ne zaman?» diye sorulur). */
        private fun ekrandanKur(s: String, m: String, sesle: Boolean): Boolean { val simdi = com.bilgin.soz.An.simdi(); val y = if (secili.isNotBlank()) secili else ekranYazisi() ?: return false; val l = com.bilgin.soz.EkranTarih.bul(y, simdi, s); val o = com.bilgin.soz.EkranTarih.secenekler(l, simdi); if (o.isEmpty()) return false
            secTir((if (l.size == 1) "«${l[0].yazi}»\n" else "") + "Ne zaman hatırlatayım?", o.map { x -> (if (l.size == 1) x.ad else x.ad + " · " + x.yazi.take(38)) to { hatirlatKur(listOf(com.bilgin.soz.ZamanSoz.Hatirlatma(x.an, x.yazi, null)), m, sesle) } }, "Peki, kurmadım.", m, sesle); return true }
        private fun bilinmediSon(m: String, sesle: Boolean, neden: String) { if (Komut.duz(m) == Komut.duz(ogSoz)) sonAnlasilmadi = true; Kafa.anlamadi(this@EkranServisi, m)
            mesgul = false; durD.visibility = View.GONE; val n = niyet; val beyinYok = "beyin yok" in neden; if (beyinYok) { a.beyinYok = System.currentTimeMillis(); cipleriKur() }
            zincir(m)?.let { zincirYap(it, m, sesle); return }      // bilinen parçalar yapılır, bilinmeyen söylenir
            yalniz = true; try { if (n != null && !Kafa.hazirMi(this@EkranServisi)) com.bilgin.soz.Niyet.isle(n, com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi())?.let { if (isYap(it, m, sesle)) return } } finally { yalniz = false }
            // 1.0.42: bilinmeyen soru doğrudan internette araştırılır; telefonu yormaz
            if (SesModeli.internetVar(this@EkranServisi)) com.bilgin.soz.BilgiSorusu.ayikla(com.bilgin.soz.Zincir.temizle(m))?.let { q -> val d = AtomicBoolean(false); dur = d; mesgul = true; durD.visibility = View.VISIBLE; arastir(q, d, m, sesle); return }
            if (neden.isNotEmpty() && SesModeli.internetVar(this@EkranServisi)) { bitir(if (beyinYok) "Bunu tek başıma yapamıyorum; sohbet ve ekran yorumu için gereken bilgisayar kapalı. Kısa işleri yaparım: «Neler yapabilirsin?» deyin." else neden.ifEmpty { "Olmadı." }, sesle, m); return }
            val iniyor = if (Kafa.hazirMi(this@EkranServisi) || Kafa.istenmiyor(this@EkranServisi)) "" else { Kafa.oto(this@EkranServisi); if (Kafa.suruyor) " Söz anlama dosyam daha iniyor" + (Regex("\\d+").find(Kafa.durum)?.value?.let { " (yüzde $it)" } ?: "") + "; bitince bunu anlayabilirim." else "" }
            if (!a.beyin) bitir((if (SesModeli.internetVar(this@EkranServisi)) "Bunu kendim yapamıyorum. İsterseniz internette arayayım." else "Bunu kendim yapamıyorum; internet de yok.") + iniyor, sesle, m)
            else bitir((if (!SesModeli.internetVar(this@EkranServisi)) "İnternet yok; bunu" else "Depo'ya bağlı değilim; bunu") + " telefonda tek başıma yapamıyorum.", sesle, m)
            if (SesModeli.internetVar(this@EkranServisi)) { altDugme("Google'da ara") { araAc(Komut.Ara("google", com.bilgin.soz.Zincir.temizle(m).trimEnd('.', '?', '!'))); kapat() }; if (Komut.varMi("Claude", uygulamalar())) altDugme("Claude'a sor") { gonder("Claude'a sor: " + com.bilgin.soz.Zincir.temizle(m)) } }
            val s = cz.dugme("Not olarak sakla") {}; s.setOnClickListener { akis.removeView(s); notAl(m, m, false) }; akis.addView(s, LinearLayout.LayoutParams(-2, -2)); kay.post { kay.fullScroll(View.FOCUS_DOWN) }
        }
        // ---- 1.0.10: «Ahmet'i ara»: rehberden bulur, sorar, arar
        private fun kisiAra(k: Komut.KisiAra, m: String, sesle: Boolean, konu: String? = null) {
            if (checkSelfPermission(Manifest.permission.READ_CONTACTS) != PackageManager.PERMISSION_GRANTED) {
                bitir("Aramak için rehbere bakma izni gerekiyor. Açılan sayfada izin verip yeniden söyleyin.", false, m)
                startActivity(Intent(this@EkranServisi, AyarActivity::class.java).putExtra("rehber", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return
            }
            val l = Komut.kisiBul(k.ad, rehber()); if (l.isEmpty() && yakinSor(k.ad, m, sesle)) return
            fun olur(ad: String, no: String) = if (konu == null) telefonAc(ad, no, m) else { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; sor("$ad, $no numarasını ara, $konu", sesle) }      // görüşmeyi Asıl bilgisayardaki ekip yapar
            if (l.isEmpty() && konu == null) com.bilgin.soz.AraSoz.coz(m)?.let { x -> if (tarayicidaAra(x.aranan, m, sesle, "Rehberde yok. ")) return }
            if (l.isEmpty()) { if (konu != null || Regex("['’]").containsMatchIn(m) || k.ad.split(" ").size == 1 || k.degilse !is Komut.Yonet) bitir("Rehberde «${k.ad}» diye birini bulamadım.", sesle, m) else { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; adim((k.degilse as Komut.Yonet).istek, ArrayList(), sesle, 0, "") }; return }
            bekleyenHayir = "Aramadım."; val tek = l.size == 1; val soz = (if (tek) "${l[0].first} aransın mı?" else "Hangisi aransın?") + if (konu != null) " Ben konuşacağım; yapay zekâ olduğumu söylerim." else ""
            balon(soz, false); durumY.text = soz
            val kt = cz.sutun(); fun sil() { bekleyen = null; akis.removeView(kt) }
            for ((ad, no) in l.take(5)) kt.addView(cz.dugme("📞 $ad · $no", true) { sil(); olur(ad, no) }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = cz.dp(6) })
            kt.addView(cz.dugme("Vazgeç") { sil(); bitir("Aramadım.", false, m) }, LinearLayout.LayoutParams(-2, -2))
            akis.addView(kt); kay.post { kay.layoutParams = kay.layoutParams.apply { height = minOf(akis.height, boy().second * 38 / 100) }; kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
            if (tek) bekleyen = { akis.removeView(kt); olur(l[0].first, l[0].second) }
            if (a.sesli && sesle) okuyucu?.oku(soz) { if (tek && panel === this && dinle == null) dinleBasla(6) }
        }
        private fun telefonAc(ad: String, no: String, m: String) {
            val izin = checkSelfPermission(Manifest.permission.CALL_PHONE) == PackageManager.PERMISSION_GRANTED
            val u = android.net.Uri.fromParts("tel", no, null)
            val c = try { startActivity(Intent(if (izin) Intent.ACTION_CALL else Intent.ACTION_DIAL, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK).apply { if (trR("(?iu)hoparlör").containsMatchIn(m)) putExtra("android.telecom.extra.START_CALL_WITH_SPEAKERPHONE", true) }); if (izin) "$ad aranıyor." else "$ad için arama ekranı açıldı; yeşil düğmeye basın." } catch (e: Exception) { "Arama açılamadı." }
            bitir(c, false, m); if (c.endsWith("aranıyor.")) ana.postDelayed({ if (panel === this) kapat() }, 1200)
        }

        /** Bilgisayarın ekranı gibi gelen resim; dokununca bütün ekranda (yan çevrilmiş) açılır. */
        private fun resimKoy(b64: String) {
            val v = try { android.util.Base64.decode(b64, android.util.Base64.DEFAULT) } catch (e: Exception) { return }
            val b = android.graphics.BitmapFactory.decodeByteArray(v, 0, v.size) ?: return
            kay.visibility = View.VISIBLE
            val r = android.widget.ImageView(this@EkranServisi).apply { setImageBitmap(b); adjustViewBounds = true; contentDescription = "Bilgisayarın ekranı"; setPadding(cz.dp(4), cz.dp(4), cz.dp(4), cz.dp(8)); setOnClickListener { resimBuyut(b) } }
            akis.addView(r, LinearLayout.LayoutParams(-1, -2)); val en = boy().second * 45 / 100
            kay.post { kay.layoutParams = kay.layoutParams.apply { height = if (akis.height > en) en else -2 }; kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        }

        private fun bitir(c: String, sesle: Boolean, soru: String) {
            arastiriyor = false; mesgul = false; durD.visibility = View.GONE; durumY.text = if (kisi?.optString("ad").isNullOrEmpty() || kisi?.isNull("ad") == true) "Başka?" else "Dinliyorum, ${kisi!!.optString("ad")}."
            Hatirlat.esitle(this@EkranServisi) { ok, y -> if (panel === this) { if (y != null) durumY.text = "⏰ Telefona kuruldu: ${Hatirlat.saatYaz(y.ms)}" + if (Hatirlat.izinVar(this@EkranServisi)) "" else " · Bildirim izni kapalı, çalamaz!" else if (!ok && c.contains("hatırlatacağım")) durumY.text = "Telefona kurulamadı; internet gelince kurulacak." } }
            if (com.bilgin.soz.Gunluk.coz(soru).let { it != com.bilgin.soz.Gunluk.G.Tekrar && it != com.bilgin.soz.Gunluk.G.Kisaca }) sonCevap = c
            balon(c, false); gecmis.add(JSONObject().put("role", "user").put("content", soru)); gecmis.add(JSONObject().put("role", "assistant").put("content", c)); while (gecmis.size > 60) gecmis.removeAt(0)
            iz("cevap"); val yine = { if (!siradaki(sesle) && sesle && a.sohbet && panel === this && dinle == null) dinleBasla(6) }
            if (kucuk) soyle(c) { if (!konusma) yine() else siradaki(sesle) } else if (a.sesli && sesle || a.sesli && a.sohbet) { if (okuDil.isNotEmpty()) okuyucu?.okuDil(c, okuDil) { yine() } else okuyucu?.oku(c) { yine() } } else yine()
        }
        private fun sor(m: String, sesle: Boolean, buluta: Boolean = false) {
            if (!a.beyin || !cevrimici()) { cevrimdisi(m, sesle); return }
            mesgul = true; dur = AtomicBoolean(false); val d = dur; durD.visibility = View.VISIBLE; durumY.text = "Ekrana bakıyorum…"
            val e = EkranOku(this@EkranServisi).json().put("soru", m).put("secili", secili).put("gecmis", JSONArray(gecmis.takeLast(6))).put("konusma", JSONArray(gecmis)).put("yonet_olur", true).put("resim_olur", true).put("telefon", telefonum()); if (a.notId > 0) e.put("not_id", a.notId); if (buluta) e.put("buluta", true); kisi?.let { e.put("kim", it) }
            fun git(b: Bitmap?) = ag.akis("ekran", e, b, d, { durumY.text = it }, { j ->
                secili = ""; if (a.beyinYok != 0L) { a.beyinYok = 0; cipleriKur() }
                if (j.optBoolean("yonet")) { adim(m, ArrayList(), sesle, 0, ""); return@akis }      // 1.0.9: soru sanılan iş; kullanıcının KENDİ sözüyle yapılır
                bitir(j.optString("cevap"), sesle, m); j.optString("resim").takeIf { it.isNotEmpty() }?.let { resimKoy(it) }
                if (j.optBoolean("bulut_sorulur")) { val s = cz.dugme("Bu sefer buluta sor", true) {}; s.setOnClickListener { akis.removeView(s); sor(m, sesle, true) }; akis.addView(s, LinearLayout.LayoutParams(-2, -2)); kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
                j.optJSONObject("not")?.optJSONArray("satirlar")?.let { r -> val s = cz.dugme("Geri al") {}; s.setOnClickListener { ag.yolla("geri", JSONObject().put("satirlar", r), null, { akis.removeView(s); durumY.text = "Geri alındı." }, { durumY.text = it }) }; akis.addView(s, LinearLayout.LayoutParams(-2, -2)) }
            }, { h -> if (d.get()) { mesgul = false; durD.visibility = View.GONE } else cevrimdisi(m, sesle, h) })
            if (Build.VERSION.SDK_INT >= 30 && !Komut.yasak(e.optString("paket"))) resimAl { b, _ -> if (!d.get()) git(b) } else git(null)
        }

        // ---- telefonu kullanma
        private fun yerel(k: Komut.Yerel): String = when (k.eylem) {
            "geri" -> { performGlobalAction(GLOBAL_ACTION_BACK); "Geri döndüm." }
            "ana" -> { performGlobalAction(GLOBAL_ACTION_HOME); "Ana ekrandayız." }
            "son" -> { performGlobalAction(GLOBAL_ACTION_RECENTS); "Açık uygulamalar." }
            "kaydir" -> if (kaydir(k.deger, EkranOku(this@EkranServisi))) "Kaydırdım." else "Burada kaydırılacak bir şey yok."
            "ac" -> uygulamaAc(k.deger) ?: "«${k.deger}» adında bir uygulama bulamadım."
            else -> ""
        }

        private fun adim(istek: String, yapilan: ArrayList<String>, sesle: Boolean, bos: Int, son: String) {
            val d = dur; if (d.get() || panel !== this) return
            if (yapilan.isEmpty() && (!a.beyin || !cevrimici())) { cevrimdisi(istek, sesle); return }
            durumY.text = if (yapilan.isEmpty()) "Ekrana bakıyorum…" else yapilan.last()
            val e = EkranOku(this@EkranServisi)
            val j = JSONObject().put("istek", istek).put("paket", e.paket).put("uygulama", e.uygulama).put("ogeler", e.ogelerJson()).put("yapilan", JSONArray(yapilan)).put("gecmis", JSONArray(gecmis.takeLast(6)))
            ag.akis("adim", j, null, d, { durumY.text = it }, { y ->
                val ey = y.optString("eylem")
                if (ey == "bitti" || ey == "sor") { bitir(y.optString("metin"), sesle, istek); if (ey == "sor" && sesle && !a.sohbet && dinle == null) ana.postDelayed({ if (panel === this && dinle == null && !mesgul) dinleBasla() }, 2500); return@akis }
                val o = e.ogeler.firstOrNull { it.n == y.optInt("n", -1) }; val ne = ozet(y, o)
                fun yap() {
                    if (d.get()) return
                    val iz = izi(e); val oldu = uygula(y, o, e); yapilan.add(if (oldu) ne else "$ne (olmadı)")
                    val b = if (oldu) 0 else bos + 1
                    if (b >= 3 || ne == son && yapilan.count { it == ne } >= 4) bitir("Olmadı: $ne. Buradan siz devam edin.", sesle, istek) else oturunca(if (oldu) iz else null, if (ey == "ac") 5000 else 1500, d) { adim(istek, yapilan, sesle, b, ne) }
                }
                if (y.optBoolean("onay") || (ey == "tikla" && Komut.riskli(o?.yazi ?: "", e.paket))) onaySor("$ne. Yapayım mı?", { yap() }, { bitir("Vazgeçtim, dokunmadım.", sesle, istek) }) else yap()
            }, { h -> if (yapilan.isEmpty() && !d.get()) cevrimdisi(istek, sesle, h) else { mesgul = false; durD.visibility = View.GONE; durumY.text = h } })
        }
        private fun izi(e: EkranOku) = e.paket + e.ogeler.size + "|" + e.yazi.hashCode()
        /** 1.0.9: önceden her adımdan sonra 1,1-2,2 sn körlemesine beklenirdi. Artık ekran değişip durulunca hemen sürer; en çok [enCok] ms. */
        private fun oturunca(eski: String?, enCok: Int, d: AtomicBoolean, f: () -> Unit) {
            val t0 = android.os.SystemClock.uptimeMillis(); var once = ""
            fun bak() {
                if (d.get() || panel !== this) return
                val simdi = izi(EkranOku(this@EkranServisi)); val gecti = android.os.SystemClock.uptimeMillis() - t0
                if (gecti >= enCok || simdi == once && (eski == null || simdi != eski) && gecti > 350) { f(); return }
                once = simdi; ana.postDelayed({ bak() }, 180)
            }
            ana.postDelayed({ bak() }, 220)
        }
        /** 1.0.43: arkasından yazılacaksa sayfanın durulması değil, yazı kutusunun çıkıp yerine oturması beklenir. Kutu görünmezse eski yol sürer. */
        private fun acilinca(p: String?, yazilacak: Boolean, eski: String?, enCok: Int, d: AtomicBoolean, f: () -> Unit) {
            if (p == null || !yazilacak || Komut.yasak(p)) { oturunca(eski, enCok, d, f); return }
            val t0 = android.os.SystemClock.uptimeMillis(); var yer: Rect? = null; var iz0 = -1; var izT = t0
            fun bak() { if (d.get() || panel !== this) return; val t = android.os.SystemClock.uptimeMillis(); val (say, o) = EkranOku.kutuAra(this@EkranServisi, p)
                if (o != null && o == yer || t - t0 > 5000) { f(); return }; yer = o
                if (o == null && say > 0) { if (say != iz0) { iz0 = say; izT = t } else if (t - izT > 700) { f(); return } }      // kutusuz sayfa duruldu
                ana.postDelayed({ bak() }, if (o != null) 70 else if (say == 0) 90 else 140) }
            ana.postDelayed({ bak() }, 60)
        }
        private fun ozet(y: JSONObject, o: EkranOku.Oge?) = when (y.optString("eylem")) { "tikla" -> "«${(o?.yazi ?: "").ifEmpty { "adsız düğme" }.take(50)}» düğmesine basıyorum"; "yaz" -> "«${y.optString("metin").take(60)}» yazıyorum" + if (y.optBoolean("gir")) " ve gönderiyorum" else ""; "kaydir" -> "Kaydırıyorum (${y.optString("yon")})"; "ac" -> "${y.optString("uygulama")} açılıyor"; "geri" -> "Geri dönüyorum"; "ana" -> "Ana ekrana dönüyorum"; else -> "Bekliyorum" }

        /** [soz]: «evet», «gönder» sözüyle de onaylanır. */
        private fun onaySor(m: String, evet: () -> Unit, hayir: () -> Unit, soz: String = "") {
            durumY.text = m; if (a.sesli) okuyucu?.oku(m)
            var s: LinearLayout? = null; s = cz.satir(cz.dugme("Evet, yap", true) { akis.removeView(s); if (soz.isNotEmpty()) { bekleyen = null; onayKutu = null; mesgul = true }; evet() }, cz.dugme("Hayır") { akis.removeView(s); if (soz.isNotEmpty()) { bekleyen = null; onayKutu = null }; hayir() }).apply { setPadding(0, cz.dp(4), 0, cz.dp(4)) }
            kay.visibility = View.VISIBLE; akis.addView(s); kay.post { kay.fullScroll(View.FOCUS_DOWN) }
            if (soz.isNotEmpty()) { mesgul = false; bekleyenHayir = soz; onayKutu = s; bekleyen = { akis.removeView(s); onayKutu = null; mesgul = true; evet() } }
        }
    }

    /** Tanımaya ipucu: komut sözleri, rehberdeki adlar, yüklü uygulamalar. Yalnız telefonun içinde kullanılır; on dakikada bir tazelenir. */
    private var ipucuSon: Pair<Long, com.bilgin.yaz.Ipucu>? = null
    private fun ipucu(): com.bilgin.yaz.Ipucu { val t = android.os.SystemClock.elapsedRealtime(); ipucuSon?.let { if (t - it.first < 600000) return it.second }
        val l = LinkedHashSet<String>()
        try { if (checkSelfPermission(Manifest.permission.READ_CONTACTS) == PackageManager.PERMISSION_GRANTED) for ((ad, _) in rehber().take(4000)) { val w = ad.split(Regex("[^\\p{L}]+")).filter { it.length > 2 }; w.take(3).forEach { l.add("$it*") }; if (w.size > 1) l.add(w.take(2).joinToString(" ") + "*") } } catch (_: Exception) {}
        try { uygulamalar().forEach { l.add(it.first + "*") } } catch (_: Exception) {}
        l.addAll(SesKaynagi.adIpucu())      // yabancı adlar, yarım ağırlıkla
        return com.bilgin.yaz.Ipucu(com.bilgin.yaz.Ipucu.KOMUT, l).also { ipucuSon = t to it } }
    private val niyet: com.bilgin.soz.Niyet? by lazy { try { com.bilgin.soz.Niyet(assets.open("egemen-niyet.bin")) } catch (e: Exception) { null } }
    /** Adı ve numarası olan rehber kayıtları (yalnız «… ara» denince okunur, hiçbir yere gönderilmez). */
    private fun rehber(): List<Pair<String, String>> { val l = ArrayList<Pair<String, String>>()
        try { val t = android.provider.ContactsContract.CommonDataKinds.Phone.CONTENT_URI
            contentResolver.query(t, arrayOf("display_name", "data1"), null, null, null)?.use { c -> while (c.moveToNext() && l.size < 20000) { val ad = c.getString(0) ?: continue; val no = c.getString(1) ?: continue; if (no.isNotBlank()) l.add(ad to no.trim()) } } } catch (_: Exception) {}
        val y = a.yakinlar; if (y.isEmpty()) return l; return l.map { x -> val s = y.filter { it.value == x }.keys; if (s.isEmpty()) x else "${x.first} (${s.joinToString(", ")})" to x.second } }
    /** Yapay zekâ telefonun hâlini bilsin: «pilim ne kadar», «sürümün kaç». */
    private fun telefonum(): JSONObject { val j = JSONObject().put("surum", try { Guncelleyici.surumum(this) } catch (e: Exception) { "" })
        try { val i = registerReceiver(null, android.content.IntentFilter(Intent.ACTION_BATTERY_CHANGED)); val d = i?.getIntExtra("level", -1) ?: -1; val t = i?.getIntExtra("scale", 100) ?: 100; if (d >= 0 && t > 0) j.put("pil", d * 100 / t).put("sarj", (i?.getIntExtra("plugged", 0) ?: 0) != 0) } catch (_: Exception) {}
        return j }
    private var buyuk: View? = null
    private fun resimBuyut(b: Bitmap) {
        at(buyuk); val yan = b.width > b.height && boy().first < boy().second
        val r = if (yan) Bitmap.createBitmap(b, 0, 0, b.width, b.height, android.graphics.Matrix().apply { postRotate(90f) }, true) else b
        val v = android.widget.ImageView(this).apply { setImageBitmap(r); setBackgroundColor(0xFF000000.toInt()); scaleType = android.widget.ImageView.ScaleType.FIT_CENTER; contentDescription = "Büyük resim, kapatmak için dokunun"; setOnClickListener { at(buyuk); buyuk = null } }
        buyuk = v; koy(v, lp(-1, -1, Gravity.CENTER))
    }

    /** 1.0.43: yüklü uygulamaların adları bellekte durur (her sözde birkaç kez baştan okunuyordu); uygulama kurulup silinince ya da on dakikada bir tazelenir. */
    @Volatile private var uygSon: Triple<Int, Long, List<Pair<String, String>>>? = null
    private fun uygulamalar(): List<Pair<String, String>> { val pm = packageManager; val t = android.os.SystemClock.elapsedRealtime(); val s = try { if (Build.VERSION.SDK_INT >= 26) pm.getChangedPackages(0)?.sequenceNumber ?: 0 else 0 } catch (_: Exception) { 0 }
        uygSon?.let { if (it.first == s && t - it.second < 600000) return it.third }
        return pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0).map { it.loadLabel(pm).toString() to it.activityInfo.packageName }.also { uygSon = Triple(s, t, it) } }
    private fun uygulamaAc(ad: String): String? {
        val pm = packageManager; val l = uygulamalar()
        val u = Komut.uygulama(ad, l) ?: return null; val i = pm.getLaunchIntentForPackage(u.second) ?: return null
        startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return u.first + " açıldı."
    }

    /** Adresi kendi uygulamasında, yoksa tarayıcıda açar. */
    private fun adresAc(x: com.bilgin.soz.Zincir.Adim.Adres): String? { val u = android.net.Uri.parse(x.uri); for (p in x.paket + null) { if (p == null && u.scheme !in listOf("https", "http", "geo")) continue; if (p == null) return if (Tarayici.ac(this, u)) x.soz else null; try { startActivity(Intent(Intent.ACTION_VIEW, u).setPackage(p).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return x.soz } catch (_: Exception) {} }; return null }
    /** Müzik uygulamasının kendi «ara ve çal» yolu; kurulu değilse null. */
    private fun cal(x: com.bilgin.soz.Zincir.Adim.Cal): String? { for ((p, ad) in if (x.paket.isNotEmpty()) listOf(x.paket to x.ad) else listOf("com.spotify.music" to "Spotify", "com.google.android.apps.youtube.music" to "YouTube Music")) { if (packageManager.getLaunchIntentForPackage(p) == null) continue
        try { startActivity(Intent("android.media.action.MEDIA_PLAY_FROM_SEARCH").setPackage(p).putExtra("android.intent.extra.focus", "vnd.android.cursor.item/*").putExtra(android.app.SearchManager.QUERY, x.aranan).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return "$ad'da «${x.aranan}» çalınıyor." } catch (_: Exception) {} }; return null }
    /** Arama sayfasını doğrudan açar (uygulaması varsa onda). */
    private fun araAc(k: Komut.Ara): String? {
        val q = android.net.Uri.encode(k.aranan)
        val (ad, adresler) = when (k.yer) {
            "youtube" -> "YouTube'da" to listOf("com.google.android.youtube" to "https://www.youtube.com/results?search_query=$q", null to "https://www.youtube.com/results?search_query=$q")
            "harita" -> "Haritada" to listOf("com.google.android.apps.maps" to "geo:0,0?q=$q", null to "https://www.google.com/maps/search/?api=1&query=$q")
            "play" -> "Play Store'da" to listOf("com.android.vending" to "market://search?q=$q")
            "ara" -> com.bilgin.soz.AramaYeri.al(a.aramaYeri).let { y -> y.de to listOf(null to y.adres.replace("%s", q)) }
            else -> "Google'da" to listOf(null to "https://www.google.com/search?q=$q")
        }
        for ((p, u) in adresler) if (p == null) { if (Tarayici.ac(this, android.net.Uri.parse(u))) return "$ad «${k.aranan}» arandı." } else try { startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse(u)).setPackage(p).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return "$ad «${k.aranan}» arandı." } catch (_: Exception) {}
        return null
    }

    private fun kaydir(yon: String, e: EkranOku): Boolean {
        val ileri = yon == "asagi" || yon == "saga"; val yatay = yon == "saga" || yon == "sola"
        val (g, y) = boy()
        if (!yatay) e.kaydirilan.maxByOrNull { it.second }?.first?.let { n -> if (n.performAction(if (ileri) AccessibilityNodeInfo.ACTION_SCROLL_FORWARD else AccessibilityNodeInfo.ACTION_SCROLL_BACKWARD)) return true }
        val p = Path(); val o = g / 2f; val a1 = .68f; val b1 = .30f
        if (yatay) { p.moveTo(g * (if (ileri) .85f else .15f), y * .5f); p.lineTo(g * (if (ileri) .15f else .85f), y * .5f) } else { p.moveTo(o, y * (if (ileri) a1 else b1)); p.lineTo(o, y * (if (ileri) b1 else a1)) }
        panel?.kok?.let { gecir(it, 700) }
        return dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(p, 0, 260)).build(), null, null)
    }

    /** Hareket kendi penceremize denk gelirse alta geçsin diye pencere kısa süre dokunulmaz yapılır. */
    private fun gecir(v: View, ms: Long) { val p = v.layoutParams as? LP ?: return; p.flags = p.flags or LP.FLAG_NOT_TOUCHABLE; try { wm.updateViewLayout(v, p) } catch (_: Exception) {}; ana.postDelayed({ p.flags = p.flags and LP.FLAG_NOT_TOUCHABLE.inv(); try { wm.updateViewLayout(v, p) } catch (_: Exception) {} }, ms) }

    private fun uygula(y: JSONObject, o: EkranOku.Oge?, e: EkranOku): Boolean = when (y.optString("eylem")) {
        "geri" -> performGlobalAction(GLOBAL_ACTION_BACK)
        "ana" -> performGlobalAction(GLOBAL_ACTION_HOME)
        "ac" -> uygulamaAc(y.optString("uygulama")) != null
        "kaydir" -> kaydir(y.optString("yon"), e)
        "bekle" -> true
        "tikla" -> if (o == null || o.sifre || Komut.yasak(e.paket)) false else if (o.dugum.performAction(AccessibilityNodeInfo.ACTION_CLICK)) true else {
            panel?.kok?.let { gecir(it, 400) }
            val r = Rect(o.yer); val (g, h) = boy(); r.intersect(0, 0, g, h)
            dispatchGesture(GestureDescription.Builder().addStroke(GestureDescription.StrokeDescription(Path().apply { moveTo(r.exactCenterX(), r.exactCenterY()) }, 0, 60)).build(), null, null)
        }
        "yaz" -> if (o == null || o.sifre || !o.yaz || Komut.yasak(e.paket)) false else {
            o.dugum.performAction(AccessibilityNodeInfo.ACTION_FOCUS)
            val t = o.dugum.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, y.optString("metin")) })
            if (t && y.optBoolean("gir") && Build.VERSION.SDK_INT >= 30) ana.postDelayed({ o.dugum.refresh(); o.dugum.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id) }, 350)
            t
        }
        else -> false
    }

    /** Yalnız deneme kabuğu: söz panele yazılmış gibi verilir. */
    /** Deneme kabuğu: servisin bildirdiği boy, kullanılan boy, dönüklük. */
    fun denemeBoy() = (if (Build.VERSION.SDK_INT >= 30) wm.maximumWindowMetrics.bounds.toShortString() else "") + " kullanilan " + boy() + " donuk " + donuk
    /** Notun içinden: çıkarılacak iş yoksa false. */
    fun islereAyir(m: String): Boolean { if (com.bilgin.soz.Ayikla.oneri(m, com.bilgin.soz.An.simdi()).isEmpty()) return false; if (panel?.kucuk != true) panelAc(kucuk = true); return panel?.ayiklaNot(m) == true }
    fun denemeSoz(m0: String) { if (!packageName.endsWith(".deneme")) return; val m = m0.removePrefix("KUCUK "); if (m != m0 && panel?.kucuk != true || panel == null) panelAc(kucuk = m != m0); if (m.startsWith("FIYAT ")) { panel?.denemeFiyat(m.split(" ", limit = 3)); return }; if (m == "DINLE") panel?.dinleBasla() else panel?.gonder(m) }

    /** Deneme için: açık olan kendi pencerelerimizdeki yazılar ve yerleri. */
    fun dokum(): String { val a_ = JSONArray(); fun g(v: View) { if (!v.isShown) return; val m = (v.contentDescription ?: (v as? TextView)?.text ?: "").toString(); if (m.isNotEmpty()) { val o = IntArray(2); v.getLocationOnScreen(o); a_.put(JSONObject().put("m", m).put("t", (v as? TextView)?.text?.toString() ?: "").put("x", o[0] + v.width / 2).put("y", o[1] + v.height / 2)) }; if (v is ViewGroup) for (i in 0 until v.childCount) g(v.getChildAt(i)) }
        listOfNotNull(uyari, cizgi, halka, menu, cip, izCubuk, sec, secCubuk, kalem, kalemCubuk, panel?.kok, buyuk, yazMik?.gorunum, mikYazi, mikCarpi, mikMenu).forEach { g(it) }; return a_.toString() }

    companion object { @Volatile var BU: EkranServisi? = null; private set
        fun acik(c: Context): Boolean = BU != null || (android.provider.Settings.Secure.getString(c.contentResolver, "enabled_accessibility_services") ?: "").contains(c.packageName + "/" + EkranServisi::class.java.name)
    }
}
