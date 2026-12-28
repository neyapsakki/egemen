package com.bilgin.yaz

/**
 * Söz nereden yazıya dönecek: internet varken Sunucu (bugünkü kalite), yokken telefonun içi.
 * Karar bir kez verilip bırakılmaz: Sunucu cevap vermezse ya da konuşurken bağlantı koparsa, baştan beri söylenenler telefonda yeniden okunur, söz kaybolmaz.
 * 1.0.25: Sunucu geç kalırsa telefon hemen yazmaya başlar ama Sunucu bırakılmaz, arkada ([golge]) dinlemeyi sürdürür; bitince ondan gelen yazı telefonunkinin yerine konur: hız telefondan, kalite Sunucu'dan.
 * 1.0.50: Sunucu hiç beklenmez. Telefonda ses tanıma varsa yazı ilk andan telefondan çıkar, Sunucu baştan arkada dinler; bitince önce telefonun düzeltilmişi, gelince Sunucu'nunki konur.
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
    interface DepoGeri { fun hazir(); fun canli(kesin: String, gecici: String); fun son(metin: String); fun iyi(metin: String); /** Son hâli beklerken gösterilecek daha doğru yazı; dinlemeyi bitirmez. */ fun ara(metin: String) {}; fun hata(mesaj: String); fun kapandi() }
    /** Telefonun içindeki tanıma. Bütün çağrılar arka iplikten, sırayla gelir. */
    interface Tanima { fun ses(pcm: ByteArray): String; fun bitir(): String; fun iyilestir(dur: () -> Boolean): String?; fun ara(dur: () -> Boolean): String? = null; fun kapat() }

    companion object { const val SON_MS = 3500L; /** Telefonda ses tanıma yokken: bağlantı ve son yazı için en çok beklenen süre. */ const val YALNIZ_MS = 10_000L; const val YALNIZ_SON_MS = 30_000L; const val YALNIZ = "Sunucu cevap vermiyor; telefonun içindeki ses tanıma da daha inmemiş"; const val GOLGE_MS = 7000L; const val SUSMA_MS = 1100; /** Sunucu'nun ilk yazısından sonra daha doğrusu için beklenen süre. */ const val GOLGE_IYI_MS = 3000L; private const val Z = "yol"; private const val ZG = "golge"
        /** Sunucu'nun yazısı telefonunkinin yerine konur mu: boşsa ya da sözün yarısından azsa konmaz. */
        fun yerine(sunucu: String, telefon: String): Boolean { val x = sozcuk(sunucu); return x > 0 && x * 2 >= sozcuk(telefon) }
        private fun sozcuk(s: String) = s.split(' ').count { it.isNotBlank() }
    }
    private var golge: Oturum.Baglanti? = null; private var golgeHazir = false; private var golgeSon: String? = null; private var bekleyenIyi: String? = null
    private enum class Yol { YOK, SUNUCU, TELEFON }
    private var yol = Yol.YOK; private var bag: Oturum.Baglanti? = null; private var hazirDendi = false; private var sonGeldi = false; private var bitirildi = false
    private val hepsi = ArrayList<ByteArray>()
    private var t: Tanima? = null      // yalnız arka iplikte
    /** Her «baglan» yeni bir dinlemedir; eskisinden geç gelenler sayı tutmadığı için karışmaz («Düzeltiyorum…» derken yeniden basılabilir). */
    @Volatile private var nesil = 0

    override fun baglan() {
        kapat(); yol = Yol.YOK; golgeHazir = false; golgeSon = null; bekleyenIyi = null; hazirDendi = false; sonGeldi = false; bitirildi = false; sonYazi = ""; arka { susma = 0 }
        if (sunucu != null && (netVar() || telefon == null)) {
            yol = Yol.SUNUCU
            bag = sunucu.invoke(Dinle(nesil)); bag!!.baglan()
            if (telefon != null) telefona("", true) else zaman.sonra(Z, YALNIZ_MS) { if (!hazirDendi) telefona(YALNIZ) }      // telefonda ses tanıma yoksa Sunucu sonsuza kadar beklenmez
        } else telefona("İnternet yok; telefonun içindeki ses tanıma da daha inmemiş")
    }

    private inner class Dinle(private val n: Int) : DepoGeri {
        private fun benim() = yol == Yol.SUNUCU && n == nesil
        private fun arkada() = yol == Yol.TELEFON && golge != null && n == nesil
        override fun hazir() { if (arkada()) { golgeHazir = true; if (bitirildi) zaman.sonra(ZG + "b", 200) { golge?.bitir() }; return }; if (!benim()) return; zaman.iptal(Z); hazirDendi = true; geri.hazir() }
        override fun canli(kesin: String, gecici: String) { if (benim()) geri.canli(kesin, gecici) }
        override fun son(metin: String) { if (arkada()) { golgeSon = metin; zaman.sonra(ZG + "i", GOLGE_IYI_MS) { golgeBitti() }; return }; if (!benim()) return; zaman.iptal(Z); sonGeldi = true; hepsi.clear(); geri.son(metin) }
        override fun iyi(metin: String) { if (arkada()) { if (metin.isNotBlank()) golgeSon = metin; golgeBitti(); return }; if (benim()) geri.iyi(metin) }
        override fun hata(mesaj: String) { if (arkada()) { golgeBitti(); return }; if (!benim()) return; if (sonGeldi) geri.kapandi() else telefona(mesaj) }
        override fun kapandi() { if (arkada()) { golgeBitti(); return }; if (!benim()) return; if (sonGeldi) geri.kapandi() else telefona("Bağlantı kapandı") }
    }

    /** Telefona geçiş: o ana kadarki ses baştan verilir. Telefonda model yoksa [mesaj] ile biter. */
    private fun golgeBitti() { golgeyiBirak(); bekleyenIyi?.let { iyiVer(it) } }
    private fun golgeyiBirak() { zaman.iptal(ZG); zaman.iptal(ZG + "i"); zaman.iptal(ZG + "b"); golge?.kapat(); golge = null }
    /** Son söz: Sunucu'nunki geldiyse o, gelmediyse telefonunki. */
    private fun iyiVer(tel: String) { bekleyenIyi = null; golgeyiBirak(); val s = golgeSon?.let { Duru.hayalet(it, tel).ifBlank { null } }; geri.iyi(if (s != null && yerine(s, tel)) s else tel) }
    private fun telefona(mesaj: String, arkadaKalsin: Boolean = false) {
        if (yol == Yol.TELEFON) return
        val n = nesil
        zaman.iptal(Z); val eski = if (arkadaKalsin) null else bag; if (arkadaKalsin) { golge = bag; golgeHazir = hazirDendi }; bag = null
        val ac = telefon ?: run { yol = Yol.YOK; eski?.kapat(); golgeyiBirak(); geri.hata(mesaj); return }
        yol = Yol.TELEFON; eski?.kapat(); if (!arkadaKalsin) yerelOldu()
        arka { if (n == nesil) try { t = ac() } catch (e: Throwable) { ana { if (n == nesil) { val g = golge; if (g == null) geri.hata("telefondaki ses tanıma açılamadı") else { golge = null; bag = g; yol = Yol.SUNUCU } } } } }      // telefonunki açılamazsa Sunucu öne geçer
        val l = hepsi.toList(); hepsi.clear(); l.forEach { oku(it) }
        if (!hazirDendi) { hazirDendi = true; geri.hazir() }
        if (bitirildi) bitirYerel()
    }
    @Volatile private var sonYazi = ""
    private var susma = 0; @Volatile private var sesli = 0      // susma: yalnız arka iplikte, son sözden beri geçen ms
    private fun oku(p: ByteArray) { val n = nesil; if (yuksek(p)) sesli++; arka { val x = t; if (n == nesil && x != null) { val m = x.ses(p); if (n == nesil && m != sonYazi) { susma = 0; sonYazi = m; ana { if (n == nesil) geri.canli(m, "") } } else if (n == nesil && !bitirildi && m.isNotBlank()) { susma += p.size / 32
        // Kısa bir susmada o ana kadarki söz dikkatlice yeniden okunur; yeniden konuşulursa bırakılır
        if (susma >= SUSMA_MS) { susma = Int.MIN_VALUE / 2; val b = sesli; val y = try { x.ara { n != nesil || bitirildi || sesli > b + 1 } } catch (e: Exception) { null }; if (y != null && n == nesil && !bitirildi && y != sonYazi) { sonYazi = y; ana { if (n == nesil) geri.canli(y, "") } } } } } } }
    private fun yuksek(p: ByteArray): Boolean { var t = 0L; var i = 0; while (i + 1 < p.size) { val v = (p[i].toInt() and 255) or (p[i + 1].toInt() shl 8); t += v.toLong() * v; i += 8 }; return p.size > 8 && t / (p.size / 8) > 700L * 700 }

    override fun ses(pcm: ByteArray) { when (yol) { Yol.TELEFON -> { golge?.ses(pcm); oku(pcm) }; Yol.SUNUCU -> { if (telefon != null) hepsi.add(pcm); bag?.ses(pcm) }; Yol.YOK -> {} } }

    override fun bitir() {
        if (bitirildi) return
        bitirildi = true
        when (yol) { Yol.TELEFON -> { if (golgeHazir) golge?.bitir(); bitirYerel() }; Yol.SUNUCU -> { if (telefon != null) zaman.sonra(Z, SON_MS) { if (!sonGeldi) telefona("", true) } else zaman.sonra(Z, YALNIZ_SON_MS) { if (!sonGeldi) telefona(YALNIZ) }; bag?.bitir() }; Yol.YOK -> {} }
    }
    private fun bitirYerel() { val n = nesil; arka { val x = t; if (n == nesil && x != null) {
        val m = x.bitir(); ana { if (n == nesil) geri.son(m) }
        val i = try { x.iyilestir { n != nesil } } catch (e: Exception) { null }
        ana { if (n == nesil) { val y = if (i.isNullOrBlank()) m else i; if (golge == null) iyiVer(y) else { bekleyenIyi = y; if (y != m) geri.ara(y); zaman.sonra(ZG, GOLGE_MS) { bekleyenIyi?.let { iyiVer(it) } } } } } } } }

    override fun kapat() { nesil++; zaman.iptal(Z); golgeyiBirak(); bekleyenIyi = null; bag?.kapat(); bag = null; hepsi.clear(); arka { t?.kapat(); t = null } }
}
