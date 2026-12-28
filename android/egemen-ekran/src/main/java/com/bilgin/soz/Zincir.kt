package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * Bir solukta söylenen birkaç iş: «Sana şunu soracağım. Claude'u aç bakalım. Oraya merhaba yaz.» → aç, sonra yaz.
 * Dolgu sözler atılır; her parça telefonun bildiği bir iş olmalıdır. Bilinmeyen parça [Adim.Bilinmez] olarak döner, uydurulmaz.
 */
object Zincir {
    sealed class Adim {
        data class Ac(val ad: String) : Adim()
        /** [yer] boş değilse önce o yazılı kutu aranır. [gonder]: yazdıktan sonra göndermek istenir (hep sorularak). */
        /** [ara]: uygulamanın arama yerine yazılıp aratılır. */
        data class Yaz(val metin: String, val gonder: Boolean = false, val ara: Boolean = false) : Adim()
        data class Yerel(val k: Komut.K) : Adim()
        data class Yap(val i: Is) : Adim()
        /** Uygulamanın herkese açık adresi doğrudan açılır; [soz] açılınca söylenir. */
        data class Adres(val ad: String, val paket: List<String>, val uri: String, val soz: String, /** doluysa açılan sayfadan bu ürünün fiyatları okunur */ val fiyat: String = "") : Adim()
        /** Yapay zekâ uygulamasında model seçme: «yüksek», «hızlı» ya da modelin adı. */
        data class Model(val ne: String) : Adim()
        /** İnternette aranır, sayfalar okunur, uyan cümleler kaynağıyla gösterilir. */
        data class Arastir(val ne: String) : Adim()
        /** Müzik uygulamasında aranıp çalınır; [paket] boşsa kurulu olan kullanılır. */
        data class Cal(val ad: String, val paket: String, val aranan: String) : Adim()
        /** Ekrandaki listenin [n]. öğesi (-1 sonuncu): «ilk videoyu aç». */
        data class Sira(val n: Int, val ne: String) : Adim()
        /** Kişiyle WhatsApp sohbeti açılır, hiçbir şey yazılmaz. */
        data class Sohbet(val kim: String, val arama: Boolean = false) : Adim()
        /** Söylenen kayıt tablonun altına satır olur; geri alınabilir. */
        data class TabloSatir(val ad: String, val kayit: String) : Adim()
        data class TabloAc(val ad: String) : Adim()
        /** Bütün notlardaki yapılmamış işler. */
        object Yapilacak : Adim()
        /** Haber başlıkları; [konu] boşsa günün öne çıkanları. */
        data class Haber(val konu: String) : Adim()
        /** «… nedir», «… kimdir»: Vikipedi'den birkaç cümle. */
        data class Bilgi(val ne: String) : Adim()
        /** Telefonun ayar sayfası açılır; hiçbir şey değiştirilmez. */
        data class Sayfa(val ad: String, val eylem: String) : Adim()
        data class Kamera(val video: Boolean) : Adim()
        data class Bilinmez(val soz: String) : Adim()
    }
    private const val ILK = "dene(?: bakalım)|bak(?: bakalım| şimdi| hele)?|şimdi|peki|tamam|(?:hadi|haydi)(?: bakalım)?|egemen|alo|hey|şey|yani|e+h?|ya|evet|dinle(?: beni)?|merhaba|selam"
    private const val NIYET = "(?:(?:ben |şimdi |senden |sana |bi |bir |bak )*(?:şunu|bunu|bir şey|bi şey|birşey|bişey|şöyle bir şey|bir iş|bir soru|şöyle)?\\s*(?:daha )?(?:soracağım|sorucam|söyleyeceğim|söylicem|diyeceğim|dicem|isteyeceğim|isticem|rica edeceğim|vereceğim|vericem|yaptıracağım|yapmanı istiyorum|yapar mısın|sorayım|söyleyeyim|diyeyim|deneyeceğim|deneyelim))"
    private val ONSOZ = rx("^(?:(?:$ILK)(?:[\\s,.!;:]+)|(?=\\S+\\s*\\S*\\s*\\S*\\s*\\S*\\s*\\S*\\s*\\S*[,.:;])$NIYET\\s*[,.:;]+\\s*)+", true)
    private val SONSOZ = rx("(?:[\\s,.]+(?:tamam mı|olur mu|oldu mu|anladın mı|anlaştık mı|hadi|haydi|hadi bakalım|bakalım|bakayım|lütfen|bir zahmet|sana zahmet|egemen))+[\\s.!?]*$", true)
    /** Baştaki ve sondaki dolgu sözleri atar; geriye söz kalmazsa olduğu gibi bırakır. */
    fun temizle(m00: String): String { val m = Dolgu.at(m00); var s = Gundelik.magazalar(Gundelik.adlar(Soyle.duz(Plan.sade(m.trim())))); s = ONSOZ.replaceFirst(s, "").trim(); s = SONSOZ.replaceFirst(s, "").trim(); return if (s.length < 3) m.trim() else s }

