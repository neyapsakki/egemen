package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/** 1.0.42 — Yazı kutusunun yanındaki gönder düğmesini bulur: önce adıyla, adı yoksa yeriyle (kutunun sağında ya da hemen altındaki satırın en sağında). Android'e bağımlı değildir. */
object GonderDugme {
    class D(val yazi: String, val kimlik: String, val sol: Int, val ust: Int, val sag: Int, val alt: Int) { val x get() = (sol + sag) / 2; val y get() = (ust + alt) / 2 }
    private val YAPAY = setOf("com.anthropic.claude", "com.openai.chatgpt", "com.google.android.apps.bard", "com.deepseek.chat", "ai.perplexity.app.android", "com.microsoft.copilot", "ai.x.grok", "ai.mistral.chat", "com.bilgin.egemen.grok")
    /** Karşısında insan olmayan, yapay zekâ sohbet uygulaması mı? Liste kapalıdır; bilinmeyen uygulamada hep sorulur. */
    fun yapayMi(paket: String) = paket in YAPAY
    /** Kullanıcının bastığı yerden öğrenilen: yer, kutunun sağ alt köşesine göre dp olarak saklanır; klavye açılınca kayması önemsizdir. */
    data class K(val paket: String, val kimlik: String, val yazi: String, val dx: Float, val dy: Float)
    /** [emin]: adında «gönder» yazıyor ya da kullanıcıdan öğrenildi. */
    class Sonuc(val i: Int, val emin: Boolean)
    private val AD = Regex("^(?:(?:mesaj|yanit|yorum|soru)\\w* )?(?:gonder|yolla|ilet)(?:mek icin\\b.*|in|iniz)?(?: (?:mesaj|dugme)\\w*)?$|^(?:send|submit)(?: (?:message|prompt|now|button))?$|^(?:kuyruga|siraya) (?:ekle|al)\\w*$|^queue(?: message)?$")
    private val KIM = Regex(trDesen("(?:^|[_/])(?:send|submit|gonder)(?:$|[_-])|send_?(?:button|btn)|btn_?send"), RegexOption.IGNORE_CASE)
    private val DEGIL = Regex("\\b(?:ses|sesli|voice|mikrofon\\w*|mic\\w*|dikte|dictat\\w*|konus\\w*|ekle\\w*|attach\\w*|add|plus|kamera\\w*|camera|foto\\w*|photo\\w*|galeri|gallery|model\\w*|durdur|stop|menu|emoji|cikartma\\w*|sticker\\w*|gif|arama|call|video|kapat|close|temizle|clear|sil|delete|arac\\w*|tools?|dosya\\w*|file\\w*|konum|odeme|satin|geri|back|opus|sonnet|haiku|fable)\\b")
    private fun ad(m: String) = Komut.duz(m).replace(Regex("[^a-z0-9 ]+"), " ").replace(Regex("\\s+"), " ").trim()
    /** [k]: yazı kutusu; [dp]: bir dp kaç piksel; [en]: ekran eni. Bulunamazsa -1. */
    fun bul(l: List<D>, k: D?, dp: Float, en: Int, ogrenilen: K? = null): Sonuc {
        if (ogrenilen != null && k != null) { val x = k.sag + ogrenilen.dx * dp; val y = k.alt + ogrenilen.dy * dp; val i = l.indices.filter { l[it].kimlik == ogrenilen.kimlik && ad(l[it].yazi) == ad(ogrenilen.yazi) }.minByOrNull { Math.hypot((l[it].x - x).toDouble(), (l[it].y - y).toDouble()) }; if (i != null && Math.hypot((l[i].x - x).toDouble(), (l[i].y - y).toDouble()) < 56 * dp) return Sonuc(i, true) }
        fun uzak(d: D) = if (k == null) -d.y.toDouble() else Math.hypot((d.x - k.sag).toDouble(), (d.y - k.alt).toDouble())
        l.indices.filter { l[it].yazi.length <= 40 && AD.containsMatchIn(ad(l[it].yazi)) || KIM.containsMatchIn(l[it].kimlik) }.minByOrNull { uzak(l[it]) }?.let { return Sonuc(it, true) }
        if (k == null) return Sonuc(-1, false)
        val a = l.indices.filter { val d = l[it]; val w = d.sag - d.sol; val h = d.alt - d.ust; w in (22 * dp).toInt()..(110 * dp).toInt() && h in (22 * dp).toInt()..(80 * dp).toInt() && d.x > en * 7 / 10 && d.y > k.ust - 4 * dp && d.y < k.alt + 84 * dp }
        val i = a.maxWithOrNull(compareBy<Int> { l[it].sag / (8 * dp).toInt().coerceAtLeast(1) }.thenBy { l[it].y }) ?: return Sonuc(-1, false)
        return if (l[i].yazi.length > 40 || DEGIL.containsMatchIn(ad(l[i].yazi)) || DEGIL.containsMatchIn(ad(l[i].kimlik.substringAfterLast('/').replace('_', ' ')))) Sonuc(-1, false) else Sonuc(i, false) }
    fun ogren(paket: String, d: D, k: D, dp: Float): K? { val y = ad(d.yazi); if (y.length > 40 || Regex("\\b(?:ode\\w*|satin|siparis|onayla|sil|pay|buy|delete)\\b").containsMatchIn(y)) return null; val dx = (d.x - k.sag) / dp; val dy = (d.y - k.alt) / dp; return if (Math.abs(dy) > 140 || dx < -260 || dx > 160) null else K(paket, d.kimlik, d.yazi, dx, dy) }
}
