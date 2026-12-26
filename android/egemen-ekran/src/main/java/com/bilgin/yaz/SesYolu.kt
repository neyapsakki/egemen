package com.bilgin.yaz

/**
 * Söz nereden yazıya dönecek: internet varken Sunucu (bugünkü kalite), yokken telefonun içi.
 * Karar bir kez verilip bırakılmaz: Sunucu cevap vermezse ya da konuşurken bağlantı koparsa, baştan beri söylenenler telefonda yeniden okunur, söz kaybolmaz.
 * Android'e bağımlı değildir (birim denemesi: SesYoluTest).
 */
class SesYolu(
    private val netVar: () -> Boolean,
    /** Sunucu bağlantısı; telefon Depo'ya bağlı değilse null. */
    private val sunucu: ((DepoGeri) -> Oturum.Baglanti)?,
    /** Telefonun içindeki tanıma; modeli daha inmediyse null. */
    private val telefon: (() -> Tanima)?,
    private val geri: DepoGeri,
    private val zaman: Oturum.Zaman,
    /** Ağır işler sırayla burada (arka iplik), sonuçlar [ana] ile ana iplikte. */
    private val arka: (() -> Unit) -> Unit,
    private val ana: (() -> Unit) -> Unit,
    /** true: telefonda yazılıyor. Yalnız değişince çağrılır. */
    private val yerelOldu: () -> Unit = {},
) : Oturum.Baglanti {
    interface DepoGeri { fun hazir(); fun canli(kesin: String, gecici: String); fun son(metin: String); fun iyi(metin: String); fun hata(mesaj: String); fun kapandi() }
    /** Telefonun içindeki tanıma. Bütün çağrılar arka iplikten, sırayla gelir. */
    interface Tanima { fun ses(pcm: ByteArray): String; fun bitir(): String; fun iyilestir(dur: () -> Boolean): String?; fun kapat() }

    companion object { const val HAZIR_MS = 3500L; const val SON_MS = 8000L; private const val Z = "yol" }
    private enum class Yol { YOK, SUNUCU, TELEFON }
    private var yol = Yol.YOK; private var bag: Oturum.Baglanti? = null; private var hazirDendi = false; private var sonGeldi = false; private var bitirildi = false
    private val hepsi = ArrayList<ByteArray>()
    @Volatile private var kapali = false; private var t: Tanima? = null      // t yalnız arka iplikte

    override fun baglan() {
        if (sunucu != null && (netVar() || telefon == null)) {
            yol = Yol.SUNUCU
            if (telefon != null) zaman.sonra(Z, HAZIR_MS) { if (yol == Yol.SUNUCU && !hazirDendi) telefona("") }
            bag = sunucu.invoke(dinle); bag!!.baglan()
        } else telefona("İnternet yok; telefonun içindeki ses tanıma da daha inmemiş")
    }

    private val dinle = object : DepoGeri {
        private fun benim() = yol == Yol.SUNUCU && !kapali
        override fun hazir() { if (!benim()) return; zaman.iptal(Z); hazirDendi = true; geri.hazir() }
        override fun canli(kesin: String, gecici: String) { if (benim()) geri.canli(kesin, gecici) }
        override fun son(metin: String) { if (!benim()) return; zaman.iptal(Z); sonGeldi = true; hepsi.clear(); geri.son(metin) }
        override fun iyi(metin: String) { if (benim()) geri.iyi(metin) }
        override fun hata(mesaj: String) { if (!benim()) return; if (sonGeldi) geri.kapandi() else telefona(mesaj) }
        override fun kapandi() { if (!benim()) return; if (sonGeldi) geri.kapandi() else telefona("Bağlantı kapandı") }
    }

    /** Telefona geçiş: o ana kadarki ses baştan verilir. Telefonda model yoksa [mesaj] ile biter. */
    private fun telefona(mesaj: String) {
        if (yol == Yol.TELEFON || kapali) return
        zaman.iptal(Z); val eski = bag; bag = null
        val ac = telefon ?: run { yol = Yol.YOK; eski?.kapat(); geri.hata(mesaj); return }
        yol = Yol.TELEFON; eski?.kapat(); yerelOldu()
        arka { if (!kapali) try { t = ac() } catch (e: Throwable) { ana { if (!kapali) geri.hata("telefondaki ses tanıma açılamadı") } } }
        val l = hepsi.toList(); hepsi.clear(); l.forEach { oku(it) }
        if (!hazirDendi) { hazirDendi = true; geri.hazir() }
        if (bitirildi) bitirYerel()
    }
    private var sonYazi = ""
    private fun oku(p: ByteArray) = arka { val x = t; if (!kapali && x != null) { val m = x.ses(p); if (m != sonYazi) { sonYazi = m; ana { if (!kapali) geri.canli(m, "") } } } }

    override fun ses(pcm: ByteArray) { when (yol) { Yol.TELEFON -> oku(pcm); Yol.SUNUCU -> { if (telefon != null) hepsi.add(pcm); bag?.ses(pcm) }; Yol.YOK -> {} } }

    override fun bitir() {
        if (bitirildi) return
        bitirildi = true
        when (yol) { Yol.TELEFON -> bitirYerel(); Yol.SUNUCU -> { if (telefon != null) zaman.sonra(Z, SON_MS) { if (!sonGeldi) telefona("") }; bag?.bitir() }; Yol.YOK -> {} }
    }
    private fun bitirYerel() = arka { val x = t; if (!kapali && x != null) {
        val m = x.bitir(); ana { if (!kapali) geri.son(m) }
        val i = try { x.iyilestir { kapali } } catch (e: Exception) { null }
        if (!kapali) ana { if (!kapali) geri.iyi(if (i.isNullOrBlank()) m else i) } } }

    override fun kapat() { if (kapali) return; kapali = true; zaman.iptal(Z); bag?.kapat(); bag = null; hepsi.clear(); arka { t?.kapat(); t = null } }
}
