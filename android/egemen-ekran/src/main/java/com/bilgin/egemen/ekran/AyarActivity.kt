package com.bilgin.egemen.ekran

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.app.TimePickerDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.os.PowerManager
import android.provider.Settings
import android.view.View
import android.view.WindowInsets
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast
import com.bilgin.defter.Defter
import com.bilgin.defter.Esitleme
import com.bilgin.soz.Isler
import java.io.File

/** Ayarlar: kısa başlıklar, tek sütun liste. Eksik izin varsa en üstte durur; tamamsa hiç görünmez. */
class AyarActivity : Activity() {
    private lateinit var a: Ayar; private lateinit var t: Tema; private lateinit var s: LinearLayout; private var baglanti = ""; private var yeni: Guncelleyici.Surum? = null; private var gunYazi = ""; private var sor = ""
    private val ARAMA get() = arrayOf(Manifest.permission.READ_CONTACTS, Manifest.permission.CALL_PHONE)

    override fun onCreate(b: Bundle?) { super.onCreate(b); a = Ayar(this); kur(); gelen(intent) }
    @Suppress("DEPRECATION")
    private fun kur() { t = Tema.sec(this); window.decorView.setBackgroundColor(t.zemin); if (Build.VERSION.SDK_INT < 35) { window.statusBarColor = t.zemin; window.navigationBarColor = t.zemin }
        if (Build.VERSION.SDK_INT >= 30) { val m = android.view.WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS or android.view.WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS; window.insetsController?.setSystemBarsAppearance(if (t.koyu) 0 else m, m) } else window.decorView.systemUiVisibility = if (t.koyu) 0 else View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR or (if (Build.VERSION.SDK_INT >= 26) View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR else 0)
        s = t.sutun().apply { setPadding(0, 0, 0, t.dp(40)) }; val k = t.sutun().apply { setBackgroundColor(t.zemin); addView(t.satir().apply { setPadding(t.dp(6), t.dp(8), t.dp(22), t.dp(4)); addView(t.simge(R.drawable.eg_geri, t.yazi, "Geri") { finish() }); addView(t.metin("Ayarlar", 26f, tip = t.baslikYazi)) }); addView(ScrollView(this@AyarActivity).apply { isVerticalScrollBarEnabled = false; addView(s) }, LinearLayout.LayoutParams(-1, 0, 1f)) }
        setContentView(FrameLayout(this).apply { setBackgroundColor(t.zemin); addView(k); setOnApplyWindowInsetsListener { v, i -> if (Build.VERSION.SDK_INT >= 35) { val x = i.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout()); v.setPadding(x.left, x.top, x.right, x.bottom) }; i } }) }
    override fun onNewIntent(i: Intent) { super.onNewIntent(i); setIntent(i); gelen(i); ciz() }
    override fun onResume() { super.onResume(); ciz(); if (a.bagli && baglanti.isEmpty()) dene() }

    /** egemen://bagla?q=https://…/v1#anahtar=… (Depo → Ayarlar → «Telefon bağla») — önce sorulur. */
    private fun gelen(i: Intent) {
        if (i.getBooleanExtra("mikrofon", false)) requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 1)
        if (i.getBooleanExtra("rehber", false)) requestPermissions(ARAMA, 2)
        val q = i.data?.takeIf { it.scheme == "egemen" }?.getQueryParameter("q") ?: return; i.data = null
        AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle("Depo'ya bağlansın mı?").setMessage("Adres: ${Uri.parse(q).host ?: "?"}\n\nBu adres sizin Depo'nuzsa «Bağla» deyin.").setPositiveButton("Bağla") { _, _ -> bagla(q) }.setNegativeButton("Vazgeç", null).show() }
    private fun bagla(q: String) { baglanti = if (a.bagla(q)) "deneniyor…" else "Bağlantı yazısı geçersiz."; ciz(); if (a.bagli) { dene(); Esitleme.simdi(this) } }
    private fun dene() = DepoAg(a).al("notlar", { baglanti = "Bağlı"; ciz() }, { baglanti = it; ciz() })
    private fun soyle(m: String) = Toast.makeText(this, m, Toast.LENGTH_LONG).show()

    // ================================================================ satırlar
    private lateinit var kart: LinearLayout
    private fun baslik(m: String) { s.addView(t.metin(m, 13f, t.kehribar, t.orta).apply { setPadding(t.dp(24), t.dp(24), t.dp(24), t.dp(8)) }); kart = t.sutun().apply { background = t.kutu(t.yuzey, 18, t.cizgi); clipToOutline = true; outlineProvider = android.view.ViewOutlineProvider.BACKGROUND }; s.addView(kart, LinearLayout.LayoutParams(-1, -2).apply { leftMargin = t.dp(16); rightMargin = t.dp(16) }) }
    private fun ekle(v: View) { if (kart.childCount > 0) kart.addView(t.cizgiY(), LinearLayout.LayoutParams(-1, maxOf(1, t.dp(1) / 2)).apply { leftMargin = t.dp(18); rightMargin = t.dp(18) }); kart.addView(v, LinearLayout.LayoutParams(-1, -2)) }
    private fun govde(m: String, ac: String, renk: Int = t.yazi) = t.satir().apply { minimumHeight = t.dp(58); setPadding(t.dp(18), t.dp(12), t.dp(14), t.dp(12)); isHapticFeedbackEnabled = false; addView(t.sutun().apply { addView(t.metin(m, 16f, renk)); if (ac.isNotEmpty()) addView(t.metin(ac, 13f, t.soluk).apply { setPadding(0, t.dp(5), t.dp(8), 0); setLineSpacing(0f, 1.2f) }) }, LinearLayout.LayoutParams(0, -2, 1f)) }
    private fun satir(m: String, ac: String = "", deger: String = "", renk: Int = t.yazi, f: () -> Unit) = ekle(govde(m, ac, renk).apply { background = t.basilir(Color.TRANSPARENT, 0); contentDescription = m; if (deger.isNotEmpty()) addView(t.metin(deger, 14.5f, t.vurgu, t.orta)); setOnClickListener { f() } })
    private fun anahtar(m: String, ac: String, v: Boolean, f: (Boolean) -> Unit) = ekle(govde(m, ac).apply { val y = t.anahtar(v, m, f); addView(y); setOnClickListener { y.toggle() } })
    private fun secenek(m: String, l: List<String>, i: Int, f: (Int) -> Unit) = ekle(t.sutun().apply { setPadding(t.dp(18), t.dp(14), t.dp(18), t.dp(14)); addView(t.metin(m, 16f)); addView(Sarmal(this@AyarActivity, t.dp(8)).apply { l.forEachIndexed { k, x -> addView(t.cip(x, k == i) { f(k) }) } }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(10) }) })
    /** Geri dönüşü olmayan iş: ilk dokunuş sorar, ikincisi yapar. */
    private fun ikiDokunus(m: String, ac: String, f: () -> Unit) = satir(if (sor == m) "Emin misiniz? Yeniden dokunun" else m, ac, renk = t.tehlike) { if (sor == m) { sor = ""; f() } else sor = m; ciz() }

    // ================================================================ sayfa
    private fun ciz() { hal = halNe(); s.removeAllViews(); eksikler()
        if (yeni != null || Guncelleyici.suruyor || intent?.getBooleanExtra("guncelle", false) == true) guncelleme()
        baslik("Görünüm"); secenek("Renk", listOf("Açık", "Koyu", "Telefona uyar"), listOf(1, 2, 0).indexOf(a.tema).coerceAtLeast(0)) { a.tema = listOf(1, 2, 0)[it]; kur(); ciz() }; secenek("Yazı boyu", listOf("Küçük", "Orta", "Büyük"), a.yaziBoy.coerceIn(0, 2)) { a.yaziBoy = it; ciz() }
        if (a.yazMik) hareketler()
        Tarayici.hepsi(this).let { l -> if (l.isNotEmpty()) { baslik("Tarayıcı"); secenek("İnternet sayfaları nerede açılsın", listOf("Telefonun varsayılanı") + l.map { it.first }, if (a.tarayici.isEmpty()) 0 else l.indexOfFirst { it.second == a.tarayici } + 1) { a.tarayici = if (it == 0) "" else l[it - 1].second; ciz() }; anahtar("Haberi tarayıcımda da aç", "«Haberleri bul» deyince haber sayfası seçtiğiniz tarayıcıda açılır, başlıklar Egemen'in kartında durur", a.haberTarayici) { a.haberTarayici = it }; anahtar("«Ara», «bak» deyince tarayıcımı aç", "Kapalıyken Egemen kısa cevabı kendi kartında gösterir", a.araTarayici) { a.araTarayici = it } } }
        baslik("Depo ile eşitleme"); val (n, b) = Defter.al(this).say()
        satir(if (a.bagli) "Depo" else "Depo bağlı değil", if (a.bagli) (Uri.parse(a.adres).host ?: "") + (if (baglanti.isNotEmpty() && baglanti != "Bağlı") "\n$baglanti" else "") else "Depo'yu bu telefonda açın: Ayarlar → «Telefon bağla» → «Bu telefonu bağla».", if (baglanti == "Bağlı") "Bağlı" else "") { baglantiYaz() }
        if (a.bagli) { anahtar("Mobil veride de eşitle", "Kapalıyken yalnız Wi-Fi'de eşitlenir", a.mobilEsit) { a.mobilEsit = it; Esitleme.ayarDegisti(this); ciz() }
            satir(if (Esitleme.suruyor) "Eşitleniyor…" else "Şimdi eşitle", "$n not" + (if (b > 0) ", $b tanesi bekliyor" else "") + (if (a.esitSon > 0) " · son: " + Hatirlat.saatYaz(a.esitSon) else "") + (if (Esitleme.hata.isNotEmpty()) "\n" + Esitleme.hata else "")) { if (Esitleme.izinli(this)) Esitleme.simdi(this) { if (!isFinishing) ciz() } else soyle("Wi-Fi yok. Mobil veride de eşitlensin isterseniz üstteki ayarı açın.") } }
        (Defter.al(this).cop().size + Defter.al(this).tabloCop().size).let { c -> satir("Silinenler", if (c == 0) "Çöp kutusu boş" else "$c öğe, 30 gün durur") { startActivity(Kisayol.niyet(this, "cop")) } }
        yedek(); hatirlatma(); mikrofon(); kafa(); anlamadiklari(); ogrenilenler(); dogalSes(); anlam(); ceviri(); fazlasi(); kisayollar()
        baslik("Kenar düğmesi"); anahtar("Kenar düğmesi", if (a.yazMik && a.mikHep) "İkinci düğme. Mikrofon düğmesinden aynı menü açılabildiği için gerekmez" else "Her uygulamada kenarda durur. Dokununca menü açılır, basılı tutunca dinler", a.dugme) { a.dugme = it }; asistan(); anahtar("Seçtiğim yazıyı nota ekle", "Başka uygulamada yazı seçince «Nota gönder» çıkar", a.secince) { a.secince = it; ciz() }; anahtar("Kopyaladığımı tanısın", "IBAN, kargo numarası, telefon ya da tarih kopyalayıp Egemen'i açınca nota eklemeyi önerir", a.pano) { a.pano = it }; anahtar("Banka bildiriminden masraf", if (a.harcama && a.harcamaYok.isNotEmpty()) "${a.harcamaYok.size} uygulamaya bakılmıyor" else "Kartla harcama bildirimi gelince «Masrafa yaz» diye sorar. Siz onaylamadan yazmaz, bildirimler telefondan çıkmaz", a.harcama) { a.harcama = it; if (!it) a.harcamaYok = emptySet(); EkranServisi.BU?.bildirimDinle(); EkranServisi.BU?.uyariCiz(); ciz() }; anahtar("Kargo bildirimlerini izle", "«Kargom nerede» deyince son gelen bildirime göre söyler. Telefondan çıkmaz", a.kargo) { a.kargo = it; if (!it) a.kargolar = emptyList(); EkranServisi.BU?.bildirimDinle() }; anahtar("Sesli cevap", "Kapalıyken yalnız yazıyla cevap verir", a.sesli) { a.sesli = it }
        if (!(yeni != null || Guncelleyici.suruyor || intent?.getBooleanExtra("guncelle", false) == true)) guncelleme()
        eskiler() }
    /** Seçimi yalnız telefonun kendi ayar sayfasında, kullanıcı yapar. */
    private fun asistan() { val v = AsistanActivity.secili(this) ?: return; satir("Güç düğmesine basılı tutunca", if (v) "Egemen dinler. Değiştirmek için dokunun" else "Şimdi telefonun kendi yardımcısı açılıyor. Egemen dinlesin isterseniz dokunun, «Varsayılan asistan uygulaması»ndan Egemen'i seçin", if (v) "Egemen" else "Seç") { ac(AsistanActivity.sayfa(this)) } }
    // ---- yedek
    private var yedekSuruyor = false
    private fun yedek() { baslik("Yedek"); val y = a.yedekYeri; val yer = if (y.isEmpty()) "" else try { Uri.decode(y).substringAfterLast(':').substringAfterLast('/').ifEmpty { "Telefon" } } catch (_: Exception) { "Klasör" }
        if (y.isEmpty()) { satir("Haftalık yedek", "Notlar, tablolar, resimler ve hatırlatmalar haftada bir seçtiğiniz klasöre kopyalanır", "Klasör seç") { yedekSec() } }
        else { satir(if (yedekSuruyor) "Yedekleniyor…" else "Şimdi yedekle", if (a.yedekHata.isNotEmpty()) a.yedekHata else if (a.yedekSon > 0) "Son: " + Hatirlat.saatYaz(a.yedekSon) + (if (a.yedekOzet.isNotEmpty()) "\n" + a.yedekOzet else "") else "", renk = if (a.yedekHata.isNotEmpty()) t.tehlike else t.yazi) { yedekAl() }
            satir("Yedek klasörü", "Haftada bir yazılır, son ${Yedek.DURAN} yedek durur. Kilitli notlar da yedeğe girer", yer) { yedekSec() }; ikiDokunus("Haftalık yedeği kapat", "Alınmış yedekler klasörde kalır") { try { contentResolver.releasePersistableUriPermission(Uri.parse(y), 3) } catch (_: Exception) {}; a.yedekYeri = ""; a.yedekHata = ""; Yedek.kur(this); ciz() } }
        satir("Yedekten geri al", "Yalnız eksik olanlar eklenir; var olanlara dokunulmaz") { dosyaAc(Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*").putExtra(Intent.EXTRA_MIME_TYPES, arrayOf("application/zip", "application/x-zip-compressed", "application/octet-stream")), 82) } }
    @Suppress("DEPRECATION") private fun dosyaAc(i: Intent, no: Int) = try { startActivityForResult(i, no) } catch (_: Exception) { soyle("Bu telefonda dosya seçme sayfası açılamadı.") }
    private fun yedekSec() { soyle("Klasörün içinde «Bu klasörü kullan»a dokunun."); dosyaAc(Intent(Intent.ACTION_OPEN_DOCUMENT_TREE).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION or Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION).apply { if (Build.VERSION.SDK_INT >= 26) putExtra(android.provider.DocumentsContract.EXTRA_INITIAL_URI, android.provider.DocumentsContract.buildDocumentUri("com.android.externalstorage.documents", "primary:Documents")) }, 81) }
    private fun yedekAl() { if (yedekSuruyor) return; yedekSuruyor = true; ciz(); Yedek.simdi(this) { h -> yedekSuruyor = false; if (!isFinishing) { ciz(); soyle(h ?: "Yedek alındı.") } } }
    @Deprecated("") override fun onActivityResult(k: Int, s: Int, i: Intent?) { super.onActivityResult(k, s, i); val u = i?.data; if (s != RESULT_OK || u == null) return
        if (k == 81) { try { contentResolver.takePersistableUriPermission(u, Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION); a.yedekYeri = u.toString(); a.yedekHata = ""; Yedek.kur(this); yedekAl() } catch (_: Exception) { soyle("Bu klasör kullanılamıyor; başka bir klasör seçin.") } }
        if (k == 82) { soyle("Yedek okunuyor…"); Thread { val r = try { contentResolver.openInputStream(u)?.use { Yedek.geriAl(applicationContext, it) } } catch (_: Exception) { null }; runOnUiThread { if (!isFinishing) { ciz(); AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle(if (r == null) "Bu dosya Egemen yedeği değil" else "Geri alındı").setMessage(if (r == null) "Adı «Egemen-yedek» ile başlayan dosyayı seçin." else "Eklenen: ${r.yazi}.").setPositiveButton("Tamam", null).show() } } }.start() } }
    private fun baglantiYaz() { val g = EditText(this).apply { hint = "https://…/v1#anahtar=…" }; AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle("Bağlantı yazısı").setMessage("Kolay yol: Depo'yu bu telefonda açıp «Telefon bağla» demek.").setView(g).setPositiveButton("Bağla") { _, _ -> bagla(g.text.toString()) }.setNegativeButton("Vazgeç", null).show() }

    /** Çalışmayı engelleyen eksikler: yalnız eksik olan görünür. */
    private fun eksikler() { val l = ArrayList<Triple<String, String, () -> Unit>>()
        if (!Hatirlat.izinVar(this)) l.add(Triple("Bildirim izni kapalı", "Hatırlatmalar çalamaz. Açmak için dokunun.") { bildirimIzni() })
        if (Build.VERSION.SDK_INT >= 31 && !(getSystemService(ALARM_SERVICE) as android.app.AlarmManager).canScheduleExactAlarms()) l.add(Triple("Alarm izni kapalı", "Hatırlatmalar geç çalabilir. Açmak için dokunun.") { ac(Intent(Settings.ACTION_REQUEST_SCHEDULE_EXACT_ALARM, Uri.parse("package:$packageName"))) })
        if (Build.VERSION.SDK_INT >= 34 && !(getSystemService(NOTIFICATION_SERVICE) as android.app.NotificationManager).canUseFullScreenIntent()) l.add(Triple("Tam ekran alarm izni kapalı", "Ekran kapalıyken alarm sayfası açılmayabilir, yalnız sesi gelir. Açmak için dokunun.") { ac(Intent(Settings.ACTION_MANAGE_APP_USE_FULL_SCREEN_INTENT, Uri.parse("package:$packageName"))) })
        if (!(getSystemService(POWER_SERVICE) as PowerManager).isIgnoringBatteryOptimizations(packageName)) l.add(Triple("Pil kısıtlaması açık", "Telefon Egemen'i uyutup hatırlatmayı geciktirebilir. Dokunun, «Kısıtlama yok» ya da «İzin ver»i seçin.") { ac(Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS)) })
        if (!EkranServisi.acik(this)) l.add(Triple("Ekran yardımcısı kapalı", "Klavye mikrofonu ve kenar düğmesi için gerekli. Dokunun → «Yüklü uygulamalar» → «Egemen ekran yardımcısı» → açın.\n«Kısıtlanmış ayar» derse: Uygulama bilgisi → sağ üstte ⋮ → «Kısıtlanmış ayarlara izin ver».") { ac(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS)) })
        if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) l.add(Triple("Mikrofon izni yok", "Konuşarak yazmak için dokunup izin verin.") { requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 1) })
        if (l.isEmpty()) return; baslik("Eksik olanlar"); for ((m, c, f) in l) satir(m, c, "Aç", t.tehlike) { f() } }
    private fun ac(i: Intent) { try { startActivity(i) } catch (_: Exception) { try { startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName"))) } catch (_: Exception) {} } }
    private fun bildirimIzni() { if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED && !a.izinSoruldu) { a.izinSoruldu = true; requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 3) } else ac(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName)) }

    private fun yazdir(b: String, ipucu: String, simdi: String, ac: String = "", f: (String) -> Unit) { val g = EditText(this).apply { hint = ipucu; setText(simdi); setSingleLine() }; AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle(b).apply { if (ac.isNotEmpty()) setMessage(ac) }.setView(g).setPositiveButton("Tamam") { _, _ -> f(g.text.toString()) }.setNegativeButton("Vazgeç") { _, _ -> ciz() }.setOnCancelListener { ciz() }.show() }
    private fun hatirlatma() { baslik("Hatırlatma"); val m = a.sabah; anahtar("Sabah özeti", if (m >= 0) "Her sabah " + Isler.saatEki("%02d:%02d".format(m / 60, m % 60)) + " o günü kısaca söyler" else "Kapalı", m >= 0) { a.sabah = if (it) 480 else -1; Sabah.kur(this); ciz() }
        if (m >= 0) satir("Özet saati", "", "%02d:%02d".format(m / 60, m % 60)) { TimePickerDialog(this, ZamanSayfasi.tema(t), { _, h, d -> a.sabah = h * 60 + d; Sabah.kur(this); ciz() }, m / 60, m % 60, true).show() }
        if (m >= 0) { anahtar("Özete havayı da ekle", if (a.sabahHava) a.sehir else "Şehrinizin o günkü havası", a.sabahHava) { v -> if (!v) { a.sabahHava = false; ciz() } else yazdir("Hangi şehir?", "Çankırı", a.sehir) { s -> if (s.isNotBlank()) { a.sehir = s.trim(); a.sabahHava = true }; ciz() } }
            anahtar("Özete haberleri de ekle", if (a.sabahHaber.isEmpty()) "Seçtiğiniz konulardan birkaç başlık" else if (a.sabahHaber == "*") "Günün haberleri" else a.sabahHaber, a.sabahHaber.isNotEmpty()) { v -> if (!v) { a.sabahHaber = ""; ciz() } else yazdir("Hangi konular?", "teknoloji, Çankırı", "", "Virgülle ayırın. Boş bırakırsanız günün haberleri gelir.") { s -> a.sabahHaber = s.trim().ifEmpty { "*" }; ciz() } } }
        if (otoBaslat()) satir("Otomatik başlatma", "Telefon Egemen'i kapatsa da hatırlatma çalsın. Açılan sayfada Egemen'i açın", "Aç") { otoBaslatAc() }
        satir("Alarm sesi", "Alarm ve hatırlatmada bu çalar", AlarmSes.ad(this, null)) { startActivity(Kisayol.niyet(this, "alarm_ses")) }; anahtar("En yüksek sesle çalsın", "Telefonun sesi kısık olsa da. Kapatınca ses eski hâline döner", AlarmSes.enYuksek(this)) { AlarmSes.enYuksek(this, it) }
        anahtar("İlk «Tamam»dan sonra bir daha çalsın", "Uyuyakalırsanız diye 3 dakika sonra yine çalar. İkinci «Tamam» tamamen kapatır", AlarmSes.ikiTamam(this)) { AlarmSes.ikiTamam(this, it) }
        satir("Çalıyor mu, dene", "10 saniye sonra yüksek sesle çalar; ekranı kapatıp bekleyin") { Hatirlat.dene(this); soyle("Ekranı kapatın. 10 saniye sonra çalacak.") } }

    /** Bazı telefonlar ayrı bir «otomatik başlatma» izni ister; açık mı diye sorulamaz, o yüzden sayfası açılır. */
    private fun otoBaslat(): Boolean { val u = Build.MANUFACTURER.lowercase(java.util.Locale.ROOT); return listOf("oppo", "realme", "oneplus", "xiaomi", "redmi", "vivo", "huawei", "honor").any { it in u } }
    private fun otoBaslatAc() { for ((p, c) in listOf("com.oplus.battery" to "com.oplus.startupapp.view.StartupAppListActivity", "com.coloros.safecenter" to "com.coloros.safecenter.startupapp.StartupAppListActivity", "com.coloros.safecenter" to "com.coloros.safecenter.permission.startup.StartupAppListActivity", "com.oppo.safe" to "com.oppo.safe.permission.startup.StartupAppListActivity", "com.miui.securitycenter" to "com.miui.permcenter.autostart.AutoStartManagementActivity", "com.vivo.permissionmanager" to "com.vivo.permissionmanager.activity.BgStartUpManagerActivity", "com.huawei.systemmanager" to "com.huawei.systemmanager.startupmgr.ui.StartupNormalAppListActivity")) try { startActivity(Intent().setClassName(p, c)); return } catch (_: Exception) {}
        soyle("«Pil kullanımı»na girip «Otomatik başlat»ı açın."); ac(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName"))) }
    private fun kisayollar() { if (Build.VERSION.SDK_INT < 26) return; baslik("Hızlı not"); satir("Ana ekrana ekle", "Sıradaki hatırlatmalar, konuşarak not ve yeni not düğmesi", "Ekle") { if (!Kisayol.aracEkle(this)) soyle("Ana ekranda boş yere basılı tutun → Araçlar → Egemen.") }
        if (Build.VERSION.SDK_INT >= 33) satir("Yukarıdan inen düğmelere ekle", "Ekranı üstten indirince «Yeni not» çıkar", "Ekle") { Kisayol.hizliEkle(this) { v -> soyle(if (v) "Eklendi." else "Eklenmedi.") } }; if (Build.VERSION.SDK_INT >= 33) satir("«Egemen'e söyle» düğmesi", "Ekranı üstten indirip dokununca Egemen dinler", "Ekle") { Kisayol.soyleEkle(this) { v -> soyle(if (v) "Eklendi." else "Eklenmedi.") } } }

    /** Düğmenin her hareketi istenen işe bağlanır. */
    private fun hareketler() { baslik("Mikrofon düğmesine dokununca"); val l = listOf("yaz" to "Yaz", "asistan" to "Asistan", "ayar" to "Ayarlar", "menu" to "Menü", "yeni" to "Yeni not", "notlar" to "Notlarım", "hatirlat" to "Hatırlatmalar", "yok" to "Bir şey yapma")
        for ((n, ad) in listOf(1 to "Bir dokunuş", 2 to "Çift dokunuş", 0 to "Basılı tutma", 3 to "Üç dokunuş")) { val x = if (n == 1) l.dropLast(1) else l; val i = x.indexOfFirst { it.first == a.hareket(n) }; satir(ad, "", x[i.coerceAtLeast(0)].second) { AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle(ad).setSingleChoiceItems(x.map { it.second }.toTypedArray(), i) { g, k -> a.hareketYaz(n, x[k].first); g.dismiss(); ciz() }.setNegativeButton("Vazgeç", null).show() } }
        if ((0..3).any { a.hareketDegisti(it) }) satir("İlk hâline getir", "Bir dokunuş yazar, çift dokunuş asistanı açar, basılı tutmak ayarları açar, üç dokunuş menüyü açar") { a.hareketSil(); ciz() } }
    private fun mikrofon() { baslik("Mikrofon"); secenek("Egemen'de yazı yerine dokununca", listOf("Önce mikrofon", "Klavye ve mikrofon"), a.giris.coerceIn(0, 1)) { a.giris = it; ciz() }; val hz = SesModeli.hazirMi(this); anahtar("Klavyede mikrofon", "Her uygulamada klavye açılınca çıkar; dokunup konuşun, yazıya döker", a.yazMik) { a.yazMik = it; if (it) SesModeli.oto(this); ciz() }; if (!a.yazMik) return; anahtar("Hep ekranda dursun", "Klavye kapalıyken de durur. Ne yapacağını yukarıdaki «Mikrofon düğmesine dokununca» bölümünden seçersiniz", a.mikHep) { a.mikHep = it; EkranServisi.BU?.mikrofonuYenile(); ciz() }; anahtar("Hep hazır beklesin", "Basınca beklemeden dinler, çabuk cevap verir. Telefonun belleğinde yer tutar", a.hazirBekle) { a.hazirBekle = it }
        val bo = listOf(38, 46, 56); secenek("Boyu", listOf("Küçük", "Orta", "Büyük"), bo.indexOf(a.mikBoy).coerceAtLeast(0)) { a.mikBoy = bo[it]; ciz() }; satir("Yerini başa al", "Kaybolursa ya da yanlış yerdeyse. Parmağınızla sürükleyip taşıyabilirsiniz") { a.mikYerSil(); EkranServisi.BU?.mikrofonuYenile(); soyle("İlk yerine alındı.") }
        if (a.mikGizli.isNotEmpty()) satir("Gizlenen uygulamalarda göster", "${a.mikGizli.size} uygulamada gizli") { a.mikGizli = emptySet(); ciz() }
        anahtar("Yapay zekâya sormadan gönder", "Claude, ChatGPT, Gemini gibi uygulamalarda «gönder» deyince hemen gönderir. İnsanlara giden mesajda hep sorar", a.yzSormadan) { a.yzSormadan = it }
        if (hz && Kulak.uygun(this)) anahtar("Yabancı adları ikinci kez dinle", Kulak.paket.durum.ifEmpty { if (Kulak.paket.hazirMi(this)) "Yazı çıktıktan sonra Gemini, Bluetooth gibi adlara yeniden bakar. Sesiniz telefondan çıkmaz" else "Bir kez ${boyYazi(Kulak.paket.boyut)} iner. Gemini, Bluetooth gibi adları daha doğru yazar" }, a.kulak) { a.kulak = it; if (it) Kulak.oto(this) else { Kulak.paket.durdur(this); Kulak.birak() }; ciz() }
        anahtar("Gürültüde sözümün bittiğini anla", "Makine sesi varken asistan sözünüzü yarıda kesmesin diye", a.gurultu) { a.gurultu = it }
        if (hz) { anahtar("Hep telefonda yaz", "Sesiniz telefondan çıkmaz. Kapalıyken internet varken daha doğru yazar", a.mikTelefonda) { a.mikTelefonda = it } }
        else satir(if (SesModeli.suruyor) "İnternetsiz çalışma iniyor" else "İnternetsiz çalışmayı indir", if (SesModeli.durum.isNotEmpty()) SesModeli.durum else "Bir kez ${SesModeli.BOYUT / 1000000} MB iner; sonra internet olmadan da yazar", if (SesModeli.suruyor) "Durdur" else "İndir") { if (SesModeli.suruyor) SesModeli.durdur() else SesModeli.indir(this) } }
    /** Anlaşılmayan sözler: telefondan çıkmaz, kullanıcı isterse kendisi paylaşır. */
    private fun anlamadiklari() { val l = Kafa.anlamadiklari(this); if (l.isEmpty()) return
        satir("Anlamadığım sözler: ${l.size}", "Yalnız bu telefonda durur. Paylaşırsanız Egemen'e öğretilebilir", "Paylaş") { startActivity(Intent.createChooser(Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, "Egemen'in anlamadığı sözler:\n" + l.joinToString("\n") { "• $it" }), null)) }
        ikiDokunus("Bu listeyi temizle", "«${l.last().take(60)}» ve öncekiler silinir") { Kafa.anlamadiSil(this); ciz() } }
    // ---- 1.0.40: Egemen'in sizden öğrendikleri; hepsi görülür, tek tek silinir
    private fun sil(b: String, l: List<Pair<String, () -> Unit>>) { AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle(b).setItems(l.map { it.first }.toTypedArray()) { _, i -> AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle("Unutayım mı?").setMessage(l[i].first).setPositiveButton("Unut") { _, _ -> l[i].second(); ciz() }.setNegativeButton("Vazgeç", null).show() }.setNegativeButton("Kapat", null).show() }
    private fun ogrenilenler() { baslik("Sizden öğrendikleri"); val c = this; val s = Ogrenme.sozluk(c)
        satir("Sözlüğünüz" + if (s.isEmpty()) "" else ": ${s.size} ad", "Mikrofonun yanlış yazdığı adlar. Yazdığını elle düzeltince kendisi de öğrenir", "Ekle") { yazdir("Doğru yazılışı", "Ugreen", "", "Mikrofonun hep yanlış yazdığı ad") { ad -> if (ad.isBlank()) ciz() else yazdir("Mikrofon nasıl yazıyor?", "yugrin", "", "Biliyorsanız yazın, bilmiyorsanız boş bırakın") { d -> Ogrenme.sozlukYaz(c, com.bilgin.soz.Sozluk.ekle(Ogrenme.sozluk(c), ad, d)); ciz() } } }
        if (s.isNotEmpty()) satir("Sözlükteki adları gör", s.takeLast(4).joinToString(", ") { it.ad }, "Gör") { sil("Dokununca silinir", s.map { x -> (x.ad + if (x.duyulan.isEmpty()) "" else " (${x.duyulan.joinToString(", ")})") to { Ogrenme.sozlukYaz(c, Ogrenme.sozluk(c) - x) } }) }
        satir("İş öğret", "Adını yazın, işi bir kez kendiniz yapın; Egemen izler. Sonra adını söyleyince kendisi yapar", "Öğret") { val e = EkranServisi.BU; if (e == null) soyle("Önce ekran yardımcısını açın.") else yazdir("İşin adı", "Fatura sorgulama", "") { ad -> if (ad.isBlank()) ciz() else e.ogret(com.bilgin.soz.ZamanSoz.buyut(ad.trim())) } }
        val b = Ogrenme.isler(c); if (b.isNotEmpty()) satir("Ezberlediği işler: ${b.size}", b.takeLast(4).joinToString(", ") { it.ad }, "Gör") { sil("Dokununca silinir", b.map { x -> "${x.ad} · ${x.adimlar.size} adım" to { Ogrenme.isSil(c, x) } }) }
        val h = Ogrenme.hatira(c).hepsi; if (h.isNotEmpty()) satir("Düzelttiğiniz sözler: ${h.size}", "Aynısını söyleyince doğrusunu yapar", "Gör") { sil("Dokununca silinir", h.reversed().map { x -> "«${x.soz}» → ${x.dogru}" to { Ogrenme.hatira(c).sil(x); Ogrenme.hatiraYaz(c) } }) }
        val k = Ogrenme.kapatici(c).hepsi; if (k.isNotEmpty()) satir("Kapatmayı öğrendiği sayfalar: ${k.size}", "Öne gelen reklamları sizin kapattığınız gibi kapatır", "Gör") { sil("Dokununca silinir", k.map { x -> ((try { packageManager.getApplicationLabel(packageManager.getApplicationInfo(x.paket, 0)).toString() } catch (_: Exception) { x.paket }) + ": " + x.yazi.ifEmpty { "köşedeki simge" }) to { Ogrenme.kapatici(c).sil(x); Ogrenme.kapaticiYaz(c) } }) } }
    /** Dağınık sözü anlayan küçük, internetsiz model. */
    private fun kafa() { if (Kafa.BOYUT == 0L) return; baslik("Söz anlama"); val mb = Kafa.BOYUT / 1000000
        if (Kafa.hazirMi(this)) { satir("Egemen'in kafası", "Kalıba uymayan sözü de anlamaya çalışır. İnternetsiz çalışır, sözünüz telefondan çıkmaz", "Açık") {}; Kafa.ogrenilenSayi(this).let { n -> if (n > 0) ikiDokunus("Öğrendiklerini unut", "«Hangisini istediniz?» sorusuna verdiğiniz $n cevabı hatırlıyor") { Kafa.unut(this); ciz() } }; ikiDokunus("Kafayı kaldır", "$mb MB yer açılır; Egemen yalnız bildiği kalıpları anlar") { Kafa.sil(this); ciz() } }
        else satir(if (Kafa.suruyor) "Egemen'in kafası iniyor" else "Egemen'in kafasını indir", if (Kafa.durum.isNotEmpty()) Kafa.durum else "Bir kez $mb MB iner; sonra dağınık sözü internetsiz anlar", if (Kafa.suruyor) "Durdur" else "İndir") { if (Kafa.suruyor) Kafa.durdur() else Kafa.indir(this) } }

    // ---- 1.0.39: istenirse indirilen bölümler
    private fun boyYazi(b: Long) = if (b > 1_000_000_000) "%.1f GB".format(java.util.Locale("tr", "TR"), b / 1e9) else "${b / 1_000_000} MB"
    /** İndirme satırı; mobil veride büyük dosya için bir kez sorar. */
    private fun paketIndir(p: Paket, ad: String, ac: String) { val b = boyYazi(p.boyut); val sorulu = sor == ad
        satir(if (p.suruyor) "$ad iniyor" else if (sorulu) "Mobil veriyle $b inecek. Yeniden dokunun" else ad, p.durum.ifEmpty { ac }, if (p.suruyor) "Durdur" else "İndir\n$b") { if (p.suruyor) p.durdur(this) else if (p.boyut > 200_000_000 && !sorulu && (getSystemService(CONNECTIVITY_SERVICE) as android.net.ConnectivityManager).isActiveNetworkMetered) { sor = ad } else { sor = ""; p.indir(this) }; ciz() } }
    private var dinleyen: com.bilgin.egemen.ekran.Okuyucu? = null
    private fun dogalSes() { baslik("Sesli cevap"); val p = SesUret.paket
        if (!p.hazirMi(this)) { paketIndir(p, "Doğal Türkçe ses", "Seçtiğiniz üç insan sesi. Bir kez iner, internetsiz konuşur"); return }
        anahtar("Doğal ses", "Kapalıyken telefonun kendi sesi konuşur", a.dogalSes) { a.dogalSes = it; ciz() }; if (!a.dogalSes) return
        secenek("Hangi ses konuşsun", SesUret.SES.map { it.second }, SesUret.SES.indexOfFirst { it.first == a.dogalAd }.coerceAtLeast(0)) { a.dogalAd = SesUret.SES[it].first; ciz(); SesUret.oku(this, "Merhaba. Saat 09:30'da dişçi randevunuz var. Akşam eve dönerken un almayı unutmayın.", {}) { soyle("Ses çalınamadı.") } }
        val hz = listOf(.92f, 1.05f, 1.2f); secenek("Konuşma hızı", listOf("Yavaş", "Olağan", "Hızlı"), hz.indices.minByOrNull { kotlin.math.abs(hz[it] - a.dogalHiz) } ?: 1) { a.dogalHiz = hz[it]; ciz(); SesUret.oku(this, "Bu hızda konuşacağım.", {}) {} }
        ikiDokunus("Doğal sesi kaldır", "${boyYazi(p.boyut)} yer açılır") { SesUret.birak(); p.sil(this); ciz() } }
    private fun anlam() { baslik("Not arama"); val p = Anlam.paket
        if (!p.hazirMi(this)) { paketIndir(p, "Notu anlamından bulma", "Aynı sözcüğü yazmasanız da ilgili notu bulur: «wifi kutusu» deyince «modem» yazan not çıkar. İnternetsiz"); return }
        anahtar("Notu anlamından bul", "Arama sonuçlarının altında «Bununla ilgili olabilir» diye çıkar", a.anlamAra) { a.anlamAra = it; if (it) Anlam.tazele(this, 500); ciz() }
        ikiDokunus("Bu özelliği kaldır", "${boyYazi(p.boyut)} yer açılır. Notlarınıza dokunulmaz") { Anlam.birak(this); p.sil(this); ciz() } }
    private var diller: Set<String>? = null; private var dilIniyor = ""
    private fun dilBak() = Ceviri.inenler { diller = it; if (!isFinishing) ciz() }
    private fun ceviri() { baslik("Çeviri"); anahtar("İnternetsiz çeviri", "«Bunu İngilizceye çevir» deyin. Yazı seçerken «Çevir» düğmesi de çıkar", a.ceviri) { v -> a.ceviri = v; ciz(); if (v) dilIndir(listOf("en", "tr")) }; if (!a.ceviri) return
        val d = diller; if (d == null) { dilBak(); return }; val ad = com.bilgin.soz.Cevir.DIL; satir("Diller", if (dilIniyor.isNotEmpty()) "${ad[dilIniyor]} iniyor…" else "Türkçe" + d.filter { it != "tr" }.mapNotNull { ad[it] }.joinToString("") { ", $it" } + ". Dil başına yaklaşık 30 MB", "Seç") {
            val k = ad.keys.filter { it != "tr" && it != "en" }; val s = k.map { it in d }.toBooleanArray(); AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle("Hangi diller dursun?").setMultiChoiceItems(k.map { ad[it] }.toTypedArray(), s) { _, i, v -> s[i] = v }.setPositiveButton("Tamam") { _, _ -> k.forEachIndexed { i, x -> if (!s[i] && x in d) Ceviri.sil(x) { dilBak() } }; dilIndir(k.filterIndexed { i, x -> s[i] && x !in d }) }.setNegativeButton("Vazgeç", null).show() } }
    private fun dilIndir(l: List<String>) { val x = l.firstOrNull() ?: run { dilIniyor = ""; dilBak(); return }; dilIniyor = x; if (!isFinishing) ciz(); Ceviri.indir(x) { ok -> if (!ok && !isFinishing) soyle("${com.bilgin.soz.Cevir.DIL[x]} inemedi, internet var mı?"); dilIndir(if (ok) l.drop(1) else emptyList()) } }
    /** İstenince açılan, istenince kapanan ek bölümler. */
    private fun fazlasi() { baslik("Ek bölümler"); val k = Baska.kurulu(this, Baska.DICIO)
        anahtar("Dicio (öteki asistan)", if (!a.dicio) "Açık kaynaklı, Türkçe bilen ayrı bir asistan. Açınca menüye gelir" else if (k) "Menüde duruyor. Kendi ayarından dili Türkçe seçin" else "Telefonda yok. Aşağıdan kurun", a.dicio) { v -> a.dicio = v; ciz(); if (v && !Baska.kurulu(this, Baska.DICIO)) { if (!Baska.magaza(this, Baska.DICIO)) soyle("Mağaza açılamadı.") } }
        if (a.dicio && !k) satir("Dicio'yu kur", "Google Play sayfası açılır", "Kur") { if (!Baska.magaza(this, Baska.DICIO)) soyle("Mağaza açılamadı.") }; if (!a.dicio && k) satir("Dicio'yu telefondan kaldır", "Kaldırmayı telefon ayrıca sorar", "Kaldır") { if (!Baska.kaldir(this, Baska.DICIO)) soyle("Kaldırma sayfası açılamadı.") }
        anahtar("Komut satırı", if (a.komutSatiri) "Menüde duruyor. Notlarınıza dokunan komut çalışmaz" else "Telefonun komutlarını yazarak çalıştırma. Açınca menüye gelir", a.komutSatiri) { a.komutSatiri = it; ciz() }
        if (a.komutSatiri) satir("Komut satırını aç", "Hazır düğmeler de var: boş yer, bellek, internet denemesi", "Aç") { startActivity(Intent(this, KomutActivity::class.java)) } }
    private fun guncelleme() { baslik("Sürüm"); val y = yeni; val m = Guncelleyici.durum.ifEmpty { gunYazi }
        if (y != null) satir("Yeni sürüm hazır: ${y.ad}", m.ifEmpty { "${y.boyut / 1000000} MB" }, "Güncelle") { guncelle(y) } else satir("Egemen ${Guncelleyici.surumum(this)}", m, if (Guncelleyici.suruyor) "" else "Yenisi var mı?") { if (!Guncelleyici.suruyor) bak() }
        satir("Bu telefon", telefonum()) {}
        anahtar("Kendiliğinden güncellensin", if (Guncelleyici.izinVar(this)) "Ekran kapalıyken kurulur" else "Bir kereliğine izin gerekiyor; dokununca sorulur", Guncelleyici.oto(this)) { Guncelleyici.otoYaz(this, it); if (it && !Guncelleyici.izinVar(this)) Guncelleyici.izinAc(this) }
        satir("Bilgiler nereden geliyor", "Hava: Open-Meteo · Döviz: Merkez Bankası · Deprem: AFAD · Bilgi: Vikipedi (CC BY-SA) · Haber: AA, NTV, TRT Haber, Google Haberler · Namaz vakti: telefonda hesap · Söz anlama: MASSIVE (Amazon, CC BY 4.0) · Ses tanıma: turkishai ve oayk Zipformer (Apache-2.0)") {} }
    /** Marka, model, Android, bellek, boş yer: telefona ne sığar, ne çalışır buradan görülür. */
    private fun telefonum(): String { val m = android.app.ActivityManager.MemoryInfo().also { (getSystemService(ACTIVITY_SERVICE) as android.app.ActivityManager).getMemoryInfo(it) }; val gb = Math.ceil(m.totalMem / 1e9).toInt(); val bos = try { android.os.StatFs(filesDir.path).availableBytes / 1000000000 } catch (_: Exception) { -1L }; return Build.MANUFACTURER.replaceFirstChar { it.uppercase() } + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE + "\n" + gb + " GB bellek" + if (bos >= 0) ", $bos GB boş yer" else "" }
    private fun bak() { Guncelleyici.unut(); gunYazi = "Bakılıyor…"; ciz(); Guncelleyici.bak(this) { x, h -> yeni = x; gunYazi = if (h.isNotEmpty()) h else if (x == null) "En yeni sürüm kurulu" else ""; if (!isFinishing) ciz() } }
    private fun guncelle(y: Guncelleyici.Surum) { if (!Guncelleyici.izinVar(this)) { AlertDialog.Builder(this, ZamanSayfasi.tema(t)).setTitle("Bir kereliğine izin").setMessage("Açılacak sayfada «Bu kaynaktan izin ver»i açın, sonra geri gelip yeniden «Güncelle»ye dokunun.").setPositiveButton("Sayfayı aç") { _, _ -> Guncelleyici.izinAc(this) }.setNegativeButton("Vazgeç", null).show(); return }; Guncelleyici.kur(this, y); ciz() }

    /** 1.0.26'dan önceki sohbet bölümünün dosyaları (indirilmiş modeller, sohbet kaydı). */
    private fun eskiler() { val l = eskiDosyalar(this); val b = l.sumOf { boy(it) }; if (b < 1_000_000) return; baslik("Eski bölümlerden kalanlar"); ikiDokunus("Eski sohbet dosyalarını sil", "Kaldırılan sohbet bölümünden kalan ${if (b > 1 shl 30) "%.1f GB".format(java.util.Locale("tr"), b / 1073741824.0) else "${b / 1048576} MB"} dosya. Notlarınıza dokunmaz") { Thread { l.forEach { it.deleteRecursively() }; runOnUiThread { if (!isFinishing) { ciz(); soyle("Silindi.") } } }.start() } }
    private fun boy(f: File): Long = if (f.isDirectory) f.listFiles()?.sumOf { boy(it) } ?: 0 else f.length()
    companion object {
        /** Yalnız eski uygulamanın bilinen adları; Egemen'in kendi dosyaları («ses-1», notlar, ayarlar) listede yoktur. */
        fun eskiDosyalar(c: android.content.Context): List<File> { val k = c.filesDir; val v = File(c.applicationInfo.dataDir, "databases")
            return (listOf("models", "tts", "asr", "mmkv", "pals", "sessions", "session-metadata.json", "BridgeReactNativeDevBundle.js", "ReactNativeDevBundle.js").map { File(k, it) } + listOf("RKStorage", "RKStorage-journal", "download_database", "download_database-wal", "download_database-shm").map { File(v, it) } + listOf("pocketpalai.db", "pocketpalai.db-wal", "pocketpalai.db-shm").map { File(c.applicationInfo.dataDir, it) } + listOfNotNull(c.getExternalFilesDir(null)?.let { File(it, "models") })).filter { it.exists() } }
    }
    /** İnerken her yüzdede bütün sayfa yeniden çizilmez (dokunuş kaçıyordu): yalnız o satırın yazısı değişir. */
    private var hal = ""; private fun halNe() = listOf(Kafa.suruyor, Kafa.hazirMi(this), SesModeli.suruyor, SesModeli.hazirMi(this), Guncelleyici.suruyor, yeni?.ad).joinToString()
    private val izleyen: () -> Unit = { if (!isFinishing) { val h = halNe(); if (h != hal || !(Kafa.suruyor || SesModeli.suruyor || Guncelleyici.suruyor)) ciz() else for ((m, x) in listOf("Egemen'in kafası iniyor" to Kafa.durum, "İnternetsiz çalışma iniyor" to SesModeli.durum, (yeni?.let { "Yeni sürüm hazır: ${it.ad}" } ?: "Egemen ${Guncelleyici.surumum(this)}") to Guncelleyici.durum)) if (x.isNotEmpty()) altYazi(s, m)?.text = x } }
    private fun altYazi(g: android.view.ViewGroup, m: String): android.widget.TextView? { for (i in 0 until g.childCount) { val c = g.getChildAt(i); if (c is android.view.ViewGroup) { if (c.contentDescription == m) return yazilar(c).getOrNull(1); altYazi(c, m)?.let { return it } } }; return null }
    private fun yazilar(g: android.view.ViewGroup): List<android.widget.TextView> = (0 until g.childCount).flatMap { val c = g.getChildAt(it); if (c is android.widget.TextView) listOf(c) else if (c is android.view.ViewGroup) yazilar(c) else emptyList() }
    override fun onStart() { super.onStart(); Guncelleyici.izle = izleyen; SesModeli.izle = izleyen; Kafa.izle = izleyen; Kafa.oto(this); for (p in Paket.hepsi()) { p.izle = izleyen; p.surdur(this) }; Esitleme.izleyen.add(izleyen); if (a.yazMik) SesModeli.oto(this); if (yeni == null && !Guncelleyici.suruyor) Guncelleyici.bak(this) { x, _ -> yeni = x; if (x != null && !isFinishing) ciz() } }
    override fun onStop() { super.onStop(); if (Guncelleyici.izle === izleyen) Guncelleyici.izle = null; if (SesModeli.izle === izleyen) SesModeli.izle = null; if (Kafa.izle === izleyen) Kafa.izle = null; Esitleme.izleyen.remove(izleyen) }
    override fun onRequestPermissionsResult(k: Int, p: Array<out String>, g: IntArray) { super.onRequestPermissionsResult(k, p, g); ciz() }
}
