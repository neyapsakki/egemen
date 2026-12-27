package com.bilgin.egemen.ekran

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

    override fun onServiceConnected() {
        a = Ayar(this); ag = DepoAg(a); var sonBag = 0L; ag.baglaniyor = { m -> val t = System.currentTimeMillis(); if (t - sonBag > 15000) { sonBag = t; bildir(m) } }; cz = Cizer(this); wm = getSystemService(WINDOW_SERVICE) as WindowManager
        KutuYazi.ogrenilen = a.solukYazilar; a.izle(this); BU = this; halkaKur(); ana.postDelayed(bakici, 60000); ekraniDinle(); hatirlatBak(); yazSor(800)
    }
    /** 1.0.15: hatırlatmalar 5 dakikada bir telefona alınır; söylendiği anda ayrıca hemen alınır (bitir). */
    private fun hatirlatBak() { if (BU !== this) return; Hatirlat.kur(this); Hatirlat.esitle(this); com.bilgin.defter.Esitleme.kur(this); com.bilgin.defter.Esitleme.simdi(this); ana.postDelayed({ hatirlatBak() }, 300000) }
    /** Yeni sürüme bakar. «Kendiliğinden güncellensin» açıksa ekran kapalıyken sessizce kurar; kapalıysa ya da telefon dokunuş isterse bir kez haber verir. */
    private fun surumeBak() {
        if (BU !== this) return
        otoGuncelle(); if (a.yazMik) SesModeli.oto(this); Kafa.oto(this); SesKaynagi.hazirla(this)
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
        ekranDinle = object : android.content.BroadcastReceiver() { override fun onReceive(c: android.content.Context, i: Intent) { ana.removeCallbacks(otoci); if (i.action == Intent.ACTION_SCREEN_OFF) {
            // 1.0.18: telefon uyuyunca bekleme sayacı da duruyordu (kendiliğinden güncelleme gecikirdi); sırası geldiyse 75 saniye uyanık tutulur
            if (Guncelleyici.oto(c) && System.currentTimeMillis() - c.getSharedPreferences("guncelle", 0).getLong("oto_t", 0) > OtoKural.ARA) try { (c.getSystemService(POWER_SERVICE) as android.os.PowerManager).newWakeLock(android.os.PowerManager.PARTIAL_WAKE_LOCK, "egemen:oto").acquire(75000) } catch (_: Exception) {}
            ana.postDelayed(otoci, 60000) } else { if (i.action == Intent.ACTION_SCREEN_ON) surumeBak(); if (a.yazMik) yazSor(400) } } }
        registerReceiver(ekranDinle, android.content.IntentFilter().apply { addAction(Intent.ACTION_SCREEN_OFF); addAction(Intent.ACTION_USER_PRESENT); addAction(Intent.ACTION_SCREEN_ON) })
    }
    override fun onUnbind(i: Intent?): Boolean { BU = null; ana.removeCallbacks(bakici); ana.removeCallbacks(otoci); try { ekranDinle?.let { unregisterReceiver(it) } } catch (_: Exception) {}; ekranDinle = null; hepsiniKapat(); at(halka); halka = null; okuyucu?.kapat(); try { a.birak(this) } catch (_: Exception) {}; return super.onUnbind(i) }
    override fun onInterrupt() {}
    override fun onSharedPreferenceChanged(p: SharedPreferences?, k: String?) { if (k == "dugme") { if (a.dugme) halkaKur() else { at(halka); halka = null } }; if (k == "yaz_mik" && !a.yazMik) yazMik?.kapat(); if (k == "mik_boy") { yazMik?.kapat(); yazMik = null } }
    private var yogunluk = 0
    /** Ekran döndü: pencereler o anda kaldırılmaz (kaldırılınca bazı telefonlarda yeni açılanlar yan kalıyor); dönüş bitince yerleri yeniden hesaplanır. */
    override fun onConfigurationChanged(c: Configuration) { super.onConfigurationChanged(c); if (yogunluk != 0 && yogunluk != c.densityDpi) { yogunluk = c.densityDpi; hepsiniKapat(); at(halka); halka = null; cz = Cizer(this); halkaKur(); return }; yogunluk = c.densityDpi; ana.removeCallbacks(dondu); ana.postDelayed(dondu, 700) }
    private val dondu = Runnable { if (BU === this) { menuKapat(); mikMenuKapat(); if (sec != null) secKapat(); if (kalem != null) kalemKapat(); halkaYer(); mikKoy(); yonBak(0) } }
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
    private fun hepsiniKapat() { yazMik?.kapat(); yazMik = null; menuKapat(); cipKapat(); secKapat(); kalemKapat(); panel?.kapat() }
    fun bildir(m: String) = Toast.makeText(this, m, Toast.LENGTH_LONG).show()
    /** Ekranın o anki gerçek boyu. 1.0.26: servis, telefon yan çevrilip düzeldikten sonra eski (yan) boyu bildirebiliyor; mikrofon o boya göre konunca ekranın dışına çıkıyordu.
     *  Bu yüzden önce ekranda gerçekten duran pencerelere bakılır. */
    private fun boy(): Pair<Int, Int> { val b = if (Build.VERSION.SDK_INT >= 30) wm.maximumWindowMetrics.bounds.let { it.width() to it.height() } else android.graphics.Point().let { @Suppress("DEPRECATION") wm.defaultDisplay.getRealSize(it); it.x to it.y }
        val g = try { val r = Rect(); var en = 0; var yk = 0; for (w in windows) { if (w.type == android.view.accessibility.AccessibilityWindowInfo.TYPE_ACCESSIBILITY_OVERLAY) continue; w.getBoundsInScreen(r); en = maxOf(en, r.right); yk = maxOf(yk, r.bottom) }; en to yk } catch (_: Exception) { 0 to 0 }
        return com.bilgin.yaz.MikrofonYeri.ekran(b.first, b.second, g.first, g.second) }

    // ------------------------------------------------------------------ kenar düğmesi
    /** Güç düğmesi / köşe hareketi: önceki uygulama öne dönünce kenar düğmesine basılı tutulmuş gibi dinler. */
    fun asistan(): Boolean { ana.postDelayed({ if (BU === this) { if (panel == null) panelAc(); panel?.asistan() } }, 260); return true }
    private fun halkaKur() {
        if (halka != null || !a.dugme) return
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
    private fun menuAc() {
        cipKapat(); val s = cz.sutun().apply { background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(8), cz.dp(8), cz.dp(8), cz.dp(8)) }
        fun ek(m: String, ac: String, f: () -> Unit) = s.addView(cz.sutun().apply {
            setPadding(cz.dp(12), cz.dp(8), cz.dp(12), cz.dp(8)); isClickable = true; background = cz.kutu(Color.TRANSPARENT, 10); contentDescription = m
            addView(cz.yazi(m, 16f)); addView(cz.yazi(ac, 12f, R_.SOLUK)); setOnClickListener { menuKapat(); f() }
        }, LinearLayout.LayoutParams(cz.dp(228), -2))
        ek("Konuş / sor", "Düğmeye basılı tutunca hemen dinler") { panelAc() }
        ek("Yazı seç", "Resmin, videonun içindeki yazı da olur") { secAc() }
        ek("Kalem", "Ekranın üstüne yazın, çizin") { kalemAc() }
        ek("Notlarım", "Notlar ve hatırlatmalar") { evAc("notlar") }
        ek("Ayarlar", "Mikrofon, ses, kenar düğmesi") { startActivity(Intent(this, AyarActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)) }
        val h = halkaLp ?: return; val (_, yuk) = boy()
        s.setOnTouchListener { _, e -> if (e.action == MotionEvent.ACTION_OUTSIDE) menuKapat(); false }
        menu = s; koy(s, lp(-2, -2, Gravity.TOP or (if (a.sagda) Gravity.END else Gravity.START), LP.FLAG_WATCH_OUTSIDE_TOUCH).apply { x = cz.dp(54); y = (halkaNokta(boy().first, yuk).second - cz.dp(70)).coerceIn(cz.dp(30), maxOf(cz.dp(30), yuk - cz.dp(420))) })
    }
    fun evAc(ne: String, k: String? = null) = startActivity(Intent(this, EvActivity::class.java).putExtra("ac", ne).putExtra("k", k).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
    /** 1.0.26: Egemen'in not sayfasındaki mikrofon düğmesi: klavye açılınca kendiliğinden dinlemeye başlar. */
    private var konusSon = 0L
    fun konusBekle() { if (yazMik?.is_?.suruyor == true) { yazMik?.gorunum?.performClick(); return }; konusSon = android.os.SystemClock.uptimeMillis() + 5000; fun bak() { if (konusSon == 0L || android.os.SystemClock.uptimeMillis() > konusSon) return; yazDenetle(); ana.postDelayed({ bak() }, 250) }; bak() }

    // ------------------------------------------------------------------ ekran resmi (kendi düğmelerimiz görünmeden)
    private fun resimAl(cizimKalsin: Boolean = false, f: (Bitmap?, String) -> Unit) {
        if (Build.VERSION.SDK_INT < 30) { f(null, "Bu Android sürümünde ekran resmi alınamıyor (Android 11 gerekir)."); return }
        val gz = listOfNotNull(halka, menu, cip, yazMik?.gorunum, mikYazi, mikMenu, panel?.kok, kalemCubuk, if (cizimKalsin) null else kalem); gz.forEach { it.visibility = View.INVISIBLE }
        fun bit(b: Bitmap?, h: String) { gz.forEach { it.visibility = View.VISIBLE }; f(b, h) }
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
        cip = s; koy(s, lp(-2, -2, Gravity.TOP or Gravity.CENTER_HORIZONTAL).apply { y = cz.dp(64) })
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
        override val imlec: Int get() = n.textSelectionStart.let { if (it in 0..metin.length) it else metin.length }
        override fun yaz(metin: String, imlec: Int): Boolean {
            if (!n.performAction(AccessibilityNodeInfo.ACTION_SET_TEXT, Bundle().apply { putCharSequence(AccessibilityNodeInfo.ACTION_ARGUMENT_SET_TEXT_CHARSEQUENCE, metin) })) return false
            yazdigim = metin.ifEmpty { null }
            n.performAction(AccessibilityNodeInfo.ACTION_SET_SELECTION, Bundle().apply { putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_START_INT, imlec); putInt(AccessibilityNodeInfo.ACTION_ARGUMENT_SELECTION_END_INT, imlec) }); return true
        }
        override fun soluk(yazi: String) { val k = KutuYazi.anahtar(yazi); if (k.length >= 4) { a.solukGor(k); KutuYazi.ogrenilen = a.solukYazilar; bakildi = false; if (packageName.endsWith(".deneme")) android.util.Log.d("EgemenYaz", "soluk «$k» ${k in KutuYazi.ogrenilen}") } }
        override fun ayniMi(o: YazMikrofonu.Alan) = o is DugumAlan && o.n == n
    }
    private fun baskaKutu(n: AccessibilityNodeInfo): AccessibilityNodeInfo? = try { findFocus(AccessibilityNodeInfo.FOCUS_INPUT)?.takeIf { it.isEditable && it.isFocused && it != n } } catch (_: Exception) { null }
    /** Mikrofona basıldı, odakta kutu yok: öndeki uygulamanın yazı yeri klavye açılmadan seçilir. Şifre kutusuna ve korunan uygulamaya dokunulmaz. Yer yoksa Egemen dinler. */
    private fun yerBul(sonra: (YazMikrofonu.Alan?) -> Unit) {
        val e = EkranOku(this); val o = if (Komut.yasak(e.paket) || YAZMA_PAKET.containsMatchIn(e.paket.lowercase())) null else e.ogeler.filter { it.yaz && !it.sifre && !korunan(it.dugum) }.maxByOrNull { it.yer.bottom }
        if (o == null) { sonra(null); asistan(); return }
        o.dugum.performAction(AccessibilityNodeInfo.ACTION_FOCUS)
        ana.postDelayed({ if (BU === this) { val a = DugumAlan(o.dugum); if (a.tazele()) sonra(a) else { o.dugum.performAction(AccessibilityNodeInfo.ACTION_CLICK); ana.postDelayed({ if (BU === this) (yazAlani() ?: DugumAlan(o.dugum).takeIf { it.surer() }).let { x -> sonra(x); if (x == null) asistan() } }, 700) } } }, 180)
    }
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
        if (BU !== this) return
        val konus = android.os.SystemClock.uptimeMillis() < konusSon; val acikMi = (a.yazMik || konus || yazMik?.is_?.suruyor == true) && (a.bagli || SesModeli.hazirMi(this)) && panel == null && sec == null && kalem == null && !Giris.dinliyor
        val ust = if (acikMi) klavyeUst() else null
        val hep = acikMi && ust == null && hepMi()
        if (ust == null && !hep && yazMik?.acik != true) { if (mikYazi != null) { at(mikYazi); mikYazi = null; mikYaziLp = null }; return }
        val m = yazMik ?: YazMikrofonu(this, cz, { yazAlani() }, mikCerceve, { g -> sesYolu(g) }, { p -> mikrofonAc(p) },
            { if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED) true else { startActivity(Intent(this, AyarActivity::class.java).putExtra("mikrofon", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); false } },
            { kopyala(it) }, { s -> yerBul(s) }).also { yazMik = it }
        val kutu = try { if (ust != null) odakKutu() else if (hep) findFocus(AccessibilityNodeInfo.FOCUS_INPUT) else null } catch (e: Exception) { null }
        val uygunsuz = kutu != null && try { korunan(kutu) || gizliMi(kutu.packageName) } catch (e: Exception) { false }
        if (a.mikHep && a.yazMik && acikMi && !uygunsuz && (hep || ust != null && !EvActivity.onde)) m.hepAcik() else m.denetle((ust != null || m.is_?.suruyor == true) && !uygunsuz, kesin = uygunsuz || !acikMi)
        if (m.acik && (ust != null || hep) && !mikTasiniyor) { if (ust != null) mikUst = ust; mikKoy(); engelBak() }      // klavye büyüyüp küçülünce yanında kalır
        if (konus && m.acik && kutu?.packageName == packageName) { konusSon = 0; if (m.is_?.suruyor != true) m.gorunum?.performClick() }
        m.gorunum?.visibility = if (EvActivity.notAcik && kutu?.packageName == packageName && m.is_?.suruyor != true) View.INVISIBLE else View.VISIBLE      // not sayfasının kendi mikrofon düğmesi var
        m.gorunum?.alpha = if (hep && m.is_?.suruyor != true) .8f else 1f
        if (m.acik && !(hep && m.is_?.suruyor != true)) yazSor(if (m.bekliyor) 250 else 700)      // boşta beklerken yoklama yok (pil): ekran değişince Android haber verir
             // düğme görünürken klavyenin kapanması izlenir
    }
    private fun gizliMi(p: CharSequence?) = p != null && p.toString() in a.mikGizli

    // ---------------- 1.0.22: mikrofonun yeri (kullanıcı sürükler), yanındaki yazı, basılı tutunca küçük menü
    private var mikUst = 0; private var mikLp: LP? = null; private var mikTasiniyor = false; private var mikBas = 0 to 0; private var mikYazi: TextView? = null; private var mikYaziLp: LP? = null; private var mikMenu: View? = null
    private fun mikBoy() = cz.dp(a.mikBoy)
    private fun yatay() = boy().let { it.first > it.second }
    private fun mikYeri(): Pair<Int, Int> { val (g, y) = boy(); val (x, u) = com.bilgin.yaz.MikrofonYeri.koy(com.bilgin.yaz.MikrofonYeri.coz(a.mikYer(yatay())), g, y, mikUst, mikBoy(), cz.y, cz.dp(30)); return if (u + mikBoy() / 2 > mikUst) x to u else com.bilgin.yaz.MikrofonYeri.kac(x, u, mikBoy(), engel + listOfNotNull(halka?.let { val b = cz.dp(46); val (hx, hy) = halkaNokta(g, y); com.bilgin.yaz.MikrofonYeri.Alan(hx, hy, hx + b, hy + b) }), g, cz.dp(30), cz.dp(6), cz.dp(260)) }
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
    private val mikCerceve = object : YazMikrofonu.Cerceve {
        override fun ac(dugme: View) { engel = emptyList(); engelZaman = 0; mikUst = klavyeUst() ?: (if (mikUst > 0 && !yatay()) mikUst else boy().second * 62 / 100); val (x, y) = mikYeri(); mikTasiniyor = false; mikSol = x; mikUs = y; mikLp = lp(mikBoy(), mikBoy(), ek = LP.FLAG_LAYOUT_NO_LIMITS).also { it.title = "EgemenMik"; yerlestir(it, dugme, x, y); koy(dugme, it) }; yonBak(0) }
        override fun kapat(dugme: View) { mikMenuKapat(); at(dugme); mikLp = null; mikTasiniyor = false }
        override fun yazi(m: String) {
            if (m.isEmpty() || donuk != 0 || yazMik?.acik != true) { at(mikYazi); mikYazi = null; mikYaziLp = null; return }
            mikYazi?.let { it.text = m; mikYaziKoy(); return }
            val t = cz.yazi(m, 13f).apply { maxLines = 1; background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(12), cz.dp(7), cz.dp(12), cz.dp(7)) }; mikYazi = t
            mikYaziLp = lp(-2, -2, ek = LP.FLAG_NOT_TOUCHABLE).also { it.title = "EgemenMikYazi" }; mikYaziKoy(); koy(t, mikYaziLp!!)
        }
        override fun degdi(x: Int, y: Int) { val p = mikLp ?: return; val (g, b) = boy(); val yn = com.bilgin.yaz.MikrofonYeri.yon(p.x + p.width / 2, p.y + p.height / 2, x, y, g, b, p.width * 3 / 4) ?: return; if (yn != donuk) { donuk = yn; ana.postDelayed({ if (!mikTasiniyor) { halkaYer(); mikKoy() } }, 400) } }
        override fun surukle(dx: Int, dy: Int) { val v = yazMik?.gorunum ?: return; val p = mikLp ?: return; if (!mikTasiniyor) { mikTasiniyor = true; mikBas = mikSol to mikUs; mikMenuKapat() }
            val (g, y) = boy(); val b = mikBoy(); mikSol = (mikBas.first + dx).coerceIn(0, maxOf(0, g - b)); mikUs = (mikBas.second + dy).coerceIn(cz.dp(30), maxOf(cz.dp(30), y - b)); if (yerlestir(p, v, mikSol, mikUs)) try { wm.updateViewLayout(v, p) } catch (_: Exception) {}; mikYaziKoy() }
        override fun birak() { val p = mikLp ?: return; mikTasiniyor = false; klavyeUst()?.let { mikUst = it }; a.mikYerYaz(yatay(), com.bilgin.yaz.MikrofonYeri.yaz(com.bilgin.yaz.MikrofonYeri.oku(mikSol, mikUs, boy().first, mikUst, mikBoy(), cz.y))); mikKoy(); engelZaman = 0; engelBak() }
        override fun menu() = mikMenuAc()
    }
    /** Ayarlardaki «Yerini başa al»: düğme baştan kurulur. */
    fun mikrofonuYenile() { donuk = 0; listedeYok = false; yazMik?.kapat(); yazMik = null; halkaYer(); yazSor() }
    private fun mikMenuKapat() { at(mikMenu); mikMenu = null }
    private fun mikMenuAc() {
        mikMenuKapat(); val p = mikLp ?: return; val pk = try { (odakKutu() ?: rootInActiveWindow)?.packageName?.toString() } catch (e: Exception) { null }
        val s = cz.sutun().apply { background = cz.kutu(R_.ZEMIN, 16, R_.KENAR); setPadding(cz.dp(6), cz.dp(6), cz.dp(6), cz.dp(6)) }
        fun ek(m: String, f: () -> Unit) = s.addView(cz.dugme(m) { mikMenuKapat(); f() }.apply { background = null; gravity = Gravity.CENTER_VERTICAL }, LinearLayout.LayoutParams(-1, -2))
        s.addView(cz.yazi("Sürükleyip istediğiniz yere bırakın", 12.5f, R_.SOLUK).apply { setPadding(cz.dp(13), cz.dp(6), cz.dp(13), cz.dp(4)) })
        ek("Yerini başa al") { a.mikYerSil(); mikKoy() }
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
    private fun sesYolu(g: com.bilgin.yaz.DepoBaglansi.GeriCagri) = SesKaynagi.yol(this, a, ana, g) { yazMik?.yerel = true }
    private fun mikrofonAc(p: (ByteArray) -> Unit) = SesKaynagi.mikrofon(this, p)

    override fun onAccessibilityEvent(e: AccessibilityEvent) {
        if (e.eventType == AccessibilityEvent.TYPE_WINDOWS_CHANGED || e.eventType == AccessibilityEvent.TYPE_VIEW_FOCUSED) { if (a.yazMik) yazSor(); return }
        if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) { if (a.yazMik) yazSor() }
        if (e.eventType == AccessibilityEvent.TYPE_WINDOW_STATE_CHANGED) { if (e.packageName != packageName && sec == null) secSon = ""; return }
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
            val d = cz.satir(cz.dugme("Nota gönder", true, f = al { y -> secKapat(); notaGonder(y, null, e) }), cz.dugme("Kopyala", f = al { y -> secKapat(); kopyala(y) }), cz.dugme("Sor", f = al { y -> secKapat(); panelAc(y) }),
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
    fun panelAc(secili: String = "") { menuKapat(); cipKapat(); secKapat(); kalemKapat(); panel?.kapat(); if (okuyucu == null) okuyucu = Okuyucu(this); panel = Panel(secili).also { it.ac() } }

    inner class Panel(private var secili: String) {
        lateinit var kok: LinearLayout; private lateinit var p: LP
        private val gecmis = ArrayList<JSONObject>(); private lateinit var akis: LinearLayout; private lateinit var kay: ScrollView
        private lateinit var giris: EditText; private lateinit var mik: MikDugme; private lateinit var durumY: TextView; private lateinit var durD: TextView
        private var dinle: Dinleyici? = null; private var dur = AtomicBoolean(false); private var kisi: JSONObject? = null; private var mesgul = false

        fun ac() {
            val g = boy()
            akis = cz.sutun(); kay = ScrollView(this@EkranServisi).apply { addView(akis); isVerticalFadingEdgeEnabled = true; visibility = View.GONE }
            durumY = cz.yazi(if (secili.isEmpty()) "Ne yapayım?" else "Seçtiğiniz yazı bende. Ne yapayım?", 13f, R_.SOLUK).apply { setPadding(cz.dp(4), 0, cz.dp(4), cz.dp(6)); contentDescription = "Durum" }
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
            val alt = LinearLayout(this@EkranServisi).apply { gravity = Gravity.CENTER_VERTICAL; addView(mik, LinearLayout.LayoutParams(cz.dp(58), cz.dp(58))); addView(giris, LinearLayout.LayoutParams(0, -2, 1f).apply { leftMargin = cz.dp(4); rightMargin = cz.dp(8) }); addView(cz.dugme("Gönder", true) { yolla() }) }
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
        fun kapat() { durdur(); at(kok); panel = null; halkaGor(); if (a.yazMik) yazSor() }
        private fun durdur() { kuyruk.clear(); dur.set(true); dinle?.dur(); okuyucu?.sus(); mesgul = false; durD.visibility = View.GONE; durumY.text = "Durduruldu." }
        private fun yolla() { val m = giris.text.toString().trim(); if (m.isEmpty()) return; giris.setText(""); odak(false); kisi = null; gonder(m) }

        private fun balon(m: String, ben: Boolean): TextView {
            kay.visibility = View.VISIBLE
            val t = cz.yazi(m, 15f, if (ben) R_.SOLUK else R_.YAZI).apply { setPadding(cz.dp(6), cz.dp(4), cz.dp(6), cz.dp(6)); setTextIsSelectable(false); setLineSpacing(0f, 1.15f); if (!ben) { contentDescription = "Cevap: $m"; setOnClickListener { kopyala(m) } } }
            akis.addView(t); val en = boy().second * 38 / 100
            kay.post { kay.layoutParams = kay.layoutParams.apply { height = if (akis.height > en) en else -2 }; kay.post { kay.smoothScrollTo(0, t.top) } }
            return t
        }

        // ---- ses
        /** Hareket yinelenirse dinleme biter (kullanıcı «sustum» demiş olur). */
        fun asistan() { if (dinle != null) dinle?.dur() else dinleBasla() }
        fun dinleBasla(beklemeSn: Int = 8) {
            if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) { startActivity(Intent(this@EkranServisi, AyarActivity::class.java).putExtra("mikrofon", true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return }
            okuyucu?.sus(); odak(false); mik.zemin(R_.DINLE); durumY.text = ""      // 1.0.33: «Dinliyorum» yazısı yok, düğmenin rengi yeter
            var tel: com.bilgin.yaz.SesYolu.Tanima? = null; val yerel = SesModeli.hazirMi(this@EkranServisi)      // 1.0.24: söz telefonda yazıya dökülür; işi telefon biliyorsa internete hiç çıkılmaz
            sesBirak = false; var sonCanli = ""; if (yerel) SesModeli.arka { tel = SesModeli.ac(this@EkranServisi, ipucu()) }
            dinle = Dinleyici({ s -> mik.seviye(s) }, dosya = if (packageName.endsWith(".deneme")) java.io.File(filesDir, "soz.pcm").takeIf { it.exists() } else null, parca = if (!yerel) null else { b -> SesModeli.arka { tel?.ses(b)?.let { y -> if (y.isNotBlank() && y != sonCanli) { sonCanli = y; dinle?.duyuldu(); ana.post { if (dinle != null && panel === this) durumY.text = y } } } } }) { ses, h ->
                dinle = null; mik.zemin(R_.VURGU)
                if (panel !== this || ses == null || sesBirak) { SesModeli.arka { tel?.kapat() }; if (panel === this && !sesBirak) durumY.text = h.ifEmpty { "Bir şey duymadım." }; return@Dinleyici }
                if (yerel) { val d = AtomicBoolean(false); dur = d
                    SesModeli.arka { val m = try { val x = tel; if (x == null) "" else { val c = x.bitir(); com.bilgin.soz.Isler.duyus(x.iyilestir { d.get() } ?: c) } } catch (e: Exception) { "" }.trim(); tel?.kapat()
                        ana.post { if (panel === this && !d.get()) { if (m.isNotEmpty() && cevrimici() && yazili(m)) sunucuyaCevir(ses, m, if (zincir(m)?.any { it is com.bilgin.soz.Zincir.Adim.Yaz } == false) 2500 else 4000) else if (m.isNotEmpty() && (!cevrimici() || telefonBilir(m))) gonder(m, true) else if (cevrimici()) sunucuyaCevir(ses, m) else durumY.text = "Anlayamadım, bir daha söyler misiniz?" } } }
                } else sunucuyaCevir(ses, "")
            }.also { it.basla(beklemeSn) }
        }
        private var yalniz = false      // Sunucu denendi, olmadı: yeniden ona gönderilmez
        private fun cevrimici() = !yalniz && a.bagli && SesModeli.internetVar(this@EkranServisi)
        /** [yedek]: telefonun kendi yazdığı; bilgisayara ulaşılamazsa onunla sürer. */
        /** Not, mesaj ve «oraya … yaz» gibi, sözün kendisi yazıya geçecek işler: internet varsa daha doğru yazan Sunucu'ya da okutulur, 4 saniyede gelmezse telefonunkiyle sürülür. */
        private fun yazili(m: String): Boolean { val z = zincir(m); if (z != null) return z.any { it is com.bilgin.soz.Zincir.Adim.Yaz || it is com.bilgin.soz.Zincir.Adim.Cal || it is com.bilgin.soz.Zincir.Adim.Adres || it is com.bilgin.soz.Zincir.Adim.Yerel && it.k is Komut.Ara || it is com.bilgin.soz.Zincir.Adim.Bilinmez }; val i = com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi()); return i is Is.Not || i is Is.Mesaj && izinliKisi(i.kime) }
        private fun sunucuyaCevir(ses: ByteArray, yedek: String, enCok: Long = 0) {
                val d = AtomicBoolean(false); dur = d; var oldu = false; fun ver(m: String) { if (!oldu && !d.get() && panel === this) { oldu = true; gonder(m, true) } }
                if (enCok > 0) ana.postDelayed({ ver(yedek) }, enCok)
                durumY.text = "Yazıya çevriliyor…"
                ag.ham("ses", ses, { j -> if (!oldu) { kisi = j.optJSONObject("kim"); val m = j.optString("metin").trim(); if (m.isNotEmpty()) ver(m) else if (yedek.isNotEmpty()) ver(yedek) else durumY.text = "Anlayamadım, bir daha söyler misiniz?" } }, { if (yedek.isNotEmpty()) ver(yedek) else if (!oldu) durumY.text = it })
        }

        // ---- soru / iş
        private lateinit var cipler: LinearLayout; private var cipSes: View? = null
        /** Bilgisayar kapalıyken «Özetle» gibi yapılamayacak düğmeler yerine telefonun kendi yapabildikleri durur. */
        private fun cipleriKur() { cipler.removeAllViews(); for (m in if (a.beyinKapali()) listOf("Not al", "Notlarım", "Hatırlatmalarım neler?", "Bu sayfayı oku", "Neler yapabilirsin?") else listOf("Özetle", "Ne önerirsin?", "Bunu not al", "Cevap yaz")) cipler.addView(cz.dugme(m) { gonder(if (m == "Cevap yaz") "Buna kısa ve nazik bir cevap yaz; yalnız cevabı yaz." else m) }, LinearLayout.LayoutParams(-2, -2).apply { marginEnd = cz.dp(6) }); cipSes?.let { cipler.addView(it, LinearLayout.LayoutParams(-2, -2)) } }
        private var bekleyenHayir = "Aramadım."; private var zamanBekle: String? = null; private var yakinBekle: Pair<String, String>? = null; private var onayKutu: View? = null; private var sesBirak = false
        private fun dinlemeyiBirak() { if (dinle != null) { sesBirak = true; dinle?.dur() }; okuyucu?.sus() }      // düğmeye dokunulduysa söz beklenmez
        private var bekleyen: (() -> Unit)? = null      // 1.0.10: yalnız telefon aramasında «evet» sözüyle de onay verilir
        fun gonder(m0: String, sesle: Boolean = false) {
            if (mesgul) return; val m = com.bilgin.soz.Duzelt.coz(m0)      // «yedide, yok pardon sekizde»: sonuncusu geçerlidir
            bekleyen?.let { b -> bekleyen = null; val y = Komut.duz(m); if (Regex("^(evet|ara|olur|tamam|yap)( .{0,12})?$").matches(y) || com.bilgin.soz.Isler.onay(m) == true) { balon("Siz: $m", true); b(); return }; onayKutu?.let { akis.removeView(it) }; onayKutu = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir(bekleyenHayir, sesle, m); return } }
            val ad = kisi?.optString("ad")?.takeIf { it.isNotEmpty() && it != "null" }
            balon((ad ?: "Siz") + ": " + m0, true); if (!kuyruktan && com.bilgin.soz.Isler.onay(m) == null && zamanBekle == null && yakinBekle == null && sehirBekle == null) kuyruk.clear()
            if (zamanBekle == null && yakinBekle == null && sehirBekle == null && !notBekle && !kuyruktan && bolYap(m, sesle)) return
            isle(m, sesle)
        }
        // ---- 1.0.34: bir solukta birkaç iş. Her parça tek başına anlaşılıyorsa sırayla yapılır; biri bile anlaşılmazsa söz bütün olarak ele alınır.
        private val kuyruk = ArrayDeque<String>(); private var kuyruktan = false
        private fun siradaki(sesle: Boolean): Boolean { if (kuyruk.isEmpty() || bekleyen != null || onayKutu != null || zamanBekle != null || sehirBekle != null || yakinBekle != null) return false; ana.postDelayed({ if (panel === this && !mesgul && bekleyen == null) kuyruk.removeFirstOrNull()?.let { kuyruktan = true; try { gonder(it, sesle) } finally { kuyruktan = false } } }, 700); return true }
        private fun bolYap(m: String, sesle: Boolean): Boolean { val s = com.bilgin.soz.Zincir.temizle(m); val b = com.bilgin.soz.Bol.coz(s) ?: return false; val simdi = com.bilgin.soz.An.simdi()
            if (com.bilgin.soz.Duzelt.ikiSaat(s) == null) zincir(m)?.let { z -> if (z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } && z.dropLast(1).none { it is com.bilgin.soz.Zincir.Adim.Yap && it.i !is Is.Ses && it.i !is Is.Fener && it.i !is Is.Medya && it.i !is Is.Cevap && it.i != Is.Pil }) { if (z.size < b.l.size) return false; zincirYap(z, m, sesle); return true } }
            val p = b.l.map { com.bilgin.soz.Bol.yalin(it) }; val ne = arrayOfNulls<Any>(p.size); val butun = com.bilgin.soz.Isler.coz(s, simdi); val icerik = butun is Is.Mesaj || butun is Is.Not      // mesajın, notun içindeki «bir de» başka iş olmayabilir
            for ((k, x) in p.withIndex()) { val i = com.bilgin.soz.Isler.coz(x, simdi); ne[k] = if (i != null && i !is Is.NotYeni && i !is Is.NeZaman && i !is Is.Bas) i.javaClass else zincir(x)?.takeIf { z -> z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } }?.let { it.first().javaClass } }
            p.map { com.bilgin.soz.Isler.coz(it, simdi) }.let { l -> if (l.all { it is Is.Kur }) { val k = l.map { it as Is.Kur }; if (isYap(Is.Kur(k.flatMap { it.l }, k.map { it.suphe }.filter { it.isNotEmpty() }.joinToString()), m, sesle)) return true } }      // hepsi hatırlatmaysa tek cevapta, tek «Geri al» ile
            fun karar(): Boolean { if (ne.any { it == null } || !b.acik && ne.toSet().size < ne.size) return false; kuyruk.clear(); kuyruk.addAll(p.drop(1)); isle(p[0], sesle); return true }
            val eksik = p.indices.filter { ne[it] == null }; if (eksik.isEmpty()) return karar(); if (icerik || !Kafa.hazirMi(this@EkranServisi)) return false
            mesgul = true; durumY.text = "Düşünüyorum…"; fun bak(n: Int) { if (n >= eksik.size) { mesgul = false; if (!karar()) isle(m, sesle); return }; val x = p[eksik[n]]
                Kafa.sor(this@EkranServisi, x) { l -> if (panel === this) { val (ad, g) = l.firstOrNull() ?: ("" to 0f); val r = if (g < (if (b.acik) .7f else .85f) || ad == "soru") null else try { com.bilgin.soz.Anla.isle(ad, x, simdi, uygulamalar().map { it.first }) } catch (_: Exception) { null }; ne[eksik[n]] = r?.let { it.i?.takeIf { i -> i !is Is.NeZaman }?.javaClass ?: it.z?.first()?.javaClass ?: it.k?.javaClass }; if (ne[eksik[n]] == null) { mesgul = false; isle(m, sesle) } else bak(n + 1) } } }
            bak(0); return true }
        private fun isle(m: String, sesle: Boolean) {
            if (telefondaYap(m, sesle)) return
            when (val k = Komut.coz(com.bilgin.soz.Zincir.temizle(m))) {
                Komut.Kapat -> { okuyucu?.sus(); if (Komut.kucuk(m) in listOf("sus", "dur")) durumY.text = "Tamam." else kapat() }
                is Komut.Yerel -> if (k.eylem == "ac" && !Komut.varMi(k.deger, uygulamalar())) { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; adim(m, ArrayList(), sesle, 0, "") } else bitir(yerel(k), sesle, m)      // uygulama adı değilse ekrandaki bir şeydir
                is Komut.Ara -> araAc(k)?.let { bitir(it, sesle, m) } ?: run { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; adim(m, ArrayList(), sesle, 0, "") }
                is Komut.KisiAra -> kisiAra(k, m, sesle)
                is Komut.KisiKonus -> kisiAra(Komut.KisiAra(k.ad, Komut.Yonet(m)), m, sesle, k.istek)
                is Komut.Yonet -> { mesgul = true; dur = AtomicBoolean(false); durD.visibility = View.VISIBLE; adim(k.istek, ArrayList(), sesle, 0, "") }
                Komut.Soru -> if (com.bilgin.soz.Isler.onay(m) == false && m.trim().split(" ").size <= 2) bitir("Peki.", sesle, m) else if (!a.beyin || !Kafa.hazirMi(this@EkranServisi)) sor(m, sesle) else { mesgul = true; durumY.text = "Düşünüyorum…"      // uzaktaki bilgisayara sormadan önce telefondaki kafaya bakılır
                    Kafa.sor(this@EkranServisi, com.bilgin.soz.Zincir.temizle(m)) { l -> if (panel === this) { mesgul = false; if ((l.firstOrNull()?.second ?: 0f) < .7f || !kafaYap(l, m, sesle)) sor(m, sesle) } } }
            }
        }
        // ---- 1.0.24: internetsiz sesle iş. İşi telefon biliyorsa internet varken de telefonda yapılır (bekletmez).
        /** Bu sözü telefon tek başına, emin olarak yapabilir mi (yapmaz, yalnız bakar). */
        private fun telefonBilir(m0: String): Boolean { val m = com.bilgin.soz.Duzelt.coz(m0)
            if (bekleyen != null && com.bilgin.soz.Isler.onay(m) != null || zamanBekle != null || yakinBekle != null || sehirBekle != null || NOT_BUNU.matches(com.bilgin.soz.Isler.sade(m))) return true
            zincir(m)?.let { z -> if (z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } || a.beyinKapali()) return true }
            return when (val i = com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi())) { null -> Komut.coz(com.bilgin.soz.Zincir.temizle(m)).let { it is Komut.Kapat || it is Komut.Ara || it is Komut.KisiAra && izinliKisi(it.ad) || it is Komut.Yerel && (it.eylem != "ac" || Komut.varMi(it.deger, uygulamalar())) }
                is Is.Kur -> i.suphe.isEmpty() || a.beyinKapali(); is Is.Mesaj -> izinliKisi(i.kime); is Is.Bas -> basilacak(i.yazi) != null; else -> true }
        }
        private fun izinliKisi(ad: String) = checkSelfPermission(Manifest.permission.READ_CONTACTS) == PackageManager.PERMISSION_GRANTED && Komut.kisiBul(ad, rehber()).isNotEmpty()
        private fun basilacak(y: String): Pair<EkranOku.Oge, EkranOku>? { val e = EkranOku(this@EkranServisi); val s = Komut.sade(y); if (s.length < 2) return null; val l = e.ogeler.filter { it.tikla && !it.sifre }; return (l.filter { Komut.sade(it.yazi) == s }.ifEmpty { l.filter { Komut.sade(it.yazi).startsWith(s) } }).singleOrNull()?.let { it to e } }

        /** Söz telefonun kendi işiyse yapar ve true döner; değilse eski yoldan sürer. */
        private fun telefondaYap(m: String, sesle: Boolean): Boolean {
            val simdi = com.bilgin.soz.An.simdi()
            yakinBekle?.let { (y, ilk) -> yakinBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir("Peki.", sesle, m); return true }
                val ad = m.trim().trimEnd('.', '!', '?').replace(Regex("(?iu)^(?:adı|onun adı|rehberde)\\s+|\\s+(?:diye|olarak|adıyla|ismiyle)(?:\\s+kayıtlı.*)?$|\\s+kayıtlı.*$"), ""); val l = Komut.kisiBul(ad, rehber()); val yaz = { x: Pair<String, String> -> a.yakinlar = a.yakinlar + (y to x); balon("Tamam, $y: ${x.first}.", false); gonder(ilk, sesle) }
                if (l.isEmpty()) { yakinBekle = y to ilk; sorSoz("Rehberde «$ad» yok. Rehberde yazan adını söyler misiniz?", m, sesle) } else if (l.size == 1) yaz(l[0]) else secTir("Hangisi?", l.take(6).map { x -> "${x.first} · ${x.second}" to { yaz(x) } }, "Peki.", m, sesle); return true }
            com.bilgin.soz.Yakin.degis(m)?.let { y -> if (y in a.yakinlar) { a.yakinlar = a.yakinlar - y; bitir("Unuttum. Bir dahaki sefere «$y» deyince kim olduğunu sorarım.", sesle, m); return true } }
            zamanBekle?.let { h -> zamanBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir("Peki, kurmadım.", sesle, m); return true }
                com.bilgin.soz.Isler.birlestir(h, m, simdi)?.let { return isYap(it, m, sesle) }
                if (com.bilgin.soz.Isler.coz(m, simdi) == null && Komut.coz(m) == Komut.Soru) { zamanBekle = h; sorSoz("Zamanı anlayamadım. «Yarın sekizde» ya da «yarım saat sonra» gibi söyleyin.", m, sesle); return true } }
            sehirBekle?.let { (h, ilk) -> sehirBekle = null; if (com.bilgin.soz.Isler.onay(m) == false) { bitir("Peki.", sesle, m); return true }; if (m.trim().split(Regex("\\s+")).size <= 3 && com.bilgin.soz.Isler.coz(com.bilgin.soz.Zincir.temizle(m), simdi) == null && Komut.coz(com.bilgin.soz.Zincir.temizle(m)) == Komut.Soru && zincir(m) == null) { sehirGeldi(h, ilk, m, sesle); return true } }
            val s = com.bilgin.soz.Zincir.temizle(m)
            if (notBekle) { notBekle = false; if (com.bilgin.soz.Isler.onay(m) == false) bitir("Yazmadım.", sesle, m) else notAl(m.trim(), m, sesle); return true }
            if (NOT_BUNU.matches(com.bilgin.soz.Isler.sade(s))) { if (secili.isNotBlank()) { val y = secili; secili = ""; notAl(y, m, sesle) } else { notBekle = true; sorSoz("Ne yazayım?", m, sesle) }; return true }
            val i = com.bilgin.soz.Isler.coz(s, simdi)
            if (i == null || i is Is.Mesaj || i is Is.Bas || i is Is.Ekran) zincir(m)?.let { z -> if (z.none { it is com.bilgin.soz.Zincir.Adim.Bilinmez } || !beyinVar()) { zincirYap(z, m, sesle); return true } }
            if (i == null && aldim(s, m, sesle)) return true
            return i?.let { isYap(it, m, sesle) } ?: false
        }
        /** «Sütü aldım»: son listede varsa işaretlenir. */
        private fun aldim(s: String, m: String, sesle: Boolean): Boolean { val n = sonListe() ?: return false; val p = com.bilgin.defter.Metin.paragraflar(n.satirlar); val l = com.bilgin.defter.Kalem.alinan(s, p.map { it.metin to (it.tamam || it.bicim != "todo" && !com.bilgin.defter.Metin.listeMi(n.baslik)) }); if (l.isEmpty()) return false
            defter.kaydet(n.k, n.baslik, p.mapIndexed { j, x -> if (j in l) com.bilgin.defter.Paragraf(x.metin, "todo", true) else x }); val k = p.filterIndexed { j, x -> j !in l && !x.tamam && x.metin.isNotBlank() }.map { it.metin.trim() }
            bitir("İşaretledim: ${l.joinToString(", ") { p[it].metin.trim() }}." + (if (k.isEmpty()) " Listede kalan yok." else " Kalan: ${k.take(8).joinToString(", ")}" + (if (k.size > 8) "…" else ".")), sesle, m); notDugme(n.k) { defter.kaydet(n.k, n.baslik, p) }; return true }
        /** Bir solukta söylenen birkaç iş; tek işse null. «YouTube'u aç, oraya … yaz» doğrudan arama sayfasını açar. */
        private fun zincir(m: String): List<com.bilgin.soz.Zincir.Adim>? { com.bilgin.soz.Uygulamada.coz(m) { Komut.varMi(it, uygulamalar()) }?.let { return it }; if (Komut.arama(com.bilgin.soz.Zincir.temizle(m)) != null) return null; val u = uygulamalar(); return com.bilgin.soz.Zincir.coz(m, com.bilgin.soz.An.simdi()) { Komut.varMi(it, u) } }
        /** Adımları sırayla yapar. Bir adım olmazsa durur, hangisinin olduğu ve hangisinin olmadığı söylenir. */
        private fun zincirYap(l: List<com.bilgin.soz.Zincir.Adim>, m: String, sesle: Boolean) {
            val d = AtomicBoolean(false); dur = d; mesgul = true; durD.visibility = View.VISIBLE; val oldu = ArrayList<String>()
            fun bitti(ek: String = "") { bitir((oldu + ek).filter { it.isNotEmpty() }.joinToString(" "), sesle, m) }
            fun adim(k: Int) {
                if (d.get() || panel !== this) return; if (k >= l.size) { bitti(); if (l.any { it is com.bilgin.soz.Zincir.Adim.Yaz }) ana.postDelayed({ if (panel === this && !mesgul && dinle == null) { kapat(); cipGoster(oldu.last(), null, 6000) {} } }, 1200); return }
                val e = EkranOku(this@EkranServisi); val iz = izi(e); fun sonra(ms: Int) = oturunca(iz, ms, d) { adim(k + 1) }
                when (val x = l[k]) {
                    is com.bilgin.soz.Zincir.Adim.Ac -> { durumY.text = "${x.ad} açılıyor…"; val c = uygulamaAc(x.ad); if (c == null) bitti("«${x.ad}» uygulamasını açamadım.") else { oldu.add(c); sonra(if (Komut.uygulama(x.ad, uygulamalar())?.second == e.paket) 900 else 5000) } }
                    is com.bilgin.soz.Zincir.Adim.Yaz -> { durumY.text = "Yazılıyor…"; kutuyaYaz(x.metin, d, 0, ara = x.ara) { y -> if (y == null) { kopyala(x.metin); bitti("Yazacak yer bulamadım; «${x.metin.take(80)}» yazısını kopyaladım, kutuya basılı tutup yapıştırabilirsiniz.") } else if (x.ara) { oldu.add("«${x.metin.take(80)}» arandı."); adim(k + 1) } else { oldu.add("«${x.metin.take(120)}» yazdım."); if (x.gonder) gonderSor(d) { oldu.add(it); adim(k + 1) } else { oldu[oldu.size - 1] += " Göndermeye siz basın."; adim(k + 1) } } } }
                    is com.bilgin.soz.Zincir.Adim.Yerel -> { val y = x.k; oldu.add(if (y is Komut.Yerel) yerel(y) else if (y is Komut.Ara) araAc(y) ?: "Arama açılamadı." else ""); sonra(1500) }
                    is com.bilgin.soz.Zincir.Adim.Yap -> { val sonuncu = k == l.size - 1; val t = TelefonIsi(this@EkranServisi); val c = when (val i = x.i) { is Is.Ses -> t.ses(i); is Is.Fener -> t.fener(i.ac); is Is.Medya -> t.medya(i.ne); is Is.Cevap -> i.soz; Is.Pil -> t.pil(); else -> null }
                        if (c != null) { oldu.add(c); ana.postDelayed({ adim(k + 1) }, 250) } else if (sonuncu) { mesgul = false; durD.visibility = View.GONE; if (oldu.isNotEmpty()) balon(oldu.joinToString(" "), false); if (!isYap(x.i, m, sesle)) bitir("Son işi yapamadım.", sesle, m) } else bitti("Kalanını birlikte yapamadım; onu ayrıca söyleyin.") }
                    is com.bilgin.soz.Zincir.Adim.Adres -> { val c = adresAc(x); if (c == null) bitti("${x.ad} açılamadı.") else { oldu.add(c); if (k + 1 < l.size) sonra(6000) else adim(k + 1) } }
                    is com.bilgin.soz.Zincir.Adim.Cal -> { val c = cal(x); if (c != null) { oldu.add(c); adim(k + 1) } else { oldu.add(araAc(Komut.Ara("youtube", x.aranan)) ?: "YouTube açılamadı."); oturunca(iz, 6000, d) { siraBas(1, "video", d, 0) { y -> oldu.add(y ?: "Çıkan videolardan birine siz dokunun."); adim(k + 1) } } } }
                    is com.bilgin.soz.Zincir.Adim.Sira -> { durumY.text = "Ekrana bakıyorum…"; siraBas(x.n, x.ne, d, 0) { y -> if (y == null) bitti("Ekranda ${if (x.n < 0) "sonuncuyu" else "${x.n}. sırayı"} seçemedim; siz dokunun.") else { oldu.add(y); if (k + 1 < l.size) sonra(3000) else adim(k + 1) } } }
                    is com.bilgin.soz.Zincir.Adim.Sohbet -> sohbetAc(x.kim, d, m, sesle) { y -> if (y == null) bitti() else { oldu.add(y + if (x.arama) " Yukarıdaki telefon simgesine siz basın." else ""); adim(k + 1) } }
                    is com.bilgin.soz.Zincir.Adim.TabloSatir -> tabloyaEkle(x, m, sesle)
                    is com.bilgin.soz.Zincir.Adim.Yapilacak -> { val y = defter.acikIsler(); val h = y.flatMap { it.isler }.map { it.second }; if (h.isEmpty()) bitti("Notlarınızda yapılmamış iş yok.") else { bitti("${h.size} iş duruyor: " + h.take(5).joinToString(", ") { it.trimEnd('.') } + if (h.size > 5) " ve ${h.size - 5} tane daha." else "."); altDugme("Hepsini aç, işaretle") { evAc("yapilacak"); kapat() } } }
                    is com.bilgin.soz.Zincir.Adim.TabloAc -> { val t = tabloBul(x.ad); if (t == null) bitti("«${x.ad}» adında bir tablo bulamadım.") else { bitti("${t.ad} açıldı."); evAc("tablo", t.k); kapat() } }
                    is com.bilgin.soz.Zincir.Adim.Haber -> { durumY.text = "Haberlere bakıyorum…"; Bilgi.haber(x.konu) { l -> if (!d.get() && panel === this) if (l.isNullOrEmpty()) { bitti(if (l == null) "Haberlere ulaşamadım; internete bakın." else "«${x.konu}» için son günlerde haber bulamadım."); if (l == null) netGelince(true, x.konu) else { altDugme("Bütün haberler") { gonder("Haberler neler?") }; altDugme("Google'da ara") { araAc(Komut.Ara("google", x.konu + " haberleri")); kapat() } } } else haberGoster(x.konu, l, m, sesle) } }
                    is com.bilgin.soz.Zincir.Adim.Bilgi -> { durumY.text = "Bakıyorum…"; Bilgi.ozet(x.ne) { o, ag -> if (!d.get() && panel === this) if (o == null) { bitti(if (ag) "Vikipedi'de «${x.ne}» için uygun bir sayfa bulamadım." else "Bilgiye ulaşamadım; internete bakın."); if (!ag) netGelince(false, x.ne); altDugme("Google'da ara") { araAc(Komut.Ara("google", x.ne)); kapat() } } else { bitir("${o.yazi}\n(Vikipedi: ${o.ad})", sesle, m); altDugme("Sayfayı aç") { adresAc(com.bilgin.soz.Zincir.Adim.Adres(o.ad, emptyList(), o.adres, "")); kapat() }; altDugme("Nota kaydet") { notaYaz(o.ad, o.yazi, o.adres) } } } }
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
        private fun altDugme(ad: String, f: () -> Unit) { val s = cz.dugme(ad) {}; s.setOnClickListener { akis.removeView(s); f() }; akis.addView(s, LinearLayout.LayoutParams(-2, -2).apply { topMargin = cz.dp(4) }); kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        private fun notaYaz(baslik: String, yazi: String, adres: String = "") { val n = defter.yeni(baslik, yazi.lines().map { com.bilgin.defter.Metin.paragrafOku(it) }, if (adres.isEmpty()) "" else "Kaynak", adres); durumY.text = "Nota kaydettim."; notDugme(n.k) { defter.sil(n.k) } }
        private fun netGelince(haber: Boolean, soz: String) = altDugme("İnternet gelince bak") { Kuyruk.ekle(this@EkranServisi, haber, soz); durumY.text = "İnternet gelince bakıp notlarınıza yazacağım." }
        /** Haber başlıkları: dokununca haberin kendi sayfası açılır. */
        private fun haberGoster(konu: String, l: List<Bilgi.Haber>, m: String, sesle: Boolean) { val b = Kuyruk.haberBasligi(konu); bitir(b + ":" + if (sesle && a.sesli) " " + l.take(3).joinToString(" ") { it.baslik.trimEnd('.') + "." } else "", sesle, m)
            for (h in l) altDugme(h.baslik + "\n" + listOf(h.kaynak, Bilgi.once(h.an)).filter { it.isNotEmpty() }.joinToString(" · ")) { adresAc(com.bilgin.soz.Zincir.Adim.Adres("", emptyList(), h.adres, "")); kapat() }
            altDugme("Başlıkları nota kaydet") { Kuyruk.haberNotu(konu, l).let { notaYaz(it.first, it.second) } } }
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
                if (uygula(JSONObject().put("eylem", "yaz").put("metin", y), o, e)) { ana.postDelayed({ if (!d.get()) { o.dugum.refresh(); val g = KutuYazi.ham(o.dugum); if (Komut.sade(metin).take(40) in Komut.sade(g)) { if (ara && Build.VERSION.SDK_INT >= 30) o.dugum.performAction(AccessibilityNodeInfo.AccessibilityAction.ACTION_IME_ENTER.id); son(y) } else if (!dokundu) kutuyaDokun(o, e, metin, d, kez, ara, son) else if (kez < 8) kutuyaYaz(metin, d, 8, true, ara, son) else son(null) } }, 450); return }
                // Google uygulamalarının arama çubuğu yazı kutusu gibi görünür ama yazı almaz: dokununca asıl kutu açılır.
                if (!dokundu) { kutuyaDokun(o, e, metin, d, kez, ara, son); return } }
            if (kez >= 8) { son(null); return }
            if (o == null && kez >= 3 && !dokundu) { val b = e.ogeler.filter { it.tikla && !it.sifre && it.yazi.length <= 45 && !Komut.riskli(it.yazi, e.paket) }.let { l -> val en = { r: Regex -> l.filter { r.containsMatchIn(Komut.duz(it.yazi)) }.maxByOrNull { it.yer.bottom } }; val sohbet = SOHBETCI.containsMatchIn(e.paket); if (ara) en(ARA_YERI) else if (sohbet) en(YAZMA_YERI) ?: en(KUTU_YERI) else en(YAZMA_YERI) ?: en(ARA_YERI) }      // mesajlaşma uygulaması değilse mesaj simgesine basılmaz
                if (b != null) { uygula(JSONObject().put("eylem", "tikla"), b, e); ana.postDelayed({ kutuyaYaz(metin, d, kez + 1, true, ara, son) }, 900); return } }
            ana.postDelayed({ kutuyaYaz(metin, d, kez + 1, dokundu, ara, son) }, 500)
        }
        private fun kutuyaDokun(o: EkranOku.Oge, e: EkranOku, metin: String, d: AtomicBoolean, kez: Int, ara: Boolean, son: (String?) -> Unit) { uygula(JSONObject().put("eylem", "tikla"), o, e); ana.postDelayed({ kutuyaYaz(metin, d, minOf(kez + 1, 5), true, ara, son) }, 900) }
        private val NOT_BUNU = Regex("^(?:bunu|sunu|burayi|bu yaziyi|secileni|sectigimi|bana|bir)?\\s*(?:bir\\s*)?(?:not al|not et|nota ekle|nota yaz|notlarima ekle|notlara ekle)(?:ir misin|sana|er misin|iver)?$")
        private val ARA_YERI = Regex("(^|\\b)(ara|arama|arayin|search)(\\b|$)"); private val YAZMA_YERI = Regex("\\b(yaz|yazin|sorun|sor|ask|type|write)\\b")
        private val SOHBETCI = Regex("whatsapp|telegram|messag|mms|orca|signal|viber|discord|slack|teams|claude|anthropic|openai|bard|gemini|deepseek|perplexity|copilot|grok|instagram|bip|skype")
        private val KUTU_YERI = Regex("\\b(mesaj|sohbet|yaz|yazin|sor|sorun|ara|arama|message|chat|reply|search|ask|type|write)\\b")
        /** Göndermeden önce hep sorar. */
        private fun gonderSor(d: AtomicBoolean, son: (String) -> Unit) = ana.postDelayed({ if (!d.get() && panel === this) { val e = EkranOku(this@EkranServisi); val b = e.ogeler.filter { it.tikla && it.yazi.length <= 30 && Regex("^(gonder|yolla|send|ilet|mesaj(i)? gonder|send message)$").containsMatchIn(Komut.duz(it.yazi)) }.maxByOrNull { it.yer.bottom }
            if (b == null) son("Gönder düğmesini bulamadım, siz basın.") else onaySor("Yazıldı. Göndereyim mi?", { son(if (uygula(JSONObject().put("eylem", "tikla"), b, e)) "Gönderdim." else "Gönder düğmesine basamadım, siz basın.") }, { son("Göndermedim.") }) } }, 500)
        private fun sorSoz(c: String, m: String, sesle: Boolean) { mesgul = false; durD.visibility = View.GONE; durumY.text = c; balon(c, false); gecmis.add(JSONObject().put("role", "user").put("content", m)); gecmis.add(JSONObject().put("role", "assistant").put("content", c)); val yine = { if (sesle && panel === this && dinle == null) dinleBasla(8) }; if (a.sesli && sesle) okuyucu?.oku(c) { yine() } else yine() }
        /** Anladığını geri okur, «evet» sözü ya da dokunuş bekler. */
        private fun onayla(soz: String, evetYazi: String, hayirSoz: String, m: String, sesle: Boolean, evet: () -> Unit) {
            var k: LinearLayout? = null; bekleyenHayir = hayirSoz; val yap = { bekleyen = null; onayKutu = null; k?.let { akis.removeView(it) }; dinlemeyiBirak(); evet() }; bekleyen = yap
            sorSoz(soz, m, sesle); k = cz.satir(cz.dugme(evetYazi, true) { yap() }, cz.dugme("Vazgeç") { dinlemeyiBirak(); bekleyen = null; onayKutu = null; akis.removeView(k); bitir(hayirSoz, false, m) }).apply { setPadding(0, cz.dp(4), 0, cz.dp(4)) }
            onayKutu = k; akis.addView(k); kay.post { kay.fullScroll(View.FOCUS_DOWN) }
        }
        private fun geriAl(f: () -> Unit) { val s = cz.dugme("Geri al") {}; s.setOnClickListener { akis.removeView(s); f(); durumY.text = "Geri alındı." }; akis.addView(s, LinearLayout.LayoutParams(-2, -2)); kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        // ---- 1.0.33: gündelik sözler
        /** «Listeye ekle»: en son dokunulan liste. */
        private fun sonListe() = defter.liste().filter { n -> n.baslik.isNotBlank() && ("liste" in com.bilgin.defter.Metin.sade(n.baslik) || n.satirlar.any { it.bicim == "todo" }) }.maxByOrNull { it.guncelleme }
        private fun kokleri(s: String) = com.bilgin.defter.Metin.sade(s).split(Regex("[^\\p{L}\\d]+")).filter { it.length > 1 }
        private fun uyar(a: String, b: String): Boolean { var n = 0; while (n < a.length && n < b.length && a[n] == b[n]) n++; return n >= 2 && (n == minOf(a.length, b.length) && Math.abs(a.length - b.length) <= 4 || n >= 4 && n >= maxOf(a.length, b.length) - 3) }
        private fun notSor(ne: String, m: String, sesle: Boolean) { val w = kokleri(ne); class B(val k: String, val ad: String, val s: String)
            val l = defter.liste().flatMap { n -> val bk = kokleri(n.baslik); com.bilgin.defter.Metin.paragraflar(n.satirlar).filter { it.metin.isNotBlank() }.filter { p -> val pk = kokleri(p.metin); w.all { x -> (pk + bk).any { uyar(x, it) } } }.map { B(n.k, n.baslik, it.metin.trim()) }.ifEmpty { if (w.all { x -> bk.any { uyar(x, it) } }) listOf(B(n.k, "", n.baslik)) else emptyList() } }
            if (l.isEmpty()) { bitir("Notlarınızda bununla ilgili bir şey bulamadım.", sesle, m); return }; bitir(l.take(3).joinToString("\n") { if (it.ad.isBlank() || it.s.startsWith(it.ad.trimEnd('…'))) it.s.take(300) else "${it.ad}: ${it.s.take(300)}" } + if (l.size > 3) "\n(${l.size - 3} yerde daha geçiyor)" else "", sesle, m)
            if (l.map { it.k }.distinct().size == 1) altDugme("Notu aç") { evAc("not", l[0].k); kapat() } else altDugme("Hepsini göster") { evAc("ara", ne); kapat() } }
        private fun listedenCikar(i: Is.ListeCikar, m: String, sesle: Boolean) { val w = kokleri(i.ne); val aday = if (i.ad.isEmpty()) listOfNotNull(sonListe()) else defter.bul(i.ad + " listesi").ifEmpty { defter.bul(i.ad) }; val n = aday.firstOrNull()
            if (n == null) { bitir(if (i.ad.isEmpty()) "Daha bir listeniz yok." else "«${i.ad}» adında bir liste bulamadım.", sesle, m); return }
            val p = com.bilgin.defter.Metin.paragraflar(n.satirlar); val b = p.indexOfFirst { x -> val k = kokleri(x.metin); k.isNotEmpty() && w.all { a -> k.any { uyar(a, it) } } }; if (w.isEmpty() || b < 0) { bitir("«${n.baslik}» içinde «${i.ne}» yok.", sesle, m); return }
            defter.kaydet(n.k, n.baslik, p.filterIndexed { j, _ -> j != b }); bitir("«${n.baslik}» içinden çıkardım: «${p[b].metin.trim()}».", sesle, m); notDugme(n.k) { defter.kaydet(n.k, n.baslik, p) } }
        private fun tasi(i: Is.Tasi, m: String, sesle: Boolean) { val c = this@EkranServisi; val s = com.bilgin.soz.An.simdi(); val h = Hatirlat.gruplar(c); if (h.isEmpty()) { bitir("Kurulu hatırlatma yok.", sesle, m); return }
            val l = if (i.aranan.isEmpty()) h else com.bilgin.soz.Isler.bul(i.aranan, h, { it.metin }, { com.bilgin.soz.An.ms(it.ms) }, s)
            fun al(x: HatirlatMantik.Is) { val e = com.bilgin.soz.An.ms(x.ms); val y = com.bilgin.soz.Gundelik.yeniZaman(e, i.zaman, s); if (y == null) return bitir("Hangi zamana alacağımı anlayamadım. «Dişçi hatırlatmasını yarın dokuza al» gibi söyleyin.", sesle, m); if (y <= s) return bitir("O saat geçmiş. Yerine başka bir saat söyleyin.", sesle, m)
                val kod = Hatirlat.kod(c, x); if (x.tekrar.isNotEmpty() && (kod == null || kod.startsWith("dk:") || y.gun != e.gun)) return bitir("«${x.metin}» tekrarlayan bir hatırlatma; gününü Hatırlatmalar'dan değiştirin.", sesle, m)
                Hatirlat.sil(c, x); Hatirlat.ekle(c, x.metin, y.ms(), kod); bitir("Aldım: " + com.bilgin.soz.ZamanSoz.tarif(com.bilgin.soz.ZamanSoz.Hatirlatma(y, x.metin, kod), s) + "." + kurUyari(), sesle, m)
                geriAl { Hatirlat.gruplar(c).filter { it.metin == x.metin && it.ms == y.ms() }.forEach { Hatirlat.sil(c, it) }; Hatirlat.ekle(c, x.metin, x.ms, kod) } }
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
        private var sehirBekle: Pair<Is.Hava, String>? = null
        private fun hava(i: Is.Hava, m: String, sesle: Boolean) { val s = com.bilgin.soz.An.simdi().gun
            fun bak(y: Bilgi.Yer) = Bilgi.hava(y) { h -> if (panel === this) bitir(if (h == null) "Havaya bakamadım; internete bakın." else Bilgi.havaSoz(h, i.gun, s) + "\n(Open-Meteo)", sesle, m) }
            if (!SesModeli.internetVar(this@EkranServisi)) { bitir("Havaya bakmak için internet gerekiyor.", sesle, m); return }
            if (i.yer.isEmpty()) { val y = a.sehir.split("|"); if (y.size == 3) { durumY.text = "Havaya bakıyorum…"; bak(Bilgi.Yer(y[0], y[1].toDouble(), y[2].toDouble())) } else { sehirBekle = i to m; sorSoz("Hangi şehir için? Bir kez söyleyin, sonra sormam.", m, sesle) }; return }
            durumY.text = "Havaya bakıyorum…"; Bilgi.yer(i.yer) { y, ag -> if (panel === this) if (y == null) bitir(if (ag) "«${i.yer}» diye bir yer bulamadım." else "Havaya bakamadım; internete bakın.", sesle, m) else bak(y) } }
        /** Sorulan şehrin cevabı: bulunursa saklanır, hava söylenir. */
        private fun sehirGeldi(i: Is.Hava, ilk: String, m: String, sesle: Boolean) { val ad = m.trim().trimEnd('.', '!', '?').replace(Regex("(?iu)['’]?(?:da|de|ta|te|dayım|deyim|tayım|teyim|dayız|deyiz)$|\\s+(?:için|merkez|ili)$"), "").trim(); durumY.text = "Bakıyorum…"
            Bilgi.yer(ad) { y, ag -> if (panel === this) if (y == null) { if (ag) { sehirBekle = i to ilk; sorSoz("«$ad» diye bir yer bulamadım. İlin ya da ilçenin adını söyler misiniz?", m, sesle) } else bitir("Havaya bakamadım; internete bakın.", sesle, m) } else { a.sehir = "${y.ad}|${y.en}|${y.boy}"; hava(i, ilk, sesle) } } }
        private fun kurUyari() = if (Hatirlat.izinVar(this@EkranServisi)) "" else " Ama bildirim izni kapalı, çalamaz: Egemen ayarlarından «Bildirime izin ver»e dokunun."
        private fun hatirlatKur(l: List<com.bilgin.soz.ZamanSoz.Hatirlatma>, m: String, sesle: Boolean) { val s = com.bilgin.soz.An.simdi(); for (h in l) Hatirlat.ekle(this@EkranServisi, h.metin, h.zaman!!.ms(), h.tekrar)
            bitir((if (l.size == 1) "Kurdum: " else "${l.size} hatırlatma kurdum: ") + l.joinToString("; ") { com.bilgin.soz.ZamanSoz.tarif(it, s) } + "." + kurUyari(), sesle, m); geriAl { val g = Hatirlat.gruplar(this@EkranServisi); for (h in l) g.filter { it.metin == h.metin && it.id == 0 && it.tekrar == com.bilgin.soz.Tekrar.yazi(h.tekrar) && (h.tekrar != null || it.ms == h.zaman!!.ms()) }.forEach { Hatirlat.sil(this@EkranServisi, it) } } }
        private fun satir(i: HatirlatMantik.Is) = "${Hatirlat.saatYaz(i.ms)} «${i.metin}»" + if (i.tekrar.isEmpty()) "" else ", ${i.tekrar}"

        private val defter get() = com.bilgin.defter.Defter.al(this@EkranServisi); private var notBekle = false
        /** Yalnız söylenen (ya da seçilmiş) söz yazılır; ekrandan kendiliğinden bir şey toplanmaz. Her not ayrı durur. */
        private fun notAl(metin: String, m: String, sesle: Boolean) { val n = defter.yazidan(metin); bitir("Not aldım: «${n.baslik}».", sesle, m); notDugme(n.k) { defter.sil(n.k) } }
        private fun notDugme(k: String, geri: () -> Unit) { val s = cz.satir(cz.dugme("Notu aç") { evAc("not", k); kapat() }, cz.dugme("Geri al") {}); s.getChildAt(1).setOnClickListener { akis.removeView(s); geri(); durumY.text = "Geri alındı." }; s.setPadding(0, cz.dp(4), 0, cz.dp(4)); akis.addView(s); kay.post { kay.fullScroll(View.FOCUS_DOWN) } }
        /** Bilgisayardaki yapay zekâ (1.0.26'dan beri kapalı): bilinmeyen söz ona gönderilmez. */
        private fun beyinVar() = a.beyin && !a.beyinKapali() && cevrimici()
        private fun isYap(i: Is, m: String, sesle: Boolean): Boolean {
            val c = this@EkranServisi; val ti = TelefonIsi(c); val simdi = com.bilgin.soz.An.simdi()
            when (i) {
                is Is.Kur -> if (i.suphe.isEmpty()) hatirlatKur(i.l, m, sesle) else { if (beyinVar()) return false; if (i.l.any { it.zaman == null }) return false; onayla("Şöyle anladım: " + i.l.joinToString("; ") { com.bilgin.soz.ZamanSoz.tarif(it, simdi) } + ". Kurayım mı?", "Evet, kur", "Peki, kurmadım.", m, sesle) { hatirlatKur(i.l, m, sesle) } }
                is Is.NeZaman -> if (!kafaBakti && Kafa.hazirMi(this@EkranServisi)) { mesgul = true; Kafa.sor(this@EkranServisi, com.bilgin.soz.Zincir.temizle(m)) { l -> if (panel === this) { mesgul = false; kafaBakti = true; try { val (x, g) = l.firstOrNull() ?: ("" to 0f); if (x == "hatirlat" || x == "soru" || g < .7f || !kafaYap(l, m, sesle)) isYap(i, m, sesle) } finally { kafaBakti = false } } } }      // zamanı olmayan «hatırlatma»: belki başka iştir
                    else { zamanBekle = i.ham; sorSoz(if (i.metin == "Hatırlatma") "Neyi, ne zaman hatırlatayım?" else "«${i.metin}» için ne zaman hatırlatayım?", m, sesle); if (i.metin == "Hatırlatma") zamanBekle = null }
                is Is.Listele -> { val l = Hatirlat.gruplar(c).filter { i.gun == null || com.bilgin.soz.An.ms(it.ms).gun in i.gun..(i.son ?: i.gun) }; val g = if (i.gun != null && i.son != i.gun) "O günler için " else when (i.gun) { null -> ""; simdi.gun -> "Bugün için "; simdi.gun + 1 -> "Yarın için "; else -> "O gün için " }
                    bitir(if (l.isEmpty()) (g + "kurulu hatırlatma yok.").replaceFirstChar { it.uppercase() } else (g + "${l.size} hatırlatma var:\n").replaceFirstChar { it.uppercase() } + l.take(12).joinToString("\n") { "• " + satir(it) } + if (l.size > 12) "\nve ${l.size - 12} tane daha." else "", sesle, m) }
                is Is.Sil -> { val h = Hatirlat.gruplar(c); if (h.isEmpty()) { bitir("Kurulu hatırlatma yok.", sesle, m); return true }
                    val l = if (i.hepsi) h else if (i.son) listOf(h.filter { it.id == 0 }.ifEmpty { h }.last()) else if (i.aranan.isEmpty()) h else com.bilgin.soz.Isler.bul(i.aranan, h, { it.metin }, { com.bilgin.soz.An.ms(it.ms) }, simdi)
                    if (l.isEmpty()) bitir("«${i.aranan}» diye bir hatırlatma bulamadım.", sesle, m)
                    else if (l.size == 1 || i.hepsi) onayla((if (l.size == 1) satir(l[0]) else "Kurulu ${l.size} hatırlatmanın hepsi") + " silinsin mi?", "Evet, sil", "Silmedim.", m, sesle) { l.forEach { Hatirlat.sil(c, it) }; bitir(if (l.size == 1) "Silindi." else "${l.size} hatırlatma silindi.", sesle, m) }
                    else secTir("Hangisi silinsin?", l.take(6).map { x -> satir(x) to { Hatirlat.sil(c, x); bitir("Silindi: «${x.metin}».", false, m) } }, "Silmedim.", m, sesle) }
                is Is.Tasi -> tasi(i, m, sesle)
                is Is.Sayac -> { val ad = if (i.sn % 3600 == 0) "${i.sn / 3600} saat" else if (i.sn % 60 == 0) "${i.sn / 60} dakika" else "${i.sn} saniye"; val ms = System.currentTimeMillis() + i.sn * 1000L; Hatirlat.ekle(c, "Süre doldu: $ad", ms); bitir("$ad başladı, ${com.bilgin.soz.An.ms(ms).saatYazi}'de haber veririm.".replace(Regex("(\\d\\d:\\d\\d)'de")) { com.bilgin.soz.Isler.saatEki(it.groupValues[1]) } + kurUyari(), sesle, m); geriAl { Hatirlat.gruplar(c).filter { it.ms == ms && it.id == 0 }.forEach { Hatirlat.sil(c, it) } } }
                is Is.Not -> notAl(i.metin, m, sesle)
                Is.NotListe -> { evAc("notlar"); kapat() }
                Is.NotYeni -> { evAc("yeni"); kapat() }
                is Is.NotAra -> { evAc("ara", i.aranan); kapat() }
                is Is.NotAc -> { val l = defter.bul(i.ad); if (l.isEmpty()) bitir("«${i.ad}» adında bir not bulamadım.", sesle, m) else { evAc("not", l[0].k); kapat() } }
                is Is.NotSor -> notSor(i.aranan, m, sesle)
                is Is.NotSon -> { val n = defter.liste().filter { it.baslik.isNotBlank() || it.satirlar.isNotEmpty() }.maxByOrNull { it.guncelleme }; if (n == null) bitir("Daha notunuz yok.", sesle, m) else if (!i.oku) { evAc("not", n.k); kapat() } else { val y = com.bilgin.defter.Metin.paragraflar(n.satirlar).joinToString("\n") { com.bilgin.defter.Metin.paragrafYaz(it) }.trim(); bitir((if (y.startsWith(n.baslik)) y else (n.baslik + "\n" + y).trim()).let { if (it.length > 600) it.take(600) + "…" else it }, sesle, m); altDugme("Notu aç") { evAc("not", n.k); kapat() } } }
                is Is.ListeCikar -> listedenCikar(i, m, sesle)
                is Is.TabloTopla -> return tabloTopla(i, m, sesle)
                is Is.Doviz -> { durumY.text = "Kura bakıyorum…"; Bilgi.doviz(i.kod) { k -> if (panel === this) { val ad = mapOf("USD" to "dolar", "EUR" to "euro", "GBP" to "sterlin", "CHF" to "İsviçre frangı", "SAR" to "Suudi riyali", "RUB" to "ruble", "JPY" to "Japon yeni", "AZN" to "manat", "BGN" to "leva")[i.kod]; val y = com.bilgin.soz.SayiSoz
                    if (k == null) bitir("Merkez Bankası kuruna ulaşamadım; internete bakın.", sesle, m) else bitir((if (i.ters) "${y.yaz(i.miktar)} lira = ${y.yaz(i.miktar.divide(k.satis, java.math.MathContext(12)))} $ad" else "${y.yaz(i.miktar)} $ad = ${y.yaz(i.miktar.multiply(k.satis))} lira") + ".\n(Merkez Bankası satış kuru ${y.yaz(k.satis)}, ${k.gun})", sesle, m) } } }
                is Is.Hava -> hava(i, m, sesle)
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
                is Is.Ses -> bitir(ti.ses(i), sesle && i.yon != 0, m); is Is.Fener -> bitir(ti.fener(i.ac), sesle, m); is Is.Medya -> bitir(ti.medya(i.ne), false, m); is Is.Cevap -> bitir(i.soz, sesle, m); Is.Pil -> bitir(ti.pil(), sesle, m)
                is Is.AyarSayfasi -> { bitir(ti.ayar(i.ne), false, m); ana.postDelayed({ if (panel === this) kapat() }, 2500) }
                is Is.Ekran -> when (i.ne) {
                    "resim" -> { if (Build.VERSION.SDK_INT < 28) return false; kapat(); ana.postDelayed({ performGlobalAction(GLOBAL_ACTION_TAKE_SCREENSHOT) }, 500) }
                    "kilit" -> { if (Build.VERSION.SDK_INT < 28) return false; kapat(); ana.postDelayed({ performGlobalAction(GLOBAL_ACTION_LOCK_SCREEN) }, 300) }
                    "bildirim" -> { kapat(); performGlobalAction(GLOBAL_ACTION_NOTIFICATIONS) }
                    else -> { val e = EkranOku(c); if (Komut.yasak(e.paket)) { bitir("Bu ekranı okumam.", false, m); return true }; val y = e.yazi; if (y.isBlank()) bitir("Bu ekranda okuyacak yazı bulamadım.", sesle, m) else { bitir("Okuyorum. Susturmak için «Durdur» ya da ✕.", false, m); durD.visibility = View.VISIBLE; okuyucu?.oku(y) { if (panel === this) durD.visibility = View.GONE } } }
                }
                is Is.Bas -> { val (o, e) = basilacak(i.yazi) ?: run { if (beyinVar()) return false; bitir("Ekranda «${i.yazi}» yazan tek bir düğme bulamadım.", sesle, m); return true }
                    fun bas() = bitir(if (uygula(JSONObject().put("eylem", "tikla"), o, e)) "«${o.yazi.take(50)}» düğmesine bastım." else "Basamadım; buradan siz devam edin.", sesle, m)
                    if (Komut.riskli(o.yazi, e.paket)) onaySor("«${o.yazi.take(50)}» düğmesine basayım mı?", { bas() }, { bitir("Dokunmadım.", false, m) }) else bas() }
                Is.Yardim -> bitir("İnternet olmadan şunları yaparım:\n• «Yarın sekizde un siparişini hatırlat»\n• «Hatırlatmalarım neler», «un hatırlatmasını sil»\n• «10 dakikalık sayaç kur»\n• «Not al, Mehmet Bey 30 ekmek istedi»\n• «Alışveriş listesine süt ve yumurta ekle»\n• «Alışveriş listesini aç», «notlarımda un ara»\n• «Ahmet'i ara», «Ahmet'e geç kalacağım yaz»\n• «WhatsApp'ı aç», «geri dön», «Devam'a bas»\n• «Sesi kıs», «feneri aç», «müziği durdur»\n• «Masraf tablosuna 450 lira benzin ekle», «bu ay ne kadar harcadım»\n• «Listeye peynir ekle», «listeden sütü çıkar»\n• «Notlarımda kapı ölçüsü neydi», «dişçiyi yarın dokuza ertele»\n• «480'e yüzde 20 zam», «saat kaç», «pilim ne kadar»\n\nİnternet varken de:\n• «YouTube'da kek tarifi ara, ilk videoyu aç»\n• «Spotify'da Tarkan çal», «Trendyol'da powerbank ara»\n• «En yakın eczaneye yol tarifi ver»\n• «Hava nasıl», «50 dolar kaç lira»\n• «Bugünkü haberler», «lityum pil nedir»\n• «Trendyol'da en ucuz powerbank»\n• «WhatsApp'ta kardeşimi aç», «Claude'a sor, hamur neden ekşir»", false, m)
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
            fun yap(r: com.bilgin.soz.Anla.Sonuc): Boolean { val i = r.i; val z = r.z; val k = r.k; return try { if (i != null) isYap(i, m, sesle) else if (z != null) { zincirYap(z, m, sesle); true } else if (k is Komut.KisiAra) { kisiAra(k, m, sesle); true } else false } catch (e: Exception) { android.util.Log.w("Egemen", "kafa işi", e); bitir("Bunu yaparken bir aksilik oldu; başka türlü söyler misiniz?", sesle, m); true } }
            val bilinen = Kafa.ogrenilen(this@EkranServisi, m); if (g >= (if (ad in GOSTEREN) .5f else .7f) || bilinen != null) { val r = coz(bilinen ?: ad) ?: return false; val kolay = (g >= .9f || bilinen != null) && (r.i is Is.NotaEkle || r.i is Is.Not || r.i is Is.ListeCikar)      // «Geri al» ile dönen işte sorulmaz
                if (r.sor.isNotEmpty() && !kolay) { val t = (r.z?.singleOrNull() as? com.bilgin.soz.Zincir.Adim.TabloSatir)?.ad?.let { x -> tabloBul(x)?.let { com.bilgin.soz.ZamanSoz.buyut(x) to it.ad } }; onayla(if (t == null) r.sor else r.sor.replaceFirst("«${t.first}»", "«${t.second}»"), "Evet", "Peki, yapmadım.", m, sesle) { if (!yap(r)) bilinmedi(m, sesle, "") }; return true }; return yap(r) }
            val aday = l.filter { it.second >= .12f && it.first != "soru" }.mapNotNull { (x, _) -> coz(x)?.let { x to it } }.distinctBy { (x, r) -> r.i?.toString() ?: r.z?.toString() ?: x }; if (aday.isEmpty()) return false
            aday.singleOrNull()?.let { (x, r) -> onayla(r.sor.ifEmpty { "«${NIYET[x] ?: x}»: bunu mu istediniz?" }, "Evet", "Peki, yapmadım.", m, sesle) { Kafa.ogren(this@EkranServisi, m, x); if (!yap(r)) bilinmedi(m, sesle, "") }; return true }
            Kafa.anlamadi(this@EkranServisi, m); secTir("Tam anlayamadım. Hangisini istediniz?", aday.map { (x, r) -> (NIYET[x] ?: x) to { Kafa.ogren(this@EkranServisi, m, x); if (!yap(r)) bilinmedi(m, sesle, ""); Unit } }, "Peki.", m, sesle); return true }
        private fun bilinmedi(m: String, sesle: Boolean, neden: String) {
            // kısa bilgi sorusu: internet varsa Vikipedi'deki cümle gösterilir, uydurulmaz
            if (SesModeli.internetVar(this@EkranServisi)) com.bilgin.soz.Soru.coz(com.bilgin.soz.Zincir.temizle(m))?.let { q -> mesgul = true; durumY.text = "Bakıyorum…"; Bilgi.soru(q) { o, _ -> if (panel === this) { mesgul = false; if (o == null) bilinmediSon(m, sesle, neden) else { bitir("${o.yazi}\n(Vikipedi: ${o.ad})", sesle, m); altDugme("Sayfayı aç") { adresAc(com.bilgin.soz.Zincir.Adim.Adres("Vikipedi", emptyList(), o.adres, "")); kapat() }; altDugme("Google'da ara") { araAc(Komut.Ara("google", com.bilgin.soz.Zincir.temizle(m).trimEnd('.', '?', '!'))); kapat() } } } }; return }
            bilinmediSon(m, sesle, neden) }
        private fun bilinmediSon(m: String, sesle: Boolean, neden: String) { Kafa.anlamadi(this@EkranServisi, m)
            mesgul = false; durD.visibility = View.GONE; val n = niyet; val beyinYok = "beyin yok" in neden; if (beyinYok) { a.beyinYok = System.currentTimeMillis(); cipleriKur() }
            zincir(m)?.let { zincirYap(it, m, sesle); return }      // bilinen parçalar yapılır, bilinmeyen söylenir
            yalniz = true; try { if (n != null && !Kafa.hazirMi(this@EkranServisi)) com.bilgin.soz.Niyet.isle(n, com.bilgin.soz.Zincir.temizle(m), com.bilgin.soz.An.simdi())?.let { if (isYap(it, m, sesle)) return } } finally { yalniz = false }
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
            val c = try { startActivity(Intent(if (izin) Intent.ACTION_CALL else Intent.ACTION_DIAL, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); if (izin) "$ad aranıyor." else "$ad için arama ekranı açıldı; yeşil düğmeye basın." } catch (e: Exception) { "Arama açılamadı." }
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
            mesgul = false; durD.visibility = View.GONE; durumY.text = if (kisi?.optString("ad").isNullOrEmpty() || kisi?.isNull("ad") == true) "Başka?" else "Dinliyorum, ${kisi!!.optString("ad")}."
            Hatirlat.esitle(this@EkranServisi) { ok, y -> if (panel === this) { if (y != null) durumY.text = "⏰ Telefona kuruldu: ${Hatirlat.saatYaz(y.ms)}" + if (Hatirlat.izinVar(this@EkranServisi)) "" else " · Bildirim izni kapalı, çalamaz!" else if (!ok && c.contains("hatırlatacağım")) durumY.text = "Telefona kurulamadı; internet gelince kurulacak." } }
            balon(c, false); gecmis.add(JSONObject().put("role", "user").put("content", soru)); gecmis.add(JSONObject().put("role", "assistant").put("content", c)); while (gecmis.size > 60) gecmis.removeAt(0)
            val yine = { if (!siradaki(sesle) && sesle && a.sohbet && panel === this && dinle == null) dinleBasla(6) }
            if (a.sesli && sesle || a.sesli && a.sohbet) okuyucu?.oku(c) { yine() } else yine()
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
        private fun ozet(y: JSONObject, o: EkranOku.Oge?) = when (y.optString("eylem")) { "tikla" -> "«${(o?.yazi ?: "").ifEmpty { "adsız düğme" }.take(50)}» düğmesine basıyorum"; "yaz" -> "«${y.optString("metin").take(60)}» yazıyorum" + if (y.optBoolean("gir")) " ve gönderiyorum" else ""; "kaydir" -> "Kaydırıyorum (${y.optString("yon")})"; "ac" -> "${y.optString("uygulama")} açılıyor"; "geri" -> "Geri dönüyorum"; "ana" -> "Ana ekrana dönüyorum"; else -> "Bekliyorum" }

        private fun onaySor(m: String, evet: () -> Unit, hayir: () -> Unit) {
            durumY.text = m; if (a.sesli) okuyucu?.oku(m)
            var s: LinearLayout? = null; s = cz.satir(cz.dugme("Evet, yap", true) { akis.removeView(s); evet() }, cz.dugme("Hayır") { akis.removeView(s); hayir() }).apply { setPadding(0, cz.dp(4), 0, cz.dp(4)) }
            kay.visibility = View.VISIBLE; akis.addView(s); kay.post { kay.fullScroll(View.FOCUS_DOWN) }
        }
    }

    /** Tanımaya ipucu: komut sözleri, rehberdeki adlar, yüklü uygulamalar. Yalnız telefonun içinde kullanılır; on dakikada bir tazelenir. */
    private var ipucuSon: Pair<Long, com.bilgin.yaz.Ipucu>? = null
    private fun ipucu(): com.bilgin.yaz.Ipucu { val t = android.os.SystemClock.elapsedRealtime(); ipucuSon?.let { if (t - it.first < 600000) return it.second }
        val l = LinkedHashSet<String>()
        try { if (checkSelfPermission(Manifest.permission.READ_CONTACTS) == PackageManager.PERMISSION_GRANTED) for ((ad, _) in rehber().take(4000)) { val w = ad.split(Regex("[^\\p{L}]+")).filter { it.length > 2 }; w.take(3).forEach { l.add("$it*") }; if (w.size > 1) l.add(w.take(2).joinToString(" ") + "*") } } catch (_: Exception) {}
        try { uygulamalar().forEach { l.add(it.first + "*") } } catch (_: Exception) {}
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

    private fun uygulamalar() = packageManager.let { pm -> pm.queryIntentActivities(Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0).map { it.loadLabel(pm).toString() to it.activityInfo.packageName } }
    private fun uygulamaAc(ad: String): String? {
        val pm = packageManager; val l = uygulamalar()
        val u = Komut.uygulama(ad, l) ?: return null; val i = pm.getLaunchIntentForPackage(u.second) ?: return null
        startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return u.first + " açıldı."
    }

    /** Adresi kendi uygulamasında, yoksa tarayıcıda açar. */
    private fun adresAc(x: com.bilgin.soz.Zincir.Adim.Adres): String? { val u = android.net.Uri.parse(x.uri); for (p in x.paket + null) { if (p == null && u.scheme !in listOf("https", "http", "geo")) continue; try { startActivity(Intent(Intent.ACTION_VIEW, u).setPackage(p).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return x.soz } catch (_: Exception) {} }; return null }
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
            else -> "Google'da" to listOf(null to "https://www.google.com/search?q=$q")
        }
        for ((p, u) in adresler) try { startActivity(Intent(Intent.ACTION_VIEW, android.net.Uri.parse(u)).setPackage(p).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return "$ad «${k.aranan}» arandı." } catch (_: Exception) {}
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
    fun denemeSoz(m: String) { if (!packageName.endsWith(".deneme")) return; if (panel == null) panelAc(); if (m == "DINLE") panel?.dinleBasla() else panel?.gonder(m) }

    /** Deneme için: açık olan kendi pencerelerimizdeki yazılar ve yerleri. */
    fun dokum(): String { val a_ = JSONArray(); fun g(v: View) { if (!v.isShown) return; val m = (v.contentDescription ?: (v as? TextView)?.text ?: "").toString(); if (m.isNotEmpty()) { val o = IntArray(2); v.getLocationOnScreen(o); a_.put(JSONObject().put("m", m).put("t", (v as? TextView)?.text?.toString() ?: "").put("x", o[0] + v.width / 2).put("y", o[1] + v.height / 2)) }; if (v is ViewGroup) for (i in 0 until v.childCount) g(v.getChildAt(i)) }
        listOfNotNull(halka, menu, cip, sec, secCubuk, kalem, kalemCubuk, panel?.kok, buyuk, yazMik?.gorunum, mikYazi, mikMenu).forEach { g(it) }; return a_.toString() }

    companion object { @Volatile var BU: EkranServisi? = null; private set
        fun acik(c: Context): Boolean = BU != null || (android.provider.Settings.Secure.getString(c.contentResolver, "enabled_accessibility_services") ?: "").contains(c.packageName + "/" + EkranServisi::class.java.name)
    }
}
