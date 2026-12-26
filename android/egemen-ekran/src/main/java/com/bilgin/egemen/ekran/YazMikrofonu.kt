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
 * İşletme sahibi 25.12.2026: «Egemen'de her şeyi güncelleyip bir yerden kullanırım, bir daha güvenlik istemez.» Bu yüzden ayrı uygulama ya da ayrı klavye değil:
 * Egemen'in zaten açık olan ekran yardımcısı içinde çalışır, yeni izin istemez. Dinleme akışını (Oturum ve yanındakiler) Egemen yazdı; Android'e bağlayan kısım Claude.
 * Şifre kutusunda hiç çıkmaz. Titreşim yoktur.
 * 1.0.22 (26.12.2026: «gönder butonunla aynı hizadaydı, kapatmak zorunda kaldım… istediğim yere koyabileyim»): düğme basılı tutmadan sürüklenir, bırakılan yerde kalır.
 * Yazı («Dinliyorum…») ayrı, dokunulmayan bir penceredir; düğmenin yeri dinlerken kaymaz. Basılı tutunca küçük menü açılır.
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
) {
    interface Alan {
        /** Alan hâlâ ekranda ve odakta mı; içeriği tazeler. */
        fun tazele(): Boolean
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
        fun menu()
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
        if (klavyeAcik && (if (dinliyor) d!!.alan.tazele() else bul() != null)) { kayip = 0; if (dinliyor) d!!.oturum.bak() else ac(); return }
        if (acik && !kesin && ++kayip < 3) return
        kapat()
    }

    fun kapat() { kayip = 0; is_?.birak(); is_ = null; if (durum.isNotEmpty()) { durum = ""; cerceve.yazi("") }; dugme?.let { cerceve.kapat(it) }; dugme = null }

    private fun ac() {
        if (dugme != null) return
        val m = MikDugme(c, cz).apply { contentDescription = "Konuşarak yaz"; setOnClickListener { basildi() } }
        dokunma(m); dugme = m; cerceve.ac(m)
    }

    @android.annotation.SuppressLint("ClickableViewAccessibility")
    private fun dokunma(v: View) {
        var bx = 0f; var by = 0f; var tas = false; var uzun = false
        val menu = Runnable { if (!tas) { uzun = true; cerceve.menu() } }
        v.setOnTouchListener { _, e ->
            when (e.actionMasked) {
                MotionEvent.ACTION_DOWN -> { bx = e.rawX; by = e.rawY; cerceve.degdi(bx.toInt(), by.toInt()); tas = false; uzun = false; v.isPressed = true; ana.postDelayed(menu, 600) }
                MotionEvent.ACTION_MOVE -> if (!uzun && (tas || abs(e.rawX - bx) + abs(e.rawY - by) > cz.dp(10))) { if (!tas) { tas = true; v.isPressed = false; ana.removeCallbacks(menu) }; cerceve.surukle((e.rawX - bx).toInt(), (e.rawY - by).toInt()) }
                MotionEvent.ACTION_UP, MotionEvent.ACTION_CANCEL -> { ana.removeCallbacks(menu); v.isPressed = false; if (tas) { if (e.actionMasked == MotionEvent.ACTION_UP) cerceve.surukle((e.rawX - bx).toInt(), (e.rawY - by).toInt()); cerceve.birak() } else if (!uzun && e.actionMasked == MotionEvent.ACTION_UP) v.performClick() }
            }
            true
        }
    }

    private fun yaz(m: String, renk: Int) { if (m != durum) { durum = m; cerceve.yazi(m) }; dugme?.zemin(renk); dugme?.contentDescription = if (m.startsWith("Dinliyorum") || m.startsWith("Bağlan")) "Bitir" else "Konuşarak yaz" }

    private fun yerelSifirla() { yerel = false }

    private fun basildi(deneme: Int = 0) {
        val d = is_
        if (d != null && d.suruyor) { d.bas(); return }
        val al = bul() ?: run { if (deneme < 5 && acik) ana.postDelayed({ basildi(deneme + 1) }, 150) else kapat(); return }      // kutu bir an görünmediyse basış boşa gitmez, yeniden bakılır
        if (!hazirMi()) return
        is_ = Dinleme(al).also { it.bas() }
    }

    inner class Dinleme(val alan: Alan) {
        private var yazabilir = true; private var bitiriliyor = false; private var uyari = ""; private var yazilamadi = false
        private val alici = object : Oturum.Alan {
            override fun oku(): Pair<String, Int> = if (yazabilir && alan.tazele()) alan.metin to alan.imlec else "" to 0
            override fun okunuyor() = yazabilir && alan.tazele()
            override fun yaz(yazi: String, imlec: Int) { if (!yazabilir) return; if (!alan.tazele() || !alan.yaz(yazi, imlec)) yazilamadi = true else yazilamadi = false }
        }
        private val geri: DepoBaglansi.GeriCagri = object : DepoBaglansi.GeriCagri {
            override fun hazir() { ana.post { oturum.hazir(); goster() } }
            override fun canli(kesin: String, gecici: String) { ana.post { oturum.canli(kesin, gecici) } }
            override fun son(metin: String) { ana.post { sonSoz = metin; oturum.son(metin); goster() } }
            override fun iyi(metin: String) { ana.post { sonSoz = metin; oturum.iyi(metin); goster() } }
            override fun hata(mesaj: String) { ana.post { oturum.hata(mesaj); goster() } }
            override fun kapandi() { ana.post { oturum.kapandi(); goster() } }
            override fun sesGonderildi(baytSayisi: Int) {}
        }
        private var sonSoz = ""
        val oturum: Oturum = Oturum(alici, MikrofonKoprusu({ p -> mikrofonAc { b -> val g = MikDugme.siddet(b); ana.post { dugme?.seviye(g) }; p(b) } }) { ana.post(it) }, depoAc(geri), AdliZaman({ r, ms -> ana.postDelayed(r, ms) }, { r -> ana.removeCallbacks(r) }),
            object : Oturum.GeriBildirim { override fun uyari(mesaj: String) { uyari = mesaj }; override fun durum(asama: Oturum.Durum) { goster() } })
        val suruyor get() = oturum.durum != Oturum.Durum.BOS

        fun bas() { if (oturum.durum == Oturum.Durum.BOS) yerelSifirla(); if (oturum.durum == Oturum.Durum.DINLIYOR) bitiriliyor = true; oturum.dugme(); goster() }
        fun birak() { oturum.klavyeKapti(); yazabilir = false }
        internal fun goster() {
            if (is_ !== this && is_ != null) return
            when (oturum.durum) {
                Oturum.Durum.BAGLANIYOR -> yaz("Bağlanıyorum, konuşun", 0xFFC77E12.toInt())
                Oturum.Durum.DINLIYOR -> if (bitiriliyor) yaz("Düzeltiyorum…", 0xFF5B7F9E.toInt()) else yaz(if (yerel) "Dinliyorum · internetsiz" else "Dinliyorum…", R_.DINLE)
                Oturum.Durum.BOS -> {
                    if (yazilamadi && sonSoz.isNotBlank()) { kopyala(sonSoz); yaz("Buraya yazamadım, kopyaladım", R_.VURGU); yazilamadi = false } else yaz(uyari, R_.VURGU)
                    if (durum.isNotEmpty()) ana.postDelayed({ if (is_?.suruyor != true) yaz("", R_.VURGU) }, 5000)
                }
            }
        }
    }
}
