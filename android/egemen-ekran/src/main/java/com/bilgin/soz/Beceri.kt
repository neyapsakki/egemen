package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * 1.0.40 — Ezberlenen iş: kullanıcı bir kez yapar («beni izle»), adımlar saklanır, sonra adıyla istenir.
 * Yer değil düğmenin kimliği ve yazısı saklanır; uygulama güncellenince yeri değişse de bulunur. Şifre hiç kaydedilmez. Android'e bağımlı değildir.
 */
object Beceri {
    enum class Tur { AC, BAS, YAZ, KAYDIR, GERI, SIFRE }
    /** [degisir]: her seferinde sorulan yazı (aranan söz, tutar). */
    data class Adim(val tur: Tur, val paket: String, val kimlik: String = "", val yazi: String = "", val sinif: String = "", val x: Float = -1f, val y: Float = -1f, val metin: String = "", val degisir: Boolean = false)
    data class Is(val ad: String, val adimlar: List<Adim>, val kez: Int = 0, val ms: Long = 0)
    class Oge(val kimlik: String, val yazi: String, val sinif: String, val x: Float, val y: Float, val yazilir: Boolean)

    /** Ekranda bu adımın düğmesi hangisi; emin değilse -1. */
    fun bul(a: Adim, l: List<Oge>): Int { var en = -1; var puan = 0f; var ikinci = 0f
        for ((i, o) in l.withIndex()) { if (a.tur == Tur.YAZ && !o.yazilir) continue; var p = 0f; val ayni = a.yazi.isNotEmpty() && Komut.duz(a.yazi) == Komut.duz(o.yazi)
            if (a.kimlik.isNotEmpty() && a.kimlik == o.kimlik) p += 3f; if (ayni) p += 3f else if (a.yazi.isNotEmpty() && o.yazi.isNotEmpty() && (Komut.duz(o.yazi).startsWith(Komut.duz(a.yazi).take(12)) )) p += 1.5f; if (a.sinif == o.sinif) p += .5f
            if (a.x >= 0) { val u = Math.hypot((a.x - o.x).toDouble(), (a.y - o.y).toDouble()).toFloat(); if (u < .06f) p += 1f else if (u < .2f) p += .5f }
            if (p > puan) { ikinci = puan; puan = p; en = i } else if (p > ikinci) ikinci = p }
        val gerek = if (a.kimlik.isEmpty() && a.yazi.isEmpty()) 1.5f else 3f; return if (puan >= gerek && puan - ikinci >= .5f) en else -1 }

    /** [k]. adımın düğmesi yok ama sonraki adımın adı belli düğmesi ekranda: bu adım bu kez gerekmiyor. Sorulmadan basılmayacak adım atlanmaz. */
    fun atlanir(l: List<Adim>, k: Int, ekran: List<Oge>): Boolean { val s = l.getOrNull(k + 1) ?: return false; return !riskli(l[k]) && s.paket == l[k].paket && (s.kimlik.isNotEmpty() || s.yazi.isNotEmpty()) && bul(l[k], ekran) < 0 && bul(s, ekran) >= 0 }

    /** Ham kayıttan gereksizleri atar: aynı kutuya art arda yazılanların sonuncusu, uygulama açma tekrarları, boş basışlar. */
    fun sadele(h: List<Adim>): List<Adim> { val o = ArrayList<Adim>(); for (a in h) { val s = o.lastOrNull(); when {
            a.tur == Tur.YAZ && s?.tur == Tur.YAZ && s.kimlik == a.kimlik && s.paket == a.paket -> o[o.size - 1] = a.copy(yazi = s.yazi)
            a.tur == Tur.AC && s?.tur == Tur.AC -> o[o.size - 1] = a
            a.tur == Tur.SIFRE && s?.tur == Tur.SIFRE -> {}
            a.tur == Tur.YAZ && a.metin.isBlank() && s?.tur != Tur.YAZ -> {}
            a.tur == Tur.YAZ && s?.tur == Tur.BAS && s.kimlik == a.kimlik && s.paket == a.paket && s.sinif == a.sinif -> o[o.size - 1] = a      // kutuya dokunmak ayrı adım sayılmaz
            a.tur == Tur.KAYDIR && s?.tur == Tur.KAYDIR && o.size >= 6 && o.takeLast(6).all { it.tur == Tur.KAYDIR } -> {}
            a.tur == Tur.BAS && a.kimlik.isEmpty() && a.yazi.isEmpty() && a.x < 0 -> {}
            else -> o.add(a) } }; return o.dropLastWhile { it.tur == Tur.KAYDIR || it.tur == Tur.GERI } }

