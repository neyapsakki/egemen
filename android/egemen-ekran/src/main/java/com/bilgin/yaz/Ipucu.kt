package com.bilgin.yaz

/**
 * Söz ipucu: Egemen'e iş söylenirken beklenen sözler («sayaç kur», «sesi kıs», rehberdeki adlar) tanımada biraz öne çıkarılır; «Alan kur» değil «alarm kur» duyulur.
 * Yalnız iş söylenirken kullanılır; klavye mikrofonunda (serbest yazıda) yoktur. Sonu «*» olan söz ek alabilir: «un sipariş*» → «un siparişini».
 */
class Ipucu(sozler: Collection<String>, adlar: Collection<String> = emptyList(), private val g: Float = AGIRLIK) {
    private class D { val c = HashMap<Char, D>(4); var tam = 0f; var ekli = 0f; var w = 0f }
    private val kok = D()
    /** [adlar]: rehberdeki kişiler ve uygulamalar; çok oldukları için yarım ağırlıkla. */
    init { for (s in sozler) koy(s, g); for (s in adlar) koy(s, g / 2) }
    private fun koy(s0: String, a: Float) { val s = s0.trim().replace("I", "ı").replace("İ", "i").lowercase(java.util.Locale.ROOT).replace("'", "").replace("’", ""); val e = s.endsWith("*"); val m = s.trimEnd('*').trim(); if (m.length < 2) return; var d = kok; for (x in m) { d = d.c.getOrPut(x) { D() }; d.w = maxOf(d.w, a) }; if (e) d.ekli = maxOf(d.ekli, a) else d.tam = maxOf(d.tam, a) }
    /** Yazının tamamının puanı: bitmiş sözler + sondaki, sürmekte olan söz. */
    fun puan(m: String): Float {
        var i = 0; var p = 0f; val n = m.length
        while (i < n) {
            var d: D? = kok; var j = i; var tam = -1; var tw = 0f; var w = 0f
            while (j < n) { d = d!!.c[m[j]]; if (d == null) break; j++; w = d.w; val t = maxOf(d.ekli, if (j == n || m[j] == ' ') d.tam else 0f); if (t > 0f) { tam = j; tw = t } }
            if (d != null && j == n) return p + w * (j - i)
            if (tam > 0) { p += tw * (tam - i); i = tam }
            while (i < n && m[i] != ' ') i++; i++
        }
        return p
    }
    companion object {
        const val AGIRLIK = .8f      // 180 kayıtta: 0 → 133, 0,3 → 147, 0,6 → 154, 1,0 → 160 doğru iş; serbest konuşmada fark yok
        val KOMUT = ("hatırlat|hatırlatır mısın|bana hatırlat|unutturma|hatırlatmalarım neler|hatırlatmaları sil|hatırlatmasını sil|hatırlatmayı sil|hatırlatmayı iptal et|son hatırlatmayı|bütün hatırlatmaları sil|alarm kur|alarmı kapat|alarmları kapat|alarmı sil|beni uyandır|sayaç kur|sayaç başlat|dakikalık sayaç*|saat başı|" +
            "not al|not et|nota yaz|nota ekle|notlarımı göster|diye not al|yaz|diye yaz|mesaj at|mesaj gönder|mesaj yaz|whatsapptan*|whatsapp*|vatsap*|vatsaptan*|yutub*|sms*|ara|sesi kıs|sesini kıs|sesi aç|sesini aç|sesi biraz kıs|sesi biraz aç|sesi yarıya getir|telefonu sessize al|sessize al|sesi yüzde*|feneri aç|feneri kapat|fener*|müziği durdur|müzik çal|sonraki şarkı*|önceki şarkı*|şarkıyı geç|" +
            "saat kaç|bugün günlerden ne|bugün ayın kaçı|kaç gün kaldı|pilim ne kadar|şarjım ne kadar|pilim*|kaç eder|artı|eksi|çarpı|bölü|yüzde|zam yap|indirim*|wi-fiyi*|vay fay*|bluetoothu aç|bluetoothu kapat|bluetooth*|uçak modunu aç|uçak modunu kapat|mobil veriyi*|ekran görüntüsü al|bildirimleri göster|bu sayfayı oku|ekranı oku|telefonu kilitle|düğmesine bas|neler yapabilirsin|" +
            "geri dön|geri git|ana ekrana dön|ana ekran*|aşağı kaydır|yukarı kaydır|aşağı in|yukarı çık|uygulamasını aç|kamerayı aç|ayarları aç|haritaları aç|youtubeu aç|youtube*|instagram*|google*|chrome*|claude*|egemen|" +
            "yarın sabah|yarın akşam|bugün akşam|bu akşam|her sabah|her akşam|her gün|hafta içi*|her saat başı|öbür gün|dakika sonra|saat sonra|yarım saat sonra|pazartesi günü|salı günü|çarşamba günü|perşembe günü|cuma günü|cumartesi günü|pazar günü|buçukta|" +
            "un sipariş*|un çuval*|çuval un*|un geldi*|un gelecek*|un al*|un iste*|un parası*|un fabrikası*|un getir*|un bitti|un kalmadı|maya*|hamur*|fırın*|ekmek*|kasayı*|depoya*|irsaliye*|fatura*|simit*|pide*|poğaça*|müşteri*|sipariş*|annemi ara|babamı ara|kardeşimi ara|eşimi ara|anneme*|babama*|kardeşime*").split("|")
    }
}
