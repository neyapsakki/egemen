package com.bilgin.egemen.ekran

import android.Manifest
import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.Switch
import android.widget.TextView

/** Ekran yardımcısının ayarları: bağlantı, izinler, düğmeler. */
class AyarActivity : Activity() {
    private lateinit var a: Ayar; private lateinit var cz: Cizer; private lateinit var s: LinearLayout; private var baglanti = ""

    override fun onCreate(b: Bundle?) { super.onCreate(b); a = Ayar(this); cz = Cizer(this); s = cz.sutun().apply { setPadding(cz.dp(16), cz.dp(12), cz.dp(16), cz.dp(40)) }
        window.decorView.setBackgroundColor(0xFF0E141B.toInt()); setContentView(ScrollView(this).apply { setBackgroundColor(0xFF0E141B.toInt()); fitsSystemWindows = true; addView(s) }); gelen(intent) }
    override fun onNewIntent(i: Intent) { super.onNewIntent(i); setIntent(i); gelen(i); ciz() }
    override fun onResume() { super.onResume(); ciz(); if (a.bagli && baglanti.isEmpty()) dene(); Hatirlat.esitle(this) { ok, _ -> if (ok && !isFinishing) ciz() } }

    /** egemen://bagla?q=https://…/v1#anahtar=… (Depo → Ayarlar → Egemen → «Bu telefonu bağla») — önce sorulur. */
    private fun gelen(i: Intent) {
        if (i.getBooleanExtra("mikrofon", false)) requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 1)
        if (i.getBooleanExtra("rehber", false)) requestPermissions(ARAMA, 2)
        val q = i.data?.takeIf { it.scheme == "egemen" }?.getQueryParameter("q") ?: return; i.data = null
        val ev = Uri.parse(q).host ?: "?"
        AlertDialog.Builder(this).setTitle("Depo'ya bağlansın mı?").setMessage("Adres: $ev\n\nBu adres sizin Depo'nuzsa «Bağla» deyin.").setPositiveButton("Bağla") { _, _ -> bagla(q) }.setNegativeButton("Vazgeç", null).show()
    }
    private fun bagla(q: String) { baglanti = if (a.bagla(q)) "deneniyor…" else "Bağlantı yazısı geçersiz."; ciz(); if (a.bagli) dene() }
    private fun dene() = DepoAg(a).al("notlar", { baglanti = "✓ Bağlı"; ciz() }, { baglanti = it; ciz() })

    private fun kart(b: String, ac: String, vararg v: View) = s.addView(cz.sutun().apply {
        background = cz.kutu(0xFF18212B.toInt(), 14); setPadding(cz.dp(16), cz.dp(14), cz.dp(16), cz.dp(14)); addView(cz.yazi(b, 17f).apply { typeface = android.graphics.Typeface.DEFAULT_BOLD }); if (ac.isNotEmpty()) addView(cz.yazi(ac, 14f, R_.SOLUK).apply { setPadding(0, cz.dp(4), 0, cz.dp(8)); setLineSpacing(0f, 1.15f) }); v.forEach { addView(it, LinearLayout.LayoutParams(-1, -2).apply { topMargin = cz.dp(6) }) }
    }, LinearLayout.LayoutParams(-1, -2).apply { bottomMargin = cz.dp(12) })

    @Suppress("DEPRECATION")
    private fun anahtar(m: String, ac: String, v: Boolean, f: (Boolean) -> Unit) = LinearLayout(this).apply {
        gravity = Gravity.CENTER_VERTICAL; setPadding(0, cz.dp(6), 0, cz.dp(6)); addView(cz.sutun().apply { addView(cz.yazi(m, 15f)); addView(cz.yazi(ac, 12.5f, R_.SOLUK)) }, LinearLayout.LayoutParams(0, -2, 1f)); addView(Switch(this@AyarActivity).apply { isChecked = v; contentDescription = m; isHapticFeedbackEnabled = false; setOnCheckedChangeListener { _, x -> f(x) } })
    }

    private fun ciz() {
        s.removeAllViews(); s.addView(cz.yazi("Egemen ekran yardımcısı", 21f).apply { typeface = android.graphics.Typeface.DEFAULT_BOLD; setPadding(cz.dp(2), cz.dp(4), 0, cz.dp(14)) })
        val ustte = yeni != null || Guncelleyici.suruyor || intent?.getBooleanExtra("guncelle", false) == true      // 1.0.19: yeni sürüm varken en üstte (25.12: «Güncelleme ekranı yok ki Egemen'de»)
        if (ustte) guncelleKarti()
        val ac = EkranServisi.acik(this); val mk = checkSelfPermission(Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        mikrofonKarti()
        kart("1. Depo", if (a.bagli) (baglanti.ifEmpty { "Kayıtlı" }) + " · " + (Uri.parse(a.adres).host ?: "") else "Telefonda Depo'yu açın: Ayarlar → Egemen → Telefon bağla → «Bu telefonu bağla».",
            cz.dugme(if (a.bagli) "Bağlantıyı değiştir" else "Bağlantı yazısını yapıştır") { val g = EditText(this).apply { hint = "https://…/v1#anahtar=…" }; AlertDialog.Builder(this).setTitle("Bağlantı yazısı").setView(g).setPositiveButton("Bağla") { _, _ -> bagla(g.text.toString()) }.setNegativeButton("Vazgeç", null).show() }, *sohbet())
        if (ac) kart("2. Ekranı görme izni", "✓ Açık. Kapatmak isterseniz aynı yerden kapatılır.", cz.dugme("İzin sayfası") { izin() })
        else kart("2. Ekranı görme izni", "«İzin sayfası»na basın → «Yüklü uygulamalar» → «Egemen ekran yardımcısı» → açın → «İzin ver».\n\n«Kısıtlanmış ayar» diye uyarırsa: «Uygulama bilgisi»ne basın → sağ üstte ⋮ → «Kısıtlanmış ayarlara izin ver», sonra yeniden deneyin.", cz.dugme("İzin sayfası", true) { izin() }, cz.dugme("Uygulama bilgisi") { startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:$packageName"))) })
        kart("3. Mikrofon izni", if (mk) "✓ Açık" else "Konuşarak kullanmak için.", *(if (mk) arrayOf() else arrayOf<View>(cz.dugme("Mikrofona izin ver", true) { requestPermissions(arrayOf(Manifest.permission.RECORD_AUDIO), 1) })))
        val rh = ARAMA.all { checkSelfPermission(it) == PackageManager.PERMISSION_GRANTED }
        kart("4. Arama izni", if (rh) "✓ Açık. «Ahmet'i ara» deyince rehberden bulur, size sorar, sonra arar." else "«Ahmet'i ara» diyebilmeniz için rehbere bakma ve arama izni. Rehber telefondan dışarı gönderilmez; aramadan önce hep sorulur.", *(if (rh) arrayOf() else arrayOf<View>(cz.dugme("İzin ver", true) { requestPermissions(ARAMA, 2) })))
        hatirlatKarti()
        if (!ustte) guncelleKarti()
        kart("Nasıl çalışsın", "", anahtar("Kenar düğmesi", "Her uygulamada kenarda durur; sürükleyip taşıyın, basılı tutunca hemen dinler", a.dugme) { a.dugme = it }, anahtar("Yazı seçince sor", "Elle yazı seçince «Nota gönder» çıkar", a.secince) { a.secince = it; ciz() },
            anahtar("Sormadan hemen gönder", "Seçtiğiniz yazı bekletmeden nota gider; «Geri al» çıkar", a.hemen) { a.hemen = it; if (it) a.secince = true; ciz() }, anahtar("Sesli cevap", "Kapalıyken yalnız yazıyla cevap verir", a.sesli) { a.sesli = it }, anahtar("Sohbet sürsün", "Cevaptan sonra yine dinler; siz susunca biter", a.sohbet) { a.sohbet = it })
        kart("Notlar nereye gitsin?", "«" + a.notAd.ifEmpty { "Telefondan" } + "»", cz.dugme("Başka not seç") { notSec() })
        kart("Neyi görür?", "Yalnız siz çağırınca ekrana bakar. Şifre kutularını okumaz, banka ekranlarına dokunmaz. Mesajlaşma ve kişisel bilgi olan ekranlar internetteki yapay zekâya gitmez; yalnız sizin bilgisayarınız bakar.")
    }
    /** 1.0.22: klavye mikrofonunun hepsi tek yerde. */
    private var silSor = false
    private fun mikrofonKarti() {
        val hz = SesModeli.hazirMi(this); val l = ArrayList<View>()
        l.add(anahtar("Klavyede mikrofon", "Klavye açılınca küçük mikrofon çıkar; dokunup konuşun, yazıya döker. Şifre ve banka ekranlarında çıkmaz", a.yazMik) { a.yazMik = it; if (it) SesModeli.oto(this); ciz() })
        if (a.yazMik) {
            val bo = listOf(38 to "Küçük", 46 to "Orta", 56 to "Büyük"); val bi = bo.indexOfFirst { it.first == a.mikBoy }.coerceAtLeast(0)
            l.add(cz.satir(cz.dugme("Boyu: ${bo[bi].second}") { a.mikBoy = bo[(bi + 1) % 3].first; ciz() }, cz.dugme("Yerini başa al") { a.mikYerSil(); android.widget.Toast.makeText(this, "İlk yerine alındı.", android.widget.Toast.LENGTH_SHORT).show() }))
            if (a.mikGizli.isNotEmpty()) l.add(cz.dugme("Gizlenen ${a.mikGizli.size} uygulamada yeniden göster") { a.mikGizli = emptySet(); ciz() })
            l.add(cz.yazi(if (hz) "✓ İnternetsiz çalışma hazır. İnternet yokken ya da kesilince telefon kendisi yazar." else if (SesModeli.suruyor) "İnternetsiz çalışma: ${SesModeli.durum}" else "İnternetsiz çalışma için bir kez ${SesModeli.BOYUT / 1000000} MB inmesi gerekiyor. İnternet varken kendiliğinden iner." + (if (SesModeli.durum.isNotEmpty()) "\n${SesModeli.durum}" else ""), 14f, if (hz) R_.YAZI else R_.KEHRIBAR).apply { setPadding(0, cz.dp(6), 0, cz.dp(2)) })
            if (hz) { l.add(anahtar("Hep telefonda yaz", "İnternet olsa da sesiniz telefondan çıkmaz. Kapalıyken internet varken daha doğru yazar", a.mikTelefonda) { a.mikTelefonda = it })
                l.add(cz.dugme(if (silSor) "Emin misiniz? Silmek için yeniden dokunun" else "İnternetsiz dosyaları sil", renk = if (silSor) R_.TEHLIKE else 0) { if (silSor) { silSor = false; SesModeli.sil(this) } else silSor = true; ciz() }) }
            else if (SesModeli.suruyor) l.add(cz.dugme("Durdur") { SesModeli.durdur() }) else l.add(cz.dugme("Şimdi indir", true) { SesModeli.indir(this) })
        }
        kart("Klavye mikrofonu", if (a.yazMik) "Yerini beğenmezseniz parmağınızla sürükleyin, bıraktığınız yerde kalır. Basılı tutunca küçük menü açılır." else "", *l.toTypedArray())
    }
    /** 1.0.15: hatırlatmalar telefonun içinde. */
    private var acikListe = false; private var silinecek = ""
    private fun hatirlatKarti() {
        val iz = Hatirlat.izinVar(this); val l = Hatirlat.liste(this).filter { it.ms > System.currentTimeMillis() }; val se = Hatirlat.sonEsitleme(this)
        val yz = (if (iz) "" else "Bildirim izni kapalı: hatırlatmalar ÇALAMAZ.\n\n") + (if (l.isEmpty()) "Kurulu hatırlatma yok." else "Telefonda kurulu: ${l.size}\n" + l.take(4).joinToString("\n") { "• " + Hatirlat.saatYaz(it.ms) + " — " + it.metin } + if (l.size > 4) "\n…" else "") +
            "\n\nİnternet ve bilgisayar kapalıyken de çalar. Titreşim yoktur." + if (se > 0) "\nSon güncelleme: " + Hatirlat.saatYaz(se) else ""
        val sl = ArrayList<View>(); for (i in Hatirlat.gruplar(this).take(30)) { val ek = i.ms.toString() + i.metin; if (acikListe) sl.add(cz.satir(cz.dugme(if (silinecek == ek) "Emin misiniz?" else "Sil", renk = if (silinecek == ek) R_.TEHLIKE else 0) { if (silinecek == ek) { silinecek = ""; Hatirlat.sil(this, i) } else silinecek = ek; ciz() }, cz.yazi(Hatirlat.saatYaz(i.ms) + " — " + i.metin + if (i.tekrar.isEmpty()) "" else " · " + i.tekrar, 14f).apply { maxWidth = cz.dp(230) })) }
        if (l.isNotEmpty()) sl.add(cz.dugme(if (acikListe) "Listeyi kapat" else "Hepsini göster / sil") { acikListe = !acikListe; silinecek = ""; ciz() })
        val nt = NotKuyruk.liste(this); if (nt.isNotEmpty()) sl.add(cz.yazi("İnternet bekleyen ${nt.size} not telefonda duruyor.", 14f, R_.KEHRIBAR))
        kart("5. Hatırlatmalar", yz, *sl.toTypedArray(), *(if (iz) arrayOf<View>(cz.dugme("Dene: 10 saniye sonra çalsın") { Hatirlat.dene(this); android.widget.Toast.makeText(this, "Ekranı kapatıp bekleyin; 10 saniye sonra çalacak.", android.widget.Toast.LENGTH_LONG).show() })
            else arrayOf<View>(cz.dugme("Bildirime izin ver", true) { if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED && shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS).let { true }) requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 3) else bildirimAyari() }, cz.dugme("Bildirim ayarlarını aç") { bildirimAyari() })))
    }
    private fun bildirimAyari() = startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, packageName))
    private val ARAMA get() = arrayOf(Manifest.permission.READ_CONTACTS, Manifest.permission.CALL_PHONE)
    private var yeni: Guncelleyici.Surum? = null; private var gunYazi = ""
    private fun guncelleKarti() {
        val y = yeni; val m = Guncelleyici.durum.ifEmpty { gunYazi }
        val yz = "Kurulu: ${Guncelleyici.surumum(this)}" + (if (y != null) " · Yeni: ${y.ad} (${y.boyut / 1000000} MB)" else "") + if (m.isNotEmpty()) "\n$m" else ""
        val ka = anahtar("Kendiliğinden güncellensin", if (Guncelleyici.izinVar(this)) "Ekran kapalıyken siz uğraşmadan kurulur; Wi-Fi ya da mobil veri fark etmez" else "Bir kereliğine izin gerekiyor: aşağıdan güncelleyin", Guncelleyici.oto(this)) { Guncelleyici.otoYaz(this, it) }
        kart("Uygulama sürümü", yz, ka, *(if (Guncelleyici.suruyor) arrayOf() else arrayOf<View>(if (y != null) cz.dugme("Güncelle", true) { guncelle(y) } else cz.dugme("Yeni sürüm var mı, bak") { sor() })))
    }
    private fun sor() { Guncelleyici.unut(); gunYazi = "Bakılıyor…"; ciz(); Guncelleyici.bak(this) { s, h -> yeni = s; gunYazi = if (h.isNotEmpty()) h else if (s == null) "En yeni sürüm kurulu." else ""; if (!isFinishing) ciz() } }
    private fun guncelle(y: Guncelleyici.Surum) {
        if (!Guncelleyici.izinVar(this)) { AlertDialog.Builder(this).setTitle("Bir kereliğine izin").setMessage("Açılacak sayfada «Bu kaynaktan izin ver»i açın, sonra geri gelip yeniden «Güncelle»ye dokunun.").setPositiveButton("Sayfayı aç") { _, _ -> Guncelleyici.izinAc(this) }.setNegativeButton("Vazgeç", null).show(); return }
        Guncelleyici.kur(this, y); ciz()
    }
    private val izleyen: () -> Unit = { if (!isFinishing) ciz() }
    override fun onStart() { super.onStart(); Guncelleyici.izle = izleyen; SesModeli.izle = izleyen; if (a.yazMik) SesModeli.oto(this); if (Guncelleyici.durum.isNotEmpty()) ciz(); if (yeni == null && !Guncelleyici.suruyor) Guncelleyici.bak(this) { s, _ -> yeni = s; if (s != null && !isFinishing) ciz() } }
    override fun onStop() { super.onStop(); if (Guncelleyici.izle === izleyen) Guncelleyici.izle = null; if (SesModeli.izle === izleyen) SesModeli.izle = null }      // 1.0.11: sayfa yeniden açılınca ESKİ sayfa kapanırken yenisinin izlemesini siliyordu («İniyor…»da kalıyordu)

    /** 1.0.8: bağlantı sohbete de geçer; bağlandıktan sonra tek dokunuşla sohbete gidilir. */
    private fun sohbet(): Array<View> { val i = packageManager.getLaunchIntentForPackage(packageName); return if (a.bagli && i != null) arrayOf(cz.dugme("Sohbeti aç", true) { startActivity(i) }) else arrayOf() }
    private fun izin() = startActivity(Intent(Settings.ACTION_ACCESSIBILITY_SETTINGS))
    private fun notSec() = DepoAg(a).al("notlar", { j ->
        val l = j.getJSONArray("notlar"); val n = (0 until l.length()).map { l.getJSONObject(it) }; val ad = arrayOf("Telefondan (kendiliğinden)") + n.map { it.optString("baslik") }
        AlertDialog.Builder(this).setTitle("Notlar nereye gitsin?").setItems(ad) { _, i -> if (i == 0) { a.notId = 0; a.notAd = "" } else { a.notId = n[i - 1].getInt("id"); a.notAd = n[i - 1].optString("baslik") }; ciz() }.show()
    }, { AlertDialog.Builder(this).setMessage(it).setPositiveButton("Tamam", null).show() })
    override fun onRequestPermissionsResult(k: Int, p: Array<out String>, g: IntArray) { super.onRequestPermissionsResult(k, p, g); ciz() }
}