    private val IZLE = rx("^(?:şimdi |hadi |egemen )?(?:beni izle|izle beni|beni takip et|şunu öğren|sana (?:bir iş|bir şey) öğreteceğim|(?:bir )?iş öğreteceğim|öğretiyorum|adımlarımı (?:kaydet|öğren))(?:\\s*[,:.]?\\s+(?:adı\\s+)?(.{2,40}?))?[\\s.!]*$", true)
    private val BITTI = rx("^(?:tamam |işte )?(?:bitti|bu kadar|öğrettim|kaydet|kaydı bitir|izlemeyi bırak|tamamdır)[\\s.!]*$", true)
    /** «Beni izle, fatura ödeme» → adı («» söylenmediyse); izleme sözü değilse null. */
    fun izle(m: String): String? = IZLE.find(m.trim())?.let { (it[1] ?: "").trim().trim(',', '.', ' ') }
    fun bittiMi(m: String) = BITTI.containsMatchIn(m.trim())
    private fun iz(s: String) = Komut.duz(s).replace(Regex("[^a-z0-9 ]+"), " ").replace(Regex("\\b(?:isini|isi|yap|yapar misin|yapsana|baslat|calistir|hadi|simdi|bana|su|bir|ve)\\b"), " ").replace(Regex("\\s+"), " ").trim()
    /** Söz ezberlenen işlerden birini mi istiyor. Yazılacak yeni söz varsa ikinci parça: «Trendyol araması, powerbank». */
    fun sec(m: String, l: List<Is>): Pair<Is, String>? { val s = m.trim().trimEnd('.', '!', '?'); l.firstOrNull { iz(it.ad).isNotEmpty() && iz(it.ad) == iz(s) }?.let { return it to "" }
        for (x in l.sortedByDescending { it.ad.length }) { if (x.adimlar.none { it.degisir }) continue; val g = Regex("(?iu)^" + Regex.escape(x.ad) + "\\s*(?:yap)?\\s*[,:;]\\s*(.{1,120})$").find(s) ?: continue; return x to g.groupValues[1].trim() }; return null }
    /** Adımın kullanıcıya söylenişi. */
    fun tarif(a: Adim, uygulama: String = ""): String { val y = a.yazi.lines().firstOrNull()?.split(" · ")?.first()?.trim()?.take(40) ?: ""; return when (a.tur) { Tur.AC -> "${uygulama.ifEmpty { "Uygulama" }} aç"; Tur.BAS -> if (y.isEmpty()) "Simgeye bas" else "«$y» düğmesine bas"; Tur.YAZ -> if (a.degisir) "Söylediğinizi yaz" else "«${a.metin.take(40)}» yaz"; Tur.SIFRE -> "Şifreyi siz yazın"; Tur.KAYDIR -> "Kaydır"; Tur.GERI -> "Geri dön" } }
    /** Sorulmadan basılmayacak adım var mı (gönder, öde, sil…). */
    fun riskli(a: Adim) = a.tur == Tur.BAS && RISK.containsMatchIn(Komut.duz(a.yazi).take(80))
    private val RISK = Regex("\\b(?:gonder|yolla|paylas|yayinla|sil\\b|ode\\b|odeme(?:yi|ye)? (?:yap|onayla|gec)|satin al|siparis\\w* (?:ver|onayla|tamamla)|onayla|havale|transfer|send|delete|pay\\b|buy|place order|confirm|abone ol|subscribe|sifirla|iptal et)|^(?:ara|cagri)$")
}
