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
    private var t: Tanima? = null      // yalnız arka iplikte
    /** Her «baglan» yeni bir dinlemedir; eskisinden geç gelenler sayı tutmadığı için karışmaz («Düzeltiyorum…» derken yeniden basılabilir). */
    @Volatile private var nesil = 0

    override fun baglan() {
        kapat(); yol = Yol.YOK; hazirDendi = false; sonGeldi = false; bitirildi = false; sonYazi = ""
        if (sunucu != null && (netVar() || telefon == null)) {
            yol = Yol.SUNUCU
            if (telefon != null) zaman.sonra(Z, HAZIR_MS) { if (yol == Yol.SUNUCU && !hazirDendi) telefona("") }
            bag = sunucu.invoke(Dinle(nesil)); bag!!.baglan()
        } else telefona("İnternet yok; telefonun içindeki ses tanıma da daha inmemiş")
    }

    private inner class Dinle(private val n: Int) : DepoGeri {
        private fun benim() = yol == Yol.SUNUCU && n == nesil
        override fun hazir() { if (!benim()) return; zaman.iptal(Z); hazirDendi = true; geri.hazir() }
        override fun canli(kesin: String, gecici: String) { if (benim()) geri.canli(kesin, gecici) }
        override fun son(metin: String) { if (!benim()) return; zaman.iptal(Z); sonGeldi = true; hepsi.clear(); geri.son(metin) }
        override fun iyi(metin: String) { if (benim()) geri.iyi(metin) }
        override fun hata(mesaj: String) { if (!benim()) return; if (sonGeldi) geri.kapandi() else telefona(mesaj) }
        override fun kapandi() { if (!benim()) return; if (sonGeldi) geri.kapandi() else telefona("Bağlantı kapandı") }
    }

    /** Telefona geçiş: o ana kadarki ses baştan verilir. Telefonda model yoksa [mesaj] ile biter. */
    private fun telefona(mesaj: String) {
        if (yol == Yol.TELEFON) return
        val n = nesil
        zaman.iptal(Z); val eski = bag; bag = null
        val ac = telefon ?: run { yol = Yol.YOK; eski?.kapat(); geri.hata(mesaj); return }
        yol = Yol.TELEFON; eski?.kapat(); yerelOldu()
        arka { if (n == nesil) try { t = ac() } catch (e: Throwable) { ana { if (n == nesil) geri.hata("telefondaki ses tanıma açılamadı") } } }
        val l = hepsi.toList(); hepsi.clear(); l.forEach { oku(it) }
        if (!hazirDendi) { hazirDendi = true; geri.hazir() }
        if (bitirildi) bitirYerel()
    }
    @Volatile private var sonYazi = ""
    private fun oku(p: ByteArray) { val n = nesil; arka { val x = t; if (n == nesil && x != null) { val m = x.ses(p); if (n == nesil && m != sonYazi) { sonYazi = m; ana { if (n == nesil) geri.canli(m, "") } } } } }

    override fun ses(pcm: ByteArray) { when (yol) { Yol.TELEFON -> oku(pcm); Yol.SUNUCU -> { if (telefon != null) hepsi.add(pcm); bag?.ses(pcm) }; Yol.YOK -> {} } }

    override fun bitir() {
        if (bitirildi) return
        bitirildi = true
        when (yol) { Yol.TELEFON -> bitirYerel(); Yol.SUNUCU -> { if (telefon != null) zaman.sonra(Z, SON_MS) { if (!sonGeldi) telefona("") }; bag?.bitir() }; Yol.YOK -> {} }
    }
    private fun bitirYerel() { val n = nesil; arka { val x = t; if (n == nesil && x != null) {
        val m = x.bitir(); ana { if (n == nesil) geri.son(m) }
        val i = try { x.iyilestir { n != nesil } } catch (e: Exception) { null }
        ana { if (n == nesil) geri.iyi(if (i.isNullOrBlank()) m else i) } } } }

    override fun kapat() { nesil++; zaman.iptal(Z); bag?.kapat(); bag = null; hepsi.clear(); arka { t?.kapat(); t = null } }
}