    private const val KIP = "(?:ar mısın|er misin|ır mısın|ir misin|ur musun|ür müsün|r mısın|r misin|abilir misin|ebilir misin|sana|sene|ıver|iver|uver|üver|ın|in|un|ün)?"
    private const val ARA = "(?:[\\s,.;:!?]+(?:bakalım|bakayım|hadi|lütfen|bir|tamam mı|sonra|ondan sonra|ardından|ve|da|de|bir de|şimdi|hemen))*[\\s,.;:!?]*"
    private val GEC = rx("['’]?(?:tan|ten|dan|den)\\s+geç", true)      // «WhatsApp'tan geç kalacağım yaz» uygulamaya geçmek değildir
    private val AC = rx("^(.{2,48}?)\\s+(?:uygulamasını\\s+|uygulamasına\\s+|programını\\s+)?(?:aç$KIP|açıp|gir$KIP|girip|git|gidip|gider misin|geç|geçip)(?=[\\s,.;:!?]|$)$ARA", true)
    private const val ORAYA = "(?:oraya|orada|ordan|oradan|buraya|burada|şuraya|içine|içinde|ona|oradaki|(?:mesaj |yazı |sohbet |arama |yazma )?(?:kutusuna|kutuya|yerine|kısmına|bölümüne|alanına|çubuğuna))"
    private val YAZ = rx("^(?:$ORAYA\\s*[,:]?\\s+)*(?:(?:da|de|şunu|bunu|bir)\\s+)?(.{1,1500}?)\\s*[,.:;]?\\s+(?:diye\\s+)?(?:yaz$KIP|yazıp)(?:$ARA(gönder$KIP|yolla$KIP|(?:gönder|yolla) gitsin|gönder(?:e| tuşuna| düğmesine)? bas$KIP|enter'?a bas$KIP))?[\\s.!?]*$", true)
    private val YAZ_ONCE = rx("^(?:$ORAYA\\s*[,:]?\\s+)*(?:(?:da|de)\\s+)?(?:şunu\\s+|bunu\\s+|bir\\s+)?yaz$KIP\\s*(?::|,|\\.)?\\s*(?:de ki\\s+|ki\\s+)?(.{2,1500}?)[\\s.]*$", true)
    private val ARADA = rx("^(.+?\\s(?:yaz$KIP|yazıp))(?:\\s*[,.;]\\s*|\\s+)(?:(?:sonra|ve|ardından|ondan sonra)\\s+)*(.{3,})$", true)
    private val DEKI = rx("^(?:$ORAYA)\\s+(?:de ki|şöyle de|şunu de|şunu sor|sor)\\s*[:,.]?\\s+(.{2,1500}?)[\\s.]*$", true)
    private val MESAJCI = rx("whats|mesaj|telegram|messenger|sms|signal", true); private val KIME = rx("^(?!bana |sana |ona |oraya |buraya |şuraya )(?:\\S+\\s+){0,2}\\S+['’]?(?:y|n)?[ea]\\s", true); private val NOTLA = rx("^(?:(?:bunu|şunu|bir|bana)\\s+)*(?:not al|not et|nota|notlara|notlarıma|hatırlat)(?=[\\s,.:;]|$)", true)
    private val YERLI = rx("^$ORAYA\\b", true); private val BOL = rx("\\s*[.;!?]+\\s+|\\s*,\\s*(?:sonra\\s+|bir de\\s+|ardından\\s+)?|\\s+(?:ve|sonra|ondan sonra|ardından|bir de)\\s+", true)
    private val DURUM = rx("^(?:şu an |şimdi |bana |benim |bir |hemen |telefonda |telefondan |hadi )+", true)
    private val KENDI = Regex("(?:^| )(?:not al|nota|notlar\\w*|not et|hatirlat\\w*|alarm\\w*|mesaj at\\w*)(?: |$)")

