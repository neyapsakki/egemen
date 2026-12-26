package com.bilgin.egemen.ekran

import android.Manifest
import android.app.DatePickerDialog
import android.app.TimePickerDialog
import android.content.Intent
import android.content.pm.PackageManager
import android.graphics.Color
import android.os.Build
import android.provider.Settings
import android.text.Editable
import android.text.InputType
import android.text.TextWatcher
import android.view.Gravity
import android.view.View
import android.widget.EditText
import android.widget.FrameLayout
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import com.bilgin.soz.An
import com.bilgin.soz.Is
import com.bilgin.soz.Isler
import com.bilgin.soz.Tekrar
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

/** Hatırlatmalar: hepsi tek listede, gün gün. Dokununca değiştirilir ya da silinir. */
class HatirlatEkrani(private val e: EvActivity) {
    private val t = e.t; private val a = Ayar(e); val kok = FrameLayout(e); private val s = t.sutun().apply { setPadding(0, t.dp(18), 0, t.dp(100)) }; private val TR = Locale("tr")
    init { kok.addView(ScrollView(e).apply { isVerticalScrollBarEnabled = false; addView(s) }, FrameLayout.LayoutParams(-1, -1)); kok.clipChildren = false
        kok.addView(t.dugme("Yeni hatırlatma", true, simge = R.drawable.eg_arti) { ZamanSayfasi.ac(e, "") }.apply { minHeight = t.dp(56); textSize = 16f; background = t.basilir(t.vurgu, 28); elevation = t.dp(3).toFloat(); setPadding(t.dp(20), 0, t.dp(24), 0) }, FrameLayout.LayoutParams(-2, -2, Gravity.BOTTOM or Gravity.END).apply { rightMargin = t.dp(18); bottomMargin = t.dp(16) }); ciz() }
    fun ciz() { s.removeAllViews(); val l = Hatirlat.gruplar(e); val simdi = An.simdi()
        s.addView(t.metin("Hatırlatmalar", 31f, tip = t.baslikYazi).apply { setPadding(t.dp(22), 0, t.dp(22), 0) }); val bg = l.count { An.ms(it.ms).gun == simdi.gun }; s.addView(t.metin(if (l.isEmpty()) "Kurulu hatırlatma yok" else if (bg > 0) "Bugün $bg, toplam ${l.size}" else "Bugün yok, toplam ${l.size}", 13f, t.soluk).apply { setPadding(t.dp(22), t.dp(2), t.dp(22), t.dp(6)) })
        if (!Hatirlat.izinVar(e) && Build.VERSION.SDK_INT >= 26) s.addView(t.sutun().apply { background = t.kutu(t.girinti, 16); setPadding(t.dp(16), t.dp(14), t.dp(16), t.dp(14)); addView(t.metin("Bildirim izni kapalı. Hatırlatmalar çalamaz.", 15f, t.tehlike).apply { setLineSpacing(0f, 1.2f) }); addView(t.dugme("İzin ver", true) { izin() }, LinearLayout.LayoutParams(-2, -2).apply { topMargin = t.dp(12) }) }, LinearLayout.LayoutParams(-1, -2).apply { setMargins(t.dp(18), t.dp(12), t.dp(18), t.dp(4)) })
        var g = ""; var kart = t.sutun(); for (x in l) { val z = An.ms(x.ms); val f = z.gun - simdi.gun; val b = if (f <= 0) "Bugün" else if (f == 1) "Yarın" else if (f < 7) Tekrar.GUN_AD[z.hafta].replaceFirstChar { it.titlecase(TR) } + ", " + SimpleDateFormat("d MMMM", TR).format(Date(x.ms)) else SimpleDateFormat("d MMMM EEEE", TR).format(Date(x.ms))
            if (b != g) { s.addView(t.metin(b, 13f, t.kehribar, t.orta).apply { setPadding(t.dp(22), t.dp(18), t.dp(22), t.dp(8)) }); g = b; kart = t.sutun().apply { background = t.kutu(t.yuzey, 18, t.cizgi); clipToOutline = true; outlineProvider = android.view.ViewOutlineProvider.BACKGROUND }; s.addView(kart, LinearLayout.LayoutParams(-1, -2).apply { leftMargin = t.dp(16); rightMargin = t.dp(16) }) } else kart.addView(t.cizgiY(), LinearLayout.LayoutParams(-1, maxOf(1, t.dp(1) / 2)).apply { leftMargin = t.dp(88); rightMargin = t.dp(18) })
            kart.addView(t.satir().apply { gravity = Gravity.TOP; background = t.basilir(Color.TRANSPARENT, 0); isHapticFeedbackEnabled = false; setPadding(t.dp(18), t.dp(14), t.dp(16), t.dp(14)); contentDescription = z.saatYazi + " " + x.metin; setOnClickListener { ZamanSayfasi.ac(e, x.metin, x) }
                addView(t.metin(z.saatYazi, 18f, t.vurgu, t.baslikYazi), LinearLayout.LayoutParams(t.dp(70), -2)); addView(t.sutun().apply { addView(t.metin(x.metin, 16.5f).apply { setLineSpacing(0f, 1.18f); setPadding(0, t.dp(1), 0, 0) }); val alt = listOfNotNull(x.tekrar.ifEmpty { null }?.replaceFirstChar { it.titlecase(TR) }, if (Hatirlat.israrli(e, x.metin)) "Kapatana kadar çalar" else null, if (Hatirlat.notu(e, x.metin) != null) "Notu var" else null).joinToString("  ·  "); if (alt.isNotEmpty()) addView(t.metin(alt, 13f, t.soluk).apply { setPadding(0, t.dp(5), 0, 0) }) }, LinearLayout.LayoutParams(0, -2, 1f)) }) }
        if (l.isEmpty()) s.addView(t.sutun().apply { gravity = Gravity.CENTER_HORIZONTAL; setPadding(t.dp(40), t.dp(60), t.dp(40), t.dp(40)); addView(t.simge(R.drawable.eg_zil, t.soluk, boy = 64, ic = 14)); addView(t.metin("Unutmak istemediğinizi yazın", 19f, tip = t.baslikYazi).apply { gravity = Gravity.CENTER; setPadding(0, t.dp(10), 0, t.dp(8)) }); addView(t.metin("«Yarın sekizde un siparişi» yazmanız yeter. İnternet olmadan da çalar.", 14.5f, t.soluk).apply { gravity = Gravity.CENTER; setLineSpacing(0f, 1.25f) }) })
        // sabah özeti
        val m = a.sabah; s.addView(t.satir().apply { background = t.basilir(t.yuzey, 18, t.cizgi); setPadding(t.dp(18), t.dp(14), t.dp(12), t.dp(14)); isHapticFeedbackEnabled = false; addView(t.sutun().apply { addView(t.metin("Sabah özeti", 15.5f, tip = t.orta)); addView(t.metin(if (m >= 0) "Her sabah ${"%02d:%02d".format(m / 60, m % 60)}'de o günü kısaca söyler".replace(Regex("(\\d\\d:\\d\\d)'de")) { Isler.saatEki(it.groupValues[1]) } else "Kapalı", 13f, t.soluk).apply { setPadding(0, t.dp(5), 0, 0); setLineSpacing(0f, 1.2f) }) }, LinearLayout.LayoutParams(0, -2, 1f))
            if (m >= 0) setOnClickListener { TimePickerDialog(e, ZamanSayfasi.tema(t), { _, h, d -> a.sabah = h * 60 + d; Sabah.kur(e); ciz() }, m / 60, m % 60, true).show() }
            addView(t.anahtar(m >= 0, "Sabah özeti") { v -> a.sabah = if (v) 480 else -1; Sabah.kur(e); ciz() }) }, LinearLayout.LayoutParams(-1, -2).apply { setMargins(t.dp(16), t.dp(26), t.dp(16), 0) }) }
    private fun izin() { if (Build.VERSION.SDK_INT >= 33 && e.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED && !a.izinSoruldu) { a.izinSoruldu = true; e.requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 31) } else e.startActivity(Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, e.packageName)) }
}

