package com.bilgin.egemen.ekran

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.view.Gravity
import android.view.View
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView
import com.bilgin.yaz.AdliZaman
import com.bilgin.yaz.DepoBaglansi
import com.bilgin.yaz.MikrofonKoprusu
import com.bilgin.yaz.Oturum
import com.bilgin.yaz.ParolaKarari

/**
 * 1.0.17 — Klavye açılınca üstünde küçük mikrofon; konuşunca yazı alanına anlık yazar.
 * İşletme sahibi 25.12.2026: «Egemen'de her şeyi güncelleyip bir yerden kullanırım, bir daha güvenlik istemez.» Bu yüzden ayrı uygulama ya da ayrı klavye değil:
 * Egemen'in zaten açık olan ekran yardımcısı içinde çalışır, yeni izin istemez. Dinleme akışını (Oturum ve yanındakiler) Egemen yazdı; Android'e bağlayan kısım Claude.
 * Şifre kutusunda hiç çıkmaz. Titreşim yoktur.
 */
class YazMikrofonu(
    private val c: Context,
    private val cz: Cizer,
    /** Odaktaki yazı alanı; yoksa, şifreyse ya da korunan uygulamadaysa null. */
    private val bul: () -> Alan?,
    private val koy: (View) -> Unit,
    private val at: (View) -> Unit,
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

    companion object {
        /** Erişilebilirlik düğümü şifre kutusu mu. */
        fun sifreMi(isPassword: Boolean, inputType: Int) = isPassword || ParolaKarari.parolaMi(inputType)
    }

    private val ana = Handler(Looper.getMainLooper())
    private var kutu: LinearLayout? = null; private var yaziY: TextView? = null; private var dugme: ImageView? = null
    internal var is_: Dinleme? = null; private set
    val acik get() = kutu != null
    val gorunum: View? get() = kutu
    val durum get() = yaziY?.text?.toString() ?: ""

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
        if (klavyeAcik && (if (dinliyor) d!!.alan.tazele() else bul() != null)) { kayip = 0; if (!dinliyor) ac(); return }
        if (acik && !kesin && ++kayip < 3) return
        kapat()
    }

    fun kapat() { kayip = 0; is_?.birak(); is_ = null; kutu?.let(at); kutu = null; yaziY = null; dugme = null }

    private fun ac() {
        if (kutu != null) return
        val y = cz.yazi("", 14f).apply { visibility = View.GONE; setPadding(cz.dp(12), 0, cz.dp(2), 0); maxLines = 1 }
        val m = ImageView(c).apply { setImageResource(R.drawable.egemen_mikrofon); setPadding(cz.dp(11), cz.dp(11), cz.dp(11), cz.dp(11)); contentDescription = "Konuşarak yaz"; isHapticFeedbackEnabled = false; setOnClickListener { basildi() } }
        kutu = LinearLayout(c).apply { gravity = Gravity.CENTER_VERTICAL; background = cz.kutu(R_.ZEMIN, 24, 0x33FFFFFF); addView(y); addView(m, LinearLayout.LayoutParams(cz.dp(46), cz.dp(46))) }
        yaziY = y; dugme = m; koy(kutu!!)
    }

    private fun yaz(m: String, renk: Int) { yaziY?.apply { text = m; visibility = if (m.isEmpty()) View.GONE else View.VISIBLE }; dugme?.setColorFilter(renk); dugme?.contentDescription = if (m.startsWith("Dinliyorum") || m.startsWith("Bağlan")) "Bitir" else "Konuşarak yaz" }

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
        val oturum: Oturum = Oturum(alici, MikrofonKoprusu(mikrofonAc) { ana.post(it) }, depoAc(geri), AdliZaman({ r, ms -> ana.postDelayed(r, ms) }, { r -> ana.removeCallbacks(r) }),
            object : Oturum.GeriBildirim { override fun uyari(mesaj: String) { uyari = mesaj }; override fun durum(asama: Oturum.Durum) { goster() } })
        val suruyor get() = oturum.durum != Oturum.Durum.BOS

        fun bas() { if (oturum.durum == Oturum.Durum.DINLIYOR) bitiriliyor = true; oturum.dugme(); goster() }
        fun birak() { oturum.klavyeKapti(); yazabilir = false }
        private fun goster() {
            if (is_ !== this && is_ != null) return
            when (oturum.durum) {
                Oturum.Durum.BAGLANIYOR -> yaz("Bağlanıyorum, konuşun", 0xFFFFB74D.toInt())
                Oturum.Durum.DINLIYOR -> if (bitiriliyor) yaz("Düzeltiyorum…", 0xFF90CAF9.toInt()) else yaz("Dinliyorum…", 0xFFFF6B6B.toInt())
                Oturum.Durum.BOS -> {
                    if (yazilamadi && sonSoz.isNotBlank()) { kopyala(sonSoz); yaz("Buraya yazamadım, kopyaladım", 0xFFFFFFFF.toInt()); yazilamadi = false } else yaz(uyari, 0xFFFFFFFF.toInt())
                    if (durum.isNotEmpty()) ana.postDelayed({ if (is_?.suruyor != true) yaz("", 0xFFFFFFFF.toInt()) }, 5000)
                }
            }
        }
    }
}
