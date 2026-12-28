package com.bilgin.egemen.ekran

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.view.MotionEvent
import android.view.View
import com.bilgin.yaz.AdliZaman
import com.bilgin.yaz.DepoBaglansi
import com.bilgin.yaz.MikrofonKoprusu
import com.bilgin.yaz.Oturum
import com.bilgin.yaz.ParolaKarari
import kotlin.math.abs

/**
 * 1.0.17 — Klavye açılınca üstünde küçük mikrofon; konuşunca yazı alanına anlık yazar.
 * Ayrı uygulama ya da ayrı klavye değil:
 * Egemen'in zaten açık olan ekran yardımcısı içinde çalışır, yeni izin istemez. Dinleme akışını (Oturum ve yanındakiler) Egemen yazdı; Android'e bağlayan kısım Claude.
 * Şifre kutusunda hiç çıkmaz. Titreşim yoktur.
 * 1.0.22: düğme basılı tutmadan sürüklenir, bırakılan yerde kalır.
 * Uyarı yazısı ayrı, dokunulmayan bir penceredir; düğmenin yeri dinlerken kaymaz. Basılı tutunca küçük menü açılır.
 */
class YazMikrofonu(
    private val c: Context,
    private val cz: Cizer,
    /** Odaktaki yazı alanı; yoksa, şifreyse ya da korunan uygulamadaysa null. */
    private val bul: () -> Alan?,
    private val cerceve: Cerceve,
    private val depoAc: (DepoBaglansi.GeriCagri) -> Oturum.Baglanti,
    private val mikrofonAc: ((ByteArray) -> Unit) -> (() -> Unit),
    /** İzin / bağlantı eksikse nedenini söyleyip yönlendirir; tamamsa true. */
    private val hazirMi: () -> Boolean,
    private val kopyala: (String) -> Unit,
    /** Odakta kutu yokken basıldı: ekrandaki yazı yerini bulur; yoksa null döner (Egemen dinler). */
    private val yerBul: ((Alan?) -> Unit) -> Unit = { it(null) },
    /** Yazılan söz ve kullanıcının onu elle düzelttikten sonraki hâli: kişisel sözlük buradan öğrenir. */
    private val duzeltildi: (String, String) -> Boolean = { _, _ -> true },
    /** 1.0.45: kaç dokunuş ne yapar (1, 2, 3; 0 basılı tutma). Kullanıcı Ayarlar'dan seçer: yaz, asistan, ayar, menu, yeni, notlar, hatirlat, yok. */
    private val hareket: (Int) -> String = { n -> when (n) { 0 -> "asistan"; 1 -> "yaz"; 3 -> "menu"; else -> "yok" } },
) {
    interface Alan {
        /** Bu yazının kutunun soluk ipucusu olduğu anlaşıldı; bir daha gerçek yazı sayılmasın. */
        fun soluk(yazi: String) {}
        /** Alan hâlâ ekranda ve odakta mı; içeriği tazeler. */
        fun tazele(): Boolean
        /** Konuşma sürerken: klavye inip odak gitse de kutu ekranda duruyorsa yazmayı sürdürür. */
        fun surer(): Boolean = tazele()
        val metin: String
        val imlec: Int
        fun yaz(metin: String, imlec: Int): Boolean
        fun ayniMi(o: Alan): Boolean
    }

    /** Pencereler servistedir; burada yalnız ne istendiği söylenir. */
    interface Cerceve {
        fun ac(dugme: View)
        fun kapat(dugme: View)
        /** Düğmenin yanındaki yazı; boşsa kaldırılır. */
        fun yazi(m: String)
        /** Parmağın ekranda değdiği yer: düğmenin yan kalıp kalmadığı buradan da anlaşılır. */
        fun degdi(x: Int, y: Int) {}
        /** Parmak ilk değdiği yerden bu kadar uzakta (piksel). */
        fun surukle(dx: Int, dy: Int)
        fun birak()
        /** Basılı tutunca: Egemen açılır ve hemen dinler. */
        fun asistan() = menu()
        /** Basılı tutup sürükledi: dinletmek değil, taşımak istemiş. */
        fun asistanBirak() {}
        /** Menü istenince. */
        fun menu()
        /** 1.0.52: konuşurken düğmenin yanındaki küçük ✕ çıksın / gitsin. */
        fun carpi(v: Boolean) {}
        /** ✕ ile silindi; [geri] söyleneni yeniden yazar. */
        fun silindi(geri: () -> Unit) {}
        /** Seçilen öteki iş: ayar, yeni (not), notlar, hatirlat. */
        fun eylem(ad: String) {}
        /** Kısa dokunuş Egemen'in dinlemesini bitiriyorsa (ya da sorduğuna cevap veriliyorsa) true. */
        fun asistanBas(): Boolean = false
    }

    companion object {
        /** Erişilebilirlik düğümü şifre kutusu mu. */
        fun sifreMi(isPassword: Boolean, inputType: Int) = isPassword || ParolaKarari.parolaMi(inputType)
    }

    private val ana = Handler(Looper.getMainLooper())
    private var dugme: MikDugme? = null
    internal var is_: Dinleme? = null; private set
    val acik get() = dugme != null
    val gorunum: View? get() = dugme
    var durum = ""; private set
    /** Telefonun içinde yazılıyorsa «İnternetsiz» denir. */
    var yerel = false; set(v) { field = v; is_?.goster() }

    private var kayip = 0
    /** Alan ya da klavye bir an görünmedi; kısa süre sonra yeniden bakılmalı. */
    val bekliyor get() = kayip > 0

    /**
     * Klavye açıldı / kapandı / alan değişti.
     * 1.0.19: yazı yazılırken Android odağı ya da klavyeyi bir an «yok» gösterebiliyor. Düğme o an kapanıp yeniden açılınca basış boşa gidiyordu
     * (sanal telefonda bir kez görüldü). [kesin] değilse üst üste üç kez görünmeyince kapanır; şifre kutusunda hemen kapanır.
     */
    fun denetle(klavyeAcik: Boolean, kesin: Boolean = true) {
        val d = is_; val dinliyor = d != null && d.suruyor
        if (klavyeAcik && (if (dinliyor) d!!.alan.surer() else bul() != null)) { kayip = 0; if (dinliyor) d!!.oturum.bak() else ac(); return }
        if (acik && !kesin && ++kayip < 3) return
        kapat()
    }
    /** 1.0.33: düğme klavyeye bağlı değil, hep ekranda. Konuşma yalnız yazılan kutu ekrandan gidince biter; düğme durur. */
    fun hepAcik() { val d = is_; if (d != null && d.suruyor) { if (d.alan.surer()) { kayip = 0; d.oturum.bak() } else if (++kayip >= 3) { kayip = 0; is_ = null; d.birak(); durum = ""; cerceve.yazi(""); dugme?.zemin(R_.MIK); dugme?.contentDescription = "Konuşarak yaz"; carpiBak() } } else { kayip = 0; ac() } }

    /** Egemen dinliyor: düğme turuncu olur, sesle büyür. */
    fun asistanHal(v: Boolean) { if (is_?.dinliyor == true) return; dugme?.zemin(if (v) R_.ASISTAN else R_.MIK); dugme?.contentDescription = if (v) "Asistan açık, durdur" else "Konuşarak yaz" }
    fun asistanSes(s: Float) { if (is_?.dinliyor != true) dugme?.seviye(s) }

    fun kapat() { kayip = 0; val b = is_; is_ = null; b?.birak(); carpiBak(); durum = ""; cerceve.yazi(""); dugme?.let { cerceve.kapat(it) }; dugme = null }

    private fun ac() {
        if (dugme != null) return
        val m = MikDugme(c, cz).apply { contentDescription = "Konuşarak yaz"; setOnClickListener { asistanTik = false; if (is_?.dinliyor == true) basildi() else if (cerceve.asistanBas()) asistanTik = true else basildi() } }
        dokunma(m); dugme = m; cerceve.ac(m)
    }

    private var tikSon = 0L; private var tikSay = 0; private var tikBasladi = false; private var ucSon = -9999L
    private var asistanTik = false; private var bekle: Runnable? = null
    private fun sonra(ms: Long, f: () -> Unit) { bekle?.let { ana.removeCallbacks(it) }; bekle = Runnable { bekle = null; f() }.also { ana.postDelayed(it, ms) } }
    /** İlk dokunuşun başlattığı yazma bırakılır (yeni başlamış, bir şey yazmamıştır). Önceden süren yazma atılmaz. */
    private fun ilkiBirak() { ucSon = android.os.SystemClock.uptimeMillis(); val d = is_; if (tikBasladi && d != null && d.dinliyor) { is_ = null; d.birak(); durum = ""; cerceve.yazi(""); dugme?.zemin(R_.MIK); dugme?.contentDescription = "Konuşarak yaz"; carpiBak() } }
    private fun yap(ad: String) { when (ad) { "yaz" -> { ucSon = -9999L; basildi() }; "asistan" -> cerceve.asistan(); "menu" -> cerceve.menu(); "yok" -> {}; else -> cerceve.eylem(ad) } }
    /**
     * Bir dokunuş yazmaksa beklenmeden başlar; ikinci dokunuş gelirse o yazma bırakılıp çift dokunuşun işi yapılır. Yazma ya da asistan dinliyorsa ilk dokunuş hep onu bitirir.
     * Üçüncü dokunuşun da bir işi varsa çift dokunuş çeyrek saniye bekler.
     */
    private fun tikla(v: View) {
        val z = android.os.SystemClock.uptimeMillis(); tikSay = if (z - tikSon < 450) tikSay + 1 else 1; tikSon = z; val bir = hareket(1); val iki = hareket(2); val uc = hareket(3)
        when (tikSay) {
            1 -> { tikBasladi = is_?.dinliyor != true; if (bir == "yaz" || !tikBasladi) v.performClick() else { asistanTik = cerceve.asistanBas(); if (!asistanTik) { if (iki == "yok" && uc == "yok") yap(bir) else sonra(460) { yap(bir) } } } }
            2 -> if (iki != "yok") { ilkiBirak(); val f = { if (!(iki == "asistan" && asistanTik)) yap(iki) }; if (uc == "yok") { bekle?.let { ana.removeCallbacks(it) }; f() } else sonra(270, f) }
            3 -> if (uc != "yok") { bekle?.let { ana.removeCallbacks(it) }; bekle = null; ilkiBirak(); yap(uc) }
        }
    }

    @android.annotation.SuppressLint("ClickableViewAccessibility")
    private fun dokunma(v: View) {
        var bx = 0f; var by = 0f; var tas = false; var uzun = false; var yazBitti = false
        var bekUzun = false; val uzunIs = Runnable { if (bekUzun) { bekUzun = false; yap(hareket(0)) } }      // asistandan başkası biraz geç açılır: basılı tutup sürükleyen düğmeyi taşımak istemiştir
        val menu = Runnable { val d = is_; val ne = hareket(0); if (!tas && (ne != "yok" || d?.dinliyor == true)) { uzun = true; yazBitti = d?.dinliyor == true; v.isPressed = false; if (d != null && d.dinliyor) d.bas() else if (ne == "asistan" || ne == "yaz") yap(ne) else { bekUzun = true; ana.postDelayed(uzunIs, 250) } } }      // yazarken basılı tutmak yalnız yazmayı bitirir
        v.setOnTouchListener { _, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { bx = e.rawX; by = e.rawY; cerceve.degdi(bx.toInt(), by.toInt()); tas = false; uzun = false; v.isPressed = true; ana.postDelayed(menu, 450) }
                MotionEvent.ACTION_MOVE -> if (uzun && !yazBitti && (bekUzun || hareket(0) == "asistan") && abs(e.rawX - bx) + abs(e.rawY - by) > cz.dp(if (bekUzun) 14 else 36)) { uzun = false; tas = true; if (bekUzun) { bekUzun = false; ana.removeCallbacks(uzunIs) } else cerceve.asistanBirak(); cerceve.surukle((e.rawX - bx).toInt(), (e.rawY - by).toInt()) } else if (!uzun && (tas || abs(e.rawX - bx) + abs(e.rawY - by) > cz.dp(10))) { if (!tas) { tas = true; v.isPressed = false; ana.removeCallbacks(menu) }; cerceve.surukle((e.rawX - bx).toInt(), (e.rawY - by).toInt()) }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> { ana.removeCallbacks(menu); v.isPressed = false; if (bekUzun) { ana.removeCallbacks(uzunIs); if (e.actionMasked == MotionEvent.ACTION_UP) uzunIs.run() else bekUzun = false }; if (tas) { if (e.actionMasked == MotionEvent.ACTION_UP) cerceve.surukle((e.rawX - bx).toInt(), (e.rawY - by).toInt()); cerceve.birak() } else if (!uzun && e.actionMasked == MotionEvent.ACTION_UP) tikla(v) }
            }
            true
        }
    }

    /** Dinlerken, bağlanırken ve düzeltirken ekrana yazı çıkmaz: kırmızı düğme dinliyor, mavi düğme bitti demektir. Yalnız olmayan bir şey yazıyla söylenir. */
    private fun yaz(m: String, renk: Int) { val hal = m.startsWith("Dinliyorum") || m.startsWith("Bağlan") || m.startsWith("Düzelt"); if (m != durum) { durum = m; cerceve.yazi(if (hal) "" else m) }; dugme?.zemin(renk); dugme?.contentDescription = if (hal && !m.startsWith("Düzelt")) "Bitir" else "Konuşarak yaz"; carpiBak() }

    private var carpiVar = false; private val carpiAc = Runnable { if (is_?.dinliyor == true && !carpiVar) { carpiVar = true; cerceve.carpi(true) } }
    /** Çift dokunuşta yanıp sönmesin diye ✕ biraz sonra çıkar; dinleme bitince hemen gider. */
    private fun carpiBak() { val v = is_?.let { it.dinliyor && !it.bitiyor } == true; ana.removeCallbacks(carpiAc); if (v) { if (!carpiVar) ana.postDelayed(carpiAc, 700) } else if (carpiVar) { carpiVar = false; cerceve.carpi(false) } }
    /** ✕: söylenen silinir, kutu konuşmadan önceki hâline döner. */
    fun sil() { val d = is_ ?: return; if (!d.dinliyor) return; val y = d.oturum.sil(); is_ = null; durum = ""; cerceve.yazi(""); dugme?.zemin(R_.MIK); dugme?.contentDescription = "Konuşarak yaz"; carpiBak(); if (y != null) cerceve.silindi { if (d.alan.surer()) d.alan.yaz(y, d.oturum.silinenImlec.coerceIn(0, y.length)) } }

    private fun yerelSifirla() { yerel = false }

    private fun basildi(deneme: Int = 0) {
        val d = is_
        if (d != null && d.dinliyor) { d.bas(); return }; if (deneme > 0 && android.os.SystemClock.uptimeMillis() - ucSon < 1500) return
        val al = bul() ?: run { if (deneme < 2 && acik) ana.postDelayed({ basildi(deneme + 1) }, 120) else if (hazirMi()) yerBul { a -> if (a != null && acik && is_?.dinliyor != true && android.os.SystemClock.uptimeMillis() - ucSon > 1500) { val y = Dinleme(a); is_ = y; y.bas() } }; return }      // kutu bir an görünmediyse basış boşa gitmez, yeniden bakılır
        if (!hazirMi()) return
        val y = Dinleme(al); if (d != null && d.suruyor && d.alan.ayniMi(al)) d.oturum.ardil = y.oturum      // önceki sözün düzeltmesi arkada sürer
        is_ = y; y.bas()
    }

    inner class Dinleme(val alan: Alan) {
        private var yazabilir = true; private var bitiriliyor = false; private var uyari = ""; private var yazilamadi = false
        private val alici = object : Oturum.Alan {
            override fun oku(): Pair<String, Int> = if (yazabilir && alan.surer()) alan.metin to alan.imlec else "" to 0
            override fun okunuyor() = yazabilir && alan.surer()
            override fun soluk(yazi: String) = alan.soluk(yazi)
            override fun iz(ne: () -> String) { if (c.packageName.endsWith(".deneme")) android.util.Log.d("EgemenYaz", ne()) }
            override fun yaz(yazi: String, imlec: Int) { if (!yazabilir) return; if (!alan.surer() || !alan.yaz(yazi, imlec)) yazilamadi = true else yazilamadi = false }
        }
        private val geri: DepoBaglansi.GeriCagri = object : DepoBaglansi.GeriCagri {
            override fun hazir() { ana.post { oturum.hazir(); goster() } }
            override fun canli(kesin: String, gecici: String) { ana.post { oturum.canli(kesin, gecici) } }
            override fun son(metin: String) { ana.post { sonSoz = metin; oturum.son(metin); goster() } }
            override fun iyi(metin: String) { ana.post { sonSoz = metin; oturum.iyi(metin); goster() } }
            override fun ara(metin: String) { ana.post { oturum.ara(metin) } }
            override fun hata(mesaj: String) { ana.post { oturum.hata(mesaj); goster() } }
            override fun kapandi() { ana.post { oturum.kapandi(); goster() } }
            override fun sesGonderildi(baytSayisi: Int) {}
        }
        private var sonSoz = ""; private var izlendi = false
        /** Yazdıktan sonraki bir dakika: kullanıcı bir adı elle düzelttiyse (yazı iki bakışta aynı kaldıysa) öğrenilir. */
        private fun duzeltmeBak(soz: String, kez: Int, once: String) { if (kez > 20) return; ana.postDelayed({ if (is_ != null && is_ !== this && is_?.suruyor == true) return@postDelayed; val y = if (alan.tazele()) alan.metin else ""; if (y.isBlank()) return@postDelayed      // gönderildi ya da kutudan çıkıldı
            if (y == once && soz !in y && duzeltildi(soz, y)) return@postDelayed; duzeltmeBak(soz, kez + 1, y) }, 3000) }
        val oturum: Oturum = Oturum(alici, MikrofonKoprusu({ p -> mikrofonAc { b -> val g = MikDugme.siddet(b); ana.post { dugme?.seviye(g) }; p(b) } }) { ana.post(it) }, depoAc(geri), AdliZaman({ r, ms -> ana.postDelayed(r, ms) }, { r -> ana.removeCallbacks(r) }),
            object : Oturum.GeriBildirim { override fun uyari(mesaj: String) { uyari = mesaj }; override fun durum(asama: Oturum.Durum) { goster() } })
        init { if (Buyuk.acik(c)) oturum.iyiBekleme = Buyuk.EN_COK_BEKLE + 3000 }
        val suruyor get() = oturum.durum != Oturum.Durum.BOS
        val bitiyor get() = bitiriliyor
        /** Mikrofon açık ya da söz daha bitmedi. Yalnız düzeltme bekleniyorsa false: o sırada basış yeni sözü başlatır. */
        val dinliyor get() = suruyor && !oturum.sonBekliyor

        fun bas() { if (oturum.durum == Oturum.Durum.BOS) yerelSifirla(); if (oturum.durum == Oturum.Durum.DINLIYOR) bitiriliyor = true; oturum.dugme(); goster() }
        /** Klavye kapandı ya da kutu değişti: mikrofon ve bağlantı o an kapanır, arkada iş kalmaz. */
        fun birak() { yazabilir = false; oturum.birak() }
        internal fun goster() {
            if (is_ !== this) return      // bırakılmış dinlemeden geç gelen haber ekrana yazı koyamaz (1.0.31: «Dinliyorum» mikrofon kapandıktan sonra ekranda kalıyordu)
            when (oturum.durum) {
                Oturum.Durum.BAGLANIYOR -> yaz("Bağlanıyorum, konuşun", R_.DINLE)      // ses o an alınmaya başlar: kullanıcı için «dinliyor»dur
                Oturum.Durum.DINLIYOR -> if (bitiriliyor) yaz("Düzeltiyorum…", 0xFF5B7F9E.toInt()) else yaz(if (yerel) "Dinliyorum · internetsiz" else "Dinliyorum…", R_.DINLE)
                Oturum.Durum.BOS -> {
                    if (sonSoz.isNotBlank() && !izlendi && oturum.kutudaGoruldu) { izlendi = true; duzeltmeBak(sonSoz, 0, "") }
                    if (yazilamadi && sonSoz.isNotBlank() && !oturum.kutudaGoruldu) { kopyala(sonSoz); yaz("Buraya yazamadım, kopyaladım", R_.MIK); yazilamadi = false } else yaz(uyari, R_.MIK)
                    if (durum.isNotEmpty()) ana.postDelayed({ if (is_?.suruyor != true && dugme != null) yaz("", R_.MIK) }, 5000)
                }
            }
        }
    }
}