/** Hatırlatma kurma / değiştirme: yazıyla («yarın sekizde un») ya da dokunarak. */
object ZamanSayfasi {
    private val TR = Locale("tr"); private const val GUNLUK = "0,1,2,3,4,5,6"; private const val HAFTAICI = "0,1,2,3,4"
    fun tema(t: Tema) = if (t.koyu) android.R.style.Theme_DeviceDefault_Dialog_Alert else android.R.style.Theme_DeviceDefault_Light_Dialog_Alert
    fun ac(e: EvActivity, metin0: String, eski: HatirlatMantik.Is? = null, not: String? = null) { val bagli = not ?: eski?.let { Hatirlat.notu(e, it.metin) }; val t = e.t; val simdi = An.simdi(); var z = eski?.let { An.ms(it.ms) } ?: (if (simdi.dk < 20 * 60) An(simdi.gun, (simdi.dk / 60 + 1) * 60) else An(simdi.gun + 1, 9 * 60)); var tekrar: String? = eski?.let { Hatirlat.kod(e, it) }; var elle = eski != null; var israr = eski != null && Hatirlat.israrli(e, eski.metin); var sozMetni: String? = null
        val ozelTekrar = eski != null && eski.tekrar.isNotEmpty() && tekrar == null || tekrar?.startsWith("dk:") == true
        val s = t.sutun().apply { setPadding(t.dp(22), t.dp(20), t.dp(22), t.dp(22)) }; val alt = t.sutun(); lateinit var kutu: EditText
        fun ciz() { alt.removeAllViews(); val b = An.simdi(); val f = z.gun - b.gun
            fun baslik(m: String) = alt.addView(t.metin(m, 13f, t.soluk).apply { setPadding(0, t.dp(18), 0, t.dp(8)) })
            alt.addView(t.metin((if (f == 0) "Bugün" else if (f == 1) "Yarın" else SimpleDateFormat("d MMMM EEEE", TR).format(Date(z.ms()))) + "  " + z.saatYazi, 24f, if (tekrar == null && z <= b) t.tehlike else t.yazi, t.baslikYazi).apply { setPadding(0, t.dp(20), 0, 0) })
            val tk = if (ozelTekrar) eski!!.tekrar else Tekrar.yazi(tekrar); if (tk.isNotEmpty() || tekrar == null && z <= b) alt.addView(t.metin(if (tk.isNotEmpty()) tk.replaceFirstChar { it.titlecase(TR) } else "Bu saat geçti, başka saat seçin", 14f, if (tk.isNotEmpty()) t.kehribar else t.tehlike).apply { setPadding(0, t.dp(6), 0, 0) })
            baslik("Gün"); val g = Sarmal(e, t.dp(8)); g.addView(t.cip("Bugün", f == 0) { elle = true; z = An(b.gun, z.dk); ciz() }); g.addView(t.cip("Yarın", f == 1) { elle = true; z = An(b.gun + 1, z.dk); ciz() }); g.addView(t.cip(if (f in 0..1) "Başka gün" else SimpleDateFormat("d MMMM", TR).format(Date(z.ms())), f !in 0..1) { val (y, m, d) = An.tarih(z.gun); DatePickerDialog(e, tema(t), { _, a1, b1, c1 -> elle = true; z = An(An.gunNo(a1, b1 + 1, c1), z.dk); ciz() }, y, m - 1, d).apply { datePicker.minDate = System.currentTimeMillis() - 1000 }.show() }); alt.addView(g)
            baslik("Saat"); val c = Sarmal(e, t.dp(8)); val hz = listOf(8, 9, 12, 15, 18, 20); for (h in hz) c.addView(t.cip("%02d:00".format(h), z.dk == h * 60) { elle = true; z = An(z.gun, h * 60); ciz() }); c.addView(t.cip("1 saat sonra", false) { elle = true; z = An.simdi().arti(60); ciz() }); c.addView(t.cip(if (z.dk % 60 == 0 && z.dk / 60 in hz) "Başka saat" else z.saatYazi, !(z.dk % 60 == 0 && z.dk / 60 in hz)) { TimePickerDialog(e, tema(t), { _, h, d -> elle = true; z = An(z.gun, h * 60 + d); ciz() }, z.dk / 60, z.dk % 60, true).show() }); alt.addView(c)
            if (!ozelTekrar) { baslik("Tekrar"); val r = Sarmal(e, t.dp(8)); val (_, _, ayGun) = An.tarih(z.gun); for ((m, k) in listOf("Bir kez" to null, "Her gün" to GUNLUK, "Hafta içi" to HAFTAICI, "Her " + Tekrar.GUN_AD[z.hafta] to z.hafta.toString(), "Her ayın $ayGun'${ek(ayGun)}" to "ay:$ayGun", "Her yıl " + SimpleDateFormat("d MMMM", TR).format(Date(z.ms())) to Tekrar.yil(z.gun))) r.addView(t.cip(m, tekrar == k) { elle = true; tekrar = k; ciz() }); if (tekrar != null && tekrar !in listOf(GUNLUK, HAFTAICI, z.hafta.toString(), "ay:$ayGun", Tekrar.yil(z.gun))) r.addView(t.cip(Tekrar.yazi(tekrar), true) {}); alt.addView(r) }
            if (!(eski?.sikMi ?: false) && tekrar?.startsWith("dk:") != true) { baslik("Ses"); alt.addView(Sarmal(e, t.dp(8)).apply { addView(t.cip("Bir kez çal", !israr) { israr = false; ciz() }); addView(t.cip("Kapatana kadar çal", israr) { israr = true; ciz() }) }) }
            if (bagli != null && not == null) alt.addView(t.dugme("Notunu aç", simge = R.drawable.eg_not) { e.sayfaKapat(); e.notAc(bagli) }, LinearLayout.LayoutParams(-2, -2).apply { topMargin = t.dp(20) })
            val d = t.satir().apply { setPadding(0, t.dp(24), 0, 0) }; if (eski != null) { var sor = false; d.addView(t.dugme("Sil", renk = t.tehlike) { y -> if (!sor) { sor = true; y.text = "Emin misiniz?" } else { Hatirlat.sil(e, eski); e.sayfaKapat(); e.bilgi("Hatırlatma silindi.", "Geri al") { Hatirlat.geriKoy(e, eski, tekrar) ; tazele(e) }; tazele(e) } }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(10) }) }
            d.addView(t.dugme(if (eski != null) "Kaydet" else "Kur", true) { val m = (sozMetni ?: kutu.text.toString()).trim().ifEmpty { "Hatırlatma" }; if (tekrar == null && !ozelTekrar && z <= An.simdi()) { ciz(); return@dugme }
                if (ozelTekrar) { if (m != eski!!.metin && tekrar != null) { Hatirlat.sil(e, eski); Hatirlat.ekle(e, m, z.ms(), tekrar) } } else { if (eski != null) Hatirlat.sil(e, eski); var ilk = z; val tk0 = tekrar; if (tk0 != null && ilk <= An.simdi()) ilk = Tekrar.sonraki(z.arti(-1440), tk0, An.simdi()) ?: z; Hatirlat.ekle(e, m, ilk.ms(), tk0) }
                if (bagli != null) Hatirlat.bagla(e, m, bagli); Hatirlat.israr(e, m, israr)
                e.sayfaKapat(); e.bilgi("Kuruldu: " + Hatirlat.saatYaz(z.ms()) + if (tekrar != null) ", " + Tekrar.yazi(tekrar) else "", ms = 3500); tazele(e) }, LinearLayout.LayoutParams(0, -2, 1.4f)); alt.addView(d) }
        kutu = EditText(e).apply { setText(metin0); hint = "Ne hatırlatayım?"; setHintTextColor(t.soluk); setTextColor(t.yazi); textSize = 18f; background = t.kutu(t.girinti, 14); setPadding(t.dp(16), t.dp(14), t.dp(16), t.dp(14)); inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_CAP_SENTENCES or InputType.TYPE_TEXT_FLAG_AUTO_CORRECT; setHorizontallyScrolling(false); maxLines = 4; contentDescription = "Ne hatırlatayım"; isHapticFeedbackEnabled = false }
        // «Yarın sekizde un siparişi» yazılırsa gün ve saat kendiliğinden seçilir
        val coz = Runnable { val m = kutu.text.toString().trim(); sozMetni = null; if (m.length > 4) { val i = Isler.coz(if (Regex("hatırla|kur|ayarla", RegexOption.IGNORE_CASE).containsMatchIn(m)) m else m.trimEnd('.', '!') + " hatırlat", An.simdi()); val h = (i as? Is.Kur)?.l?.singleOrNull(); if (h?.zaman != null && h.metin.isNotBlank()) { sozMetni = h.metin; if (!elle || h.zaman != z) { z = h.zaman; tekrar = h.tekrar ?: tekrar; ciz() } } } }
        kutu.addTextChangedListener(object : TextWatcher { override fun beforeTextChanged(c: CharSequence, b: Int, n: Int, x: Int) {}; override fun onTextChanged(c: CharSequence, b: Int, n: Int, x: Int) {}; override fun afterTextChanged(x: Editable) { sozMetni = null; e.ana.removeCallbacks(coz); e.ana.postDelayed(coz, 450) } })
        s.addView(t.metin(if (eski != null) "Hatırlatmayı değiştir" else "Hatırlat", 21f, tip = t.baslikYazi).apply { setPadding(0, 0, 0, t.dp(14)) }); s.addView(kutu, LinearLayout.LayoutParams(-1, -2)); s.addView(alt); ciz(); if (eski == null && metin0.isNotEmpty()) coz.run(); e.sayfaAc(s) { e.ana.removeCallbacks(coz) }; if (metin0.isEmpty()) e.klavyeAc(kutu) }
    /** Çalan hatırlatma: tamam, ertele ya da notunu aç. */
    fun caldi(e: EvActivity, i: HatirlatMantik.Is) { val t = e.t; val b = An.simdi(); val s = t.sutun().apply { setPadding(t.dp(22), t.dp(22), t.dp(22), t.dp(22)) }; s.addView(t.metin(An.ms(i.ms).saatYazi, 15f, t.kehribar, t.orta)); s.addView(t.metin(i.metin, 24f, tip = t.baslikYazi).apply { setPadding(0, t.dp(6), 0, 0); setLineSpacing(0f, 1.15f) }); if (i.tekrar.isNotEmpty()) s.addView(t.metin(i.tekrar.replaceFirstChar { it.titlecase(TR) }, 14f, t.soluk).apply { setPadding(0, t.dp(6), 0, 0) })
        s.addView(t.dugme("Tamam", true) { Hatirlat.basildi(e, i, Hatirlat.TAMAM); e.sayfaKapat(); tazele(e) }.apply { minHeight = t.dp(54); textSize = 17f; background = t.basilir(t.vurgu, 27) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(22) })
        s.addView(t.metin("Sonra hatırlat", 13f, t.soluk).apply { setPadding(0, t.dp(20), 0, t.dp(8)) }); val l = arrayListOf("10 dakika" to b.arti(10), "1 saat" to b.arti(60)); if (b.dk < 18 * 60) l.add("Bu akşam 19:00" to An(b.gun, 19 * 60)); l.add("Yarın sabah 09:00" to An(b.gun + 1, 9 * 60)); l.add((if (b.hafta == 0) "Haftaya pazartesi" else "Pazartesi 09:00") to An(b.gun + 7 - b.hafta, 9 * 60))
        s.addView(Sarmal(e, t.dp(8)).apply { for ((m, z) in l) addView(t.cip(m, false) { Hatirlat.basildi(e, i, Hatirlat.ERTELE, z.ms()); e.sayfaKapat(); e.bilgi("Yeniden hatırlatacağım: " + Hatirlat.saatYaz(z.ms()), ms = 3500); tazele(e) }); addView(t.cip("Başka zaman", false) { Hatirlat.basildi(e, i, Hatirlat.TAMAM); ac(e, i.metin, not = Hatirlat.notu(e, i.metin)) }) })
        val alt = t.satir(); Hatirlat.notu(e, i.metin)?.let { n -> alt.addView(t.dugme("Notunu aç") { Hatirlat.basildi(e, i, Hatirlat.TAMAM); e.sayfaKapat(); e.notAc(n) }, LinearLayout.LayoutParams(0, -2, 1f)) }; if (i.sikMi) alt.addView(t.dugme("Bugünlük yeter") { Hatirlat.basildi(e, i, Hatirlat.YETER); e.sayfaKapat(); tazele(e) }, LinearLayout.LayoutParams(0, -2, 1f)); if (alt.childCount > 0) s.addView(alt, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(18) }); e.sayfaAc(s) }
    private fun ek(n: Int) = when (n % 10) { 1, 5, 8 -> "i"; 2, 7 -> "si"; 3, 4 -> "ü"; 6 -> "sı"; 9 -> "u"; else -> if (n == 10 || n == 30) "u" else "si" }
    private fun tazele(e: EvActivity) = e.hatirlatTazele()
}

