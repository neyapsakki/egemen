package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** 1.0.40 — Kargo bildirimi: hangi aşamada olduğu anlaşılır, «kargom nerede» diye sorulunca söylenir. Reklam bildirimi kargo sayılmaz. Android'e bağımlı değildir. */
object Kargo {
    enum class Durum(val yazi: String) { YOLDA("yola çıkmış"), DAGITIM("dağıtıma çıkmış"), SUBE("teslim alınmayı bekliyor"), TESLIM("teslim edilmiş") }
    data class Olay(val kim: String, val durum: Durum, val no: String, val an: Long)
    private val KONU = Regex("\\b(?:kargo|gonderi|siparis|paket|teslimat|urun)"); private val REKLAM = Regex("kargo bedava|bedava kargo|ucretsiz kargo|kargo ucretsiz|firsat|kampanya|indirim|kupon|kazan|hemen al|sepet|degerlendir|yorum yap")
    private val ADIM = listOf(Durum.TESLIM to Regex("teslim edil(?:di|mis)|teslim edilmistir|teslim ettik|teslimat tamamlandi"), Durum.SUBE to Regex("teslim almaniz|teslim alabilir|teslim noktasi|teslimat noktasi|subeden|subede|subemizde|gel al|kargo kutu"), Durum.DAGITIM to Regex("dagitima cik|dagitimda|bugun (?:size |adresinize )?(?:teslim|gel|ulas)|kuryede|kuryemiz|kapinizda|yaklasti"), Durum.YOLDA to Regex("yola cik|kargoya veril|kargoya teslim|kargolandi|tasima surecinde|transfer|hazirlanip gonder"))
    private val OLMADI = Regex("teslim edilemedi|bulunamadiniz|adresinizde bulun"); private val NO = Regex("(?<!\\d)\\d{8,20}(?!\\d)")
    /** [uygulama]: bildirimi gönderen uygulamanın adı. */
    fun bul(uygulama: String, baslik: String, yazi: String, an: Long): Olay? { val m = "$baslik\n$yazi"; if (m.length !in 12..900 || Taninan.gizliMi(m)) return null; val s = Komut.duz(m); if (!KONU.containsMatchIn(s) || REKLAM.containsMatchIn(s)) return null
        val d = if (OLMADI.containsMatchIn(s)) Durum.SUBE else ADIM.firstOrNull { it.second.containsMatchIn(s) }?.first ?: return null; return Olay(uygulama, d, NO.find(m)?.value ?: "", an) }
    /** Aynı gönderinin yalnız son hâli, yeniden eskiye; teslim edilen iki gün, ötekiler on beş gün tutulur. */
    fun ekle(l: List<Olay>, o: Olay): List<Olay> = (listOf(o) + l.filter { !(it.kim == o.kim && (it.no == o.no || it.no.isEmpty() || o.no.isEmpty())) }).filter { o.an - it.an < (if (it.durum == Durum.TESLIM) 2 else 15) * 86400_000L }.take(20)
    private val SORU = Regex("^(?:(?:benim|bizim) )?kargo(?:m|muz|lar|larim|larimiz)?(?: (?:nerede|nerde|nerelerde|ne durumda|ne oldu|ne alemde|geldi mi|gelmis mi|gelecek mi|geliyor mu|yola cikmis mi|yola cikti mi|ne zaman gelecek|ne zaman gelir|var mi|nerede kaldi|nerde kaldi|gelmedi mi))$")
    fun soruMu(m: String) = SORU.matches(Komut.duz(m).replace(Regex("[^a-z ]+"), " ").replace(Regex("\\s+"), " ").trim())
    fun cevap(l: List<Olay>, zaman: (Long) -> String): String = if (l.isEmpty()) "Son günlerde bir kargo bildirimi gelmedi." else l.take(4).joinToString("\n") { "${it.kim}: ${it.durum.yazi} (${zaman(it.an)})." }
}
