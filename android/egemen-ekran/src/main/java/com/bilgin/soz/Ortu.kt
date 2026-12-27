package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** 1.0.39 — Uygulama açılınca öne gelen reklam, «bildirimleri aç» gibi sayfayı kapatan düğmeyi bulur. İzin vermez, kabul etmez, satın almaz; emin değilse null. */
object Ortu {
    class D(val yazi: String, val kimlik: String, val sol: Int, val ust: Int, val sag: Int, val alt: Int)
    private val KAPAT = Regex("^(?:x|[✕✖×╳❌]|kapat(?: dugmesi| butonu|in)?|reklami kapat|pencereyi kapat|close(?: ad| button| dialog)?|dismiss|(?:belki )?daha sonra(?: hatirlat)?|(?:belki )?sonra|simdi degil|hayir,? tesekkurler|tesekkurler,? istemiyorum|atla|gec|istemiyorum|ilgilenmiyorum|vazgec|not now|skip|no,? thanks|maybe later)$")
    private val KIMLIK = Regex(trDesen("(?:^|[/_])(?:\\w*(?:close|dismiss|kapat|skip)\\w*)$"), RegexOption.IGNORE_CASE)
    /** [l]: ekrandaki dokunulabilen yerler. [en], [boy]: ekran ölçüsü. Dönen: sırası ya da -1. */
    fun bul(l: List<D>, en: Int, boy: Int): Int {
        val i = l.indexOfFirst { KAPAT.matches(Komut.duz(it.yazi).trim().trimEnd('.', '!', '>').trim()) || it.yazi.trim() in listOf("✕", "✖", "×", "╳", "❌", "X") }; if (i >= 0) return i
        fun kucuk(d: D) = d.sag - d.sol in 1..en / 5 && d.alt - d.ust in 1..en / 5
        l.indexOfFirst { it.yazi.isBlank() && KIMLIK.containsMatchIn(it.kimlik) && kucuk(it) }.let { if (it >= 0) return it }
        // adı olmayan ✕: ekranda çok az düğme varken üst köşede duran küçük yer
        if (l.size > 6) return -1; val kose = l.withIndex().filter { (_, d) -> d.yazi.isBlank() && kucuk(d) && d.alt < boy / 3 && d.sol > en * 3 / 4 }; return kose.singleOrNull()?.index ?: -1 }
    /** Kapatacak düğme tanınmadı ama ekran az düğmeli bir ara sayfaya benziyor: geri tuşu denenebilir. */
    fun araSayfa(l: List<D>) = l.size in 1..8
}