/** «Kapatana kadar çal» hatırlatması: kilitli ekranda da görünen sayfa. Yalnız hatırlatmanın kendisi görünür. */
class CalActivity : android.app.Activity() {
    companion object { @Volatile var acik = false }
    override fun onStart() { super.onStart(); acik = true }
    override fun onStop() { super.onStop(); acik = false }
    @Suppress("DEPRECATION") override fun onCreate(b: android.os.Bundle?) { super.onCreate(b); if (Build.VERSION.SDK_INT >= 27) { setShowWhenLocked(true); setTurnScreenOn(true) } else window.addFlags(android.view.WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED or android.view.WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON); window.addFlags(android.view.WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); ciz() }
    override fun onNewIntent(i: Intent) { super.onNewIntent(i); setIntent(i); ciz() }
    private fun ciz() { val i = Hatirlat.coz(intent.getStringExtra("k")) ?: run { finish(); return }; val t = Tema.sec(this); window.decorView.setBackgroundColor(t.zemin); val TR = Locale("tr")
        fun bas(ne: String, an: Long = 0) { Hatirlat.basildi(this, i, ne, an); finish() }
        val s = t.sutun().apply { setBackgroundColor(t.zemin); gravity = Gravity.CENTER_HORIZONTAL; setPadding(t.dp(28), t.dp(40), t.dp(28), t.dp(36)) }; s.addView(View(this), LinearLayout.LayoutParams(1, 0, 1f)); s.addView(t.simge(R.drawable.eg_zil, t.kehribar, boy = 72, ic = 14)); s.addView(t.metin(An.ms(i.ms).saatYazi, 56f, tip = t.baslikYazi).apply { gravity = Gravity.CENTER; setPadding(0, t.dp(12), 0, 0) }); s.addView(t.metin(i.metin, 28f, tip = t.baslikYazi).apply { gravity = Gravity.CENTER; setPadding(0, t.dp(18), 0, 0); setLineSpacing(0f, 1.15f); maxLines = 5; ellipsize = android.text.TextUtils.TruncateAt.END }); if (i.tekrar.isNotEmpty()) s.addView(t.metin(i.tekrar.replaceFirstChar { it.titlecase(TR) }, 15f, t.soluk).apply { gravity = Gravity.CENTER; setPadding(0, t.dp(12), 0, 0) }); s.addView(View(this), LinearLayout.LayoutParams(1, 0, 1.4f))
        s.addView(t.dugme("Tamam", true) { bas(Hatirlat.TAMAM) }.apply { minHeight = t.dp(64); textSize = 20f; background = t.basilir(t.vurgu, 32) }, LinearLayout.LayoutParams(-1, -2))
        s.addView(t.satir().apply { addView(t.dugme("10 dk sonra") { bas(Hatirlat.ERTELE) }.apply { minHeight = t.dp(56) }, LinearLayout.LayoutParams(0, -2, 1f).apply { rightMargin = t.dp(10) }); addView(t.dugme("1 saat sonra") { bas(Hatirlat.ERTELE1) }.apply { minHeight = t.dp(56) }, LinearLayout.LayoutParams(0, -2, 1f)) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(12) })
        s.addView(t.dugme("Yarın sabah 09:00") { bas(Hatirlat.ERTELE, An(An.simdi().gun + 1, 540).ms()) }.apply { minHeight = t.dp(56) }, LinearLayout.LayoutParams(-1, -2).apply { topMargin = t.dp(12) }); setContentView(s) }
}