    /** Uygulama adı: sözün sonundaki 1-4 sözcükten yüklü bir uygulamaya uyanı. */
    private fun uygulama(s: String, var_: (String) -> Boolean): String? { val w = DURUM.replace(s, "").split(Regex("[\\s,.;:!?]+")).filter { it.isNotEmpty() }
        for (n in minOf(3, w.size) downTo 1) { val ad = w.takeLast(n).joinToString(" "); for (x in listOf(ad.replace(Regex("['’]\\p{L}{1,4}$"), ""), ad.replace(Regex("(?:y?[ıiuüae])$"), ""), ad).distinct()) if (x.length > 1 && var_(x)) return x }
        return null }

    /** İki ya da daha çok iş varsa (ya da yalnız «oraya … yaz») adımlar; tek işse null, o zaten kendi yolundan yapılır. */
    fun coz(metin: String, simdi: An, uygulamaVar: (String) -> Boolean): List<Adim>? {
        val m = temizle(metin); val l = ArrayList<Adim>(); var k = m
        if (KENDI.containsMatchIn(Komut.duz(m)) && !rx("^.{2,40}\\s+(?:aç|gir)", true).containsMatchIn(m)) return bol(m, simdi)
        if (NOTLA.containsMatchIn(m)) return null; var sade = true
        while (true) { val x = AC.find(k) ?: break; if (GEC.containsMatchIn(x.value)) break; val ad = uygulama(x[1]!!, uygulamaVar) ?: break; if (DURUM.containsMatchIn(x[1]!!)) sade = false; l.add(Adim.Ac(ad)); k = temizle2(k.substring(x.range.last + 1)); if (k.isEmpty()) break }
        if (k.isEmpty()) return if (l.size > 1 || !sade) l else null
        // baştaki söz iş değilse ve arkasında açılacak bir uygulama varsa atlanır («Sana şunu soracağım. Claude'u aç …»)
        if (l.isEmpty()) { val i = Regex("[.!?,;]\\s+").findAll(k).firstOrNull { val s = k.substring(it.range.last + 1); val x = AC.find(s); x != null && x.range.last + 1 < s.length && uygulama(x[1]!!, uygulamaVar) != null }
            if (i != null && tek(k.substring(0, i.range.first), simdi) == null) return coz(k.substring(i.range.last + 1), simdi, uygulamaVar) }
        if (l.isNotEmpty() && MESAJCI.containsMatchIn((l.last() as Adim.Ac).ad) && KIME.containsMatchIn(k)) Isler.coz(k, simdi)?.let { if (it is Is.Mesaj) { l.add(Adim.Yap(it)); return l } }
        if (l.isEmpty()) icindeAra(k, uygulamaVar)?.let { return it }
        // YouTube, Google, harita gibi yerlerde «aç ve … yaz / ara» aramadır; mesaj yazılmaz
        val yer = (l.lastOrNull() as? Adim.Ac)?.let { Komut.aramaYeri(it.ad) }; val y = yaz(k)
        if (yer != null) { val s = if (y != null && !y.gonder) y.metin else ARAT.find(k)?.get(1)?.let { eksiz(it) }; if (s != null && !DEGILSE.containsMatchIn(s) && s.length <= 80) { l.removeAt(l.size - 1); l.add(Adim.Yerel(Komut.Ara(yer, s))); return l } }
        else if (l.isNotEmpty() && l.last() is Adim.Ac && y == null && !SOHBET.containsMatchIn((l.last() as Adim.Ac).ad)) ARAT.find(k)?.let { g -> val s = eksiz(g[1]!!); if (s.length in 2..80 && !DEGILSE.containsMatchIn(s)) { l.add(Adim.Yaz(s, ara = true)); return l } }
        if (y != null && (l.isNotEmpty() || YERLI.containsMatchIn(k))) { l.add(y); return l }
        if (l.isNotEmpty() || YERLI.containsMatchIn(k)) ARADA.find(k)?.let { g -> yaz(g[1]!!)?.let { l.add(it); k = g[2]!! } }
        if (l.isEmpty()) return bol(k, simdi)
        val b = bol(k, simdi); if (b != null) l.addAll(b) else l.add(tek(k, simdi) ?: Adim.Bilinmez(k.trim().trimEnd('.', '!', '?')))
        return l
    }
    private val ARAT = rx("^(?:$ORAYA\\s*[,:]?\\s+)*(.{2,80}?)\\s+(?:diye\\s+)?(?:ara$KIP|arat$KIP|aratır mısın|bul$KIP)[\\s.!?]*$", true)
    private val SOHBET = rx("whats|vats|mesaj|telegram|messenger|sms|signal|cl[ao]u?d|klod|gpt|gemini|copilot|deepseek|perplexity|grok|egemen|depo|kasa|korgun|işbaşı|telefon|rehber", true)
    private val DEGILSE = rx("(?<!\\p{L})(?:yorum\\p{L}*|mesaj\\p{L}*|haber|videoyu|ilk|bana|yaz|aç|gir|ara|sonra)(?!\\p{L})", true)
    private val ICINDE = rx("^(.{2,30}?)['’]?(?:de|da|te|ta|den|dan|ten|tan)\\s+(.{2,100})$", true)
    private fun eksiz(s: String) = s.trim().trim('"', '«', '»', '“', '”', ',').replace(Regex("['’](?:y?[ıiuü]|n[ıiuü])$"), "")
    /** «Trendyol'da powerbank ara»: yüklü uygulama açılır, arama yerine yazılıp aratılır. */
    private fun icindeAra(k: String, var_: (String) -> Boolean): List<Adim>? { val g = ICINDE.find(k) ?: return null; val ad = g[1]!!.trim(); if (ad.contains(' ') && ad.split(' ').size > 2 || SOHBET.containsMatchIn(ad) || Komut.aramaYeri(ad) != null || !var_(ad)) return null; val s = eksiz(ARAT.find(g[2]!!)?.get(1) ?: return null); return if (DEGILSE.containsMatchIn(s)) null else listOf(Adim.Ac(ad), Adim.Yaz(s, ara = true)) }
    private fun temizle2(s: String) = if (s.length < 3) "" else SONSOZ.replaceFirst(s, "").trim()
    private fun yaz(k: String): Adim.Yaz? { DEKI.find(k)?.let { return Adim.Yaz(ic(it[1]!!)) }; YAZ.find(k)?.let { return Adim.Yaz(ic(it[1]!!), it[2] != null) }; YAZ_ONCE.find(k)?.let { val g = rx("^(.+?)[\\s,.]+(?:ve\\s+|sonra\\s+)?(?:gönder$KIP|yolla$KIP)$", true).find(it[1]!!); return Adim.Yaz(ic(g?.get(1) ?: it[1]!!), g != null) }; return null }
    private fun ic(s: String) = ZamanSoz.buyut(s.trim().trim('"', '«', '»', '“', '”', ',', ':').trim())
    private fun tek(s0: String, simdi: An): Adim? { val s = temizle(s0); if (s.isEmpty()) return null; Uygulamada.sira(s)?.let { return it }
        Isler.coz(s, simdi)?.let { if (it !is Is.NeZaman) return Adim.Yap(it) }
        return Komut.coz(s).let { if (it is Komut.Yerel || it is Komut.Ara) Adim.Yerel(it) else null } }
    /** «Feneri aç ve sesi kıs», «geri dön, aşağı in»: her parça tek başına bilinen bir iş olmalı. */
    private fun bol(k: String, simdi: An): List<Adim>? { val p = BOL.split(k).map { it.trim().trimEnd('.', '!', '?') }.filter { it.isNotEmpty() }; if (p.size !in 2..6) return null; return p.map { tek(it, simdi) ?: return null } }
}
