package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/** Söylenen iş. İnternet gerekmeyenlerin hepsi burada tanınır; tanınmayan söz null döner. */
sealed class Is {
    /** [suphe] boş değilse anlaşılan geri okunup sorulur. */
    data class Kur(val l: List<ZamanSoz.Hatirlatma>, val suphe: String = "") : Is()
    /** Zamanı söylenmemiş hatırlatma: sorulur, cevabı [ham] sözüne eklenir. */
    data class NeZaman(val ham: String, val metin: String) : Is()
    data class Listele(val gun: Int?, val son: Int? = gun) : Is()  // epoch gün aralığı ya da hepsi
    /** Hatırlatmayı başka zamana alma: «dokuzdaki alarmı ona al», «dişçiyi yarım saat ertele». */
    data class Tasi(val aranan: String, val zaman: String) : Is()
    data class Sil(val aranan: String, val hepsi: Boolean = false, val son: Boolean = false) : Is()
    data class Sayac(val sn: Int) : Is()
    data class Not(val metin: String) : Is()
    object NotListe : Is()
    /** Adı söylenen nota ekleme, açma; notlarda arama. */
    data class NotaEkle(val ad: String, val metin: String) : Is()
    data class NotAc(val ad: String) : Is()
    data class NotAra(val aranan: String) : Is()
    object NotYeni : Is()
    /** Notların içinde sorulan bilgi, son not, listeden çıkarma ([ad] boşsa son liste). */
    data class NotSor(val aranan: String) : Is()
    data class NotSon(val oku: Boolean) : Is()
    /** Notu çöpe atar, önce sorar; [ad] boşsa en son not. */ data class NotSil(val ad: String) : Is()
    /** Listede kalanları söyler; [ad] boşsa son liste. */
    data class ListeOku(val ad: String) : Is()
    /** Rehberdeki numarayı söyler. */
    data class Numara(val kim: String) : Is()
    data class ListeAc(val ad: String, val metin: String) : Is()
    data class ListeCikar(val ad: String, val ne: String) : Is()
    /** «Bu ay mazota ne kadar verdim»: [sure] boşsa hepsi, [suz] boşsa her satır. */
    /** «Bu ay en çok neye harcadım» */ data class EnCok(val sure: String) : Is()
    data class TabloTopla(val ad: String, val sure: String, val suz: String) : Is()
    data class Doviz(val miktar: java.math.BigDecimal, val kod: String, val ters: Boolean) : Is()
    /** [gun]: kaç gün sonra; -1 bütün hafta. */
    data class Hava(val yer: String, val gun: Int, val yagis: Boolean) : Is()
    /** 1.0.43: [vakit] 0-5 (imsak…yatsı), -1 bütün gün, -2 sıradaki; [ad] boş değilse böyle söylenir («İftar»). */
    data class EzanKur(val soz: String) : Is()
    data class Namaz(val yer: String, val vakit: Int, val gun: Int, val ad: String) : Is()
    /** Son 24 saatin depremleri; [yakin]: az önceki sarsıntı ya da çevre soruluyor. */
    data class Deprem(val yer: String, val yakin: Boolean) : Is()
    data class Bak(val aranan: String) : Is()
    data class Mesaj(val kime: String, val metin: String, val kesin: Boolean) : Is()
    data class Ses(val yon: Int, val yuzde: Int = -1) : Is()       // -1 kıs, +1 aç, 0 sessiz, 2 yüzdeye getir, 3 sesi geri ver
    data class Fener(val ac: Boolean) : Is()
    data class Medya(val ne: String, val kez: Int = 1) : Is()      // cal, dur, sonraki, onceki, ileri, geri
    data class Cevap(val soz: String) : Is()                       // saat, gün, hesap: hemen söylenir
    object Pil : Is()
    data class AyarSayfasi(val ne: String) : Is()
    data class Ekran(val ne: String) : Is()                        // resim, kilit, bildirim, oku
    data class Bas(val yazi: String) : Is()
    object Yardim : Is()
    /** 1.0.39: internetsiz çeviri; [metin] boşsa seçili ya da ekrandaki yazı. */
    data class Cevir(val dil: String, val metin: String) : Is()
    /** Kâğıdı kamerayla tara. */
    object Tara : Is()
}

object Isler {
    private fun r(s: String) = Regex(s)
    private val NOKTA = r("[.,;:!?…«»\"]+(?=\\s|$)"); private val HITAP = r("^(?:hey |tamam |peki |ya |hadi |lutfen )*egemen[, ]+|^(?:lutfen|hadi bakalim|hadi|peki|tamam)[, ]+(?=\\S+ \\S)"); private val SON_NEZAKET = r("(?: (?:lutfen|bakalim|hadi|tamam mi|olur mu|ya|egemen|acaba|benim|soyler m[iu]s[iu]n|bana soyle))+$")
    fun sade(m: String): String { var s = NOKTA.replace(duz(m), "").replace(r("\\s+"), " ").trim(); s = HITAP.replace(s, ""); return SON_NEZAKET.replace(s, "").trim() }
    private val AYRIK = r("(\\d) (s[iu]|s[iu]n[iu]|n[iu]n|[iu]n|[iu]n[iu]|[iu])(?= |$)")
    private const val KIP = "(?:(?:ar|er|ir|ur|r)?(?: ?m[iu]s[iu]n(?:iz)?)?|sana|iver(?:ir m[iu]s[iu]n)?|in|un)?"

    private val HL = "(?:hatirlatma|hatirlatici|alarm)\\w*"
    private val LISTE = r("^(?:(?:benim |kurulu |kayitli |kalan |butun |tum |siradaki )*)(?:(bugun|yarin|obur gun)\\w* )?(?:icin |kurulu |kac |hangi |ne )*$HL(?: (?:neler|ne|nedir|nelerdir|hangileri|goster\\w*|listele\\w*|soyle\\w*|oku\\w*|say|var mi|ver|var|kacta|ne zaman|bak|kac tane|neydi|kaldi|mi|bana))+$")
    private val LISTE2 = r("^(?:(?:benim )?(bugun|yarin|obur gun) (?:benim )?(?:ne|neler|programim|isim|islerim|ajandam|ne isim)(?: (?:ne|neler|var|yapacagim|yapacaktim|yapmam lazim|yapmam gerekiyor|isim var|vardi|nedir|vardi ya|neydi|mi))+|(bugun|yarin) (?:bir )?(?:isim|programim|toplantim|randevum|alarmim) var mi(?:ydi)?)$")
    private val LISTE3 = r("^(bugun|yarin|obur gun)\\w* (?:kac icin|kacta|ne zaman|hangi saat\\w*|saat kacta) (?:$HL|toplanti\\w*|randevu\\w*|isim|uyaniyorum|kalkiyorum)(?: (?:var|kurulu|kurdum|kurdun|mi|calacak))*$")
    private val GOSTER = r("^(?:bana )?(?:(bugun|yarin)\\w* )?(?:kurdugum |kurulu |butun |tum )?$HL(?:i|u|imi|larimi|lari)? (?:bir |hele )?(?:goster|listele|oku|say|soyle)$KIP$")
    private val SIL = r("^(.*?)\\s*\\b(?:adli |diye |isimli )?((?:hatirlatma|hatirlatici|alarm)\\w*)\\s*(?:hepsini |tamamini )?(?:sil|iptal|kaldir|kapat|temizle|boz|vazgec)\\w*(?: et\\w*| ol\\w*)?$KIP$"); private val SIL2 = r("^(.+?) (?:(?<=[iu] )(?<!\\b(?:iki|yeni|eski|yedi|alti|simdi|hangi|gibi|tarihi|saati|gunu|toplanti|randevu|disci|gezi|servisi) )hatirlatma|(?:artik|bir daha|sakin) hatirlatma|hatirlatmayi birak|hatirlatmaktan vazgec|hatirlatmana (?:gerek|luzum|ihtiyac) (?:yok|kalmadi)(?: artik)?)$")
    private val HEPSI = r("\\b(?:butun|tum|hepsi\\w*|her)\\b"); private val SON = r("^(?:o |su |bu )?(?:en )?son(?: kurdugum| eklenen| ekledigim)?$|^bu$|^su$|^o$|^az once\\w*( kurdugum)?$|^demin\\w*( kurdugum)?$")
    private val SAYAC = r("^(?:(?:bana )?)(?:(\\d+|\\w+(?: \\w+)?) (dakika|saniye|saat|dk|sn)(?:lik|luk|ya|ye|a|e|yi)?(?: icin)? (?:bir )?(?:sayac|kronometre|zamanlayici|geri sayim|sure|timer)\\w*(?: (?:kur|baslat|ac|tut|ayarla|say)$KIP)?|(\\d+|\\w+(?: \\w+)?) (dakika|saniye|saat|dk|sn) (?:sure )?(?:tut|say)$KIP|(?:sayac|kronometre|zamanlayici|geri sayim)\\w* (?:kur|baslat|ac|ayarla) (\\d+|\\w+(?: \\w+)?) (dakika|saniye|saat|dk|sn))$")
    private val NOT_L = r("^(?:(?:bekleyen|telefondaki|kayitli) )?not(?:lar|larim|larimi|lari)(?:i|da)? (?:goster|oku|ac|listele|neler|ne var|soyle|neydi)$KIP$")
    private val NOT1 = rx("^(?:lütfen\\s+)?(?:bana\\s+|şunu\\s+|bunu\\s+)?(?:bir\\s+)?(not\\s+al(?:ır mısın|sana|ıver)?|not\\s+et(?:er misin)?|nota\\s+ekle|notlar(?:ım)?a\\s+(?:ekle|yaz)|notuma\\s+(?:ekle|yaz)|nota\\s+yaz|not\\s+düş|not\\s+yaz|not\\s+olarak\\s+(?:yaz|ekle|kaydet)|not)\\b\\s*[:,.]?\\s*(.+)$", true)
    private val NOT2 = rx("^(.+?)\\s*,?\\s*(?:diye\\s+)?(?:bir\\s+)?(?:not\\s+al(?:ır mısın|sana|ıver)?|not\\s+et(?:er misin)?|not\\s+düş|not\\s+olarak\\s+(?:yaz|ekle|kaydet)|not(?:lar)?(?:ım)?a\\s+(?:ekle|yaz|kaydet)|notuma\\s+(?:ekle|yaz))(?:\\s+lütfen)?[.!]*$", true)
    private val NOT3 = rx("^not(?:um|lar|larım)?a\\s+(.{3,}?)\\s+(?:diye\\s+)?(?:yaz|ekle|kaydet)(?:ar mısın|er misin|sana|ıver)?[.!]*$", true)
    private const val DEFTER = "notuna|notuma|notumuza|listesine|listeme|listemize|defterine|defterime"
    private val EKLE1 = rx("^(?:lütfen\\s+)?((?:\\S+\\s+){0,3}?\\S+)\\s+($DEFTER)\\s+(?:şunu\\s+|şunları\\s+|bir de\\s+|bir\\s+)?(.+?)\\s+(?:diye\\s+|da\\s+|de\\s+)?(?:ekle|yaz|koy|kaydet|at)(?:r mısın|r misin|ar mısın|er misin|sana|sene|ıver|iver|yelim|alım|elim)?[.!?]*$", true)
    private val EKLE2 = rx("^(?:lütfen\\s+)?((?:\\S+\\s+){0,3}?\\S+)\\s+($DEFTER)\\s+(?:şunu\\s+|şunları\\s+)?(?:ekle|yaz|koy|kaydet)(?:sana|sene)?\\s*[:,.]?\\s+(.+)$", true)
    private val NOT_AC = rx("^(?:bana\\s+)?((?:\\S+\\s+){0,3}?\\S+)\\s+(notunu|notumu|listesini|listemi|listemizi)\\s+(?:aç|göster|getir|oku)(?:ar mısın|er misin|ir misin|r musun|sana|sene|ıver|iver)?[.!?]*$", true)
    private val NOT_ARA = r("^not(?:larim|larimiz|lar)(?:da|in icinde|dan)? (.{2,40}?) (?:ara|bul|var mi|geciyor mu)$KIP$"); private val NOT_YENI = r("^(?:yeni (?:bir )?not (?:ac|yaz|olustur|baslat)|yeni not)$KIP$"); private val NOT_L2 = r("^(?:notlarim|notlar|not defterim?|notlarima (?:gir|git|bak)|notlari? (?:ac|goster))$KIP$")
    private val ADSIZ = r("^(?:bu|su|o|son|benim|bunu|sunu|telefon\\w*|hatirlat\\w*|alarm\\w*)$")
    private fun notAdi(a: String, tur: String): String? { val x = a.trim().replace(rx("^(?:benim|şu|bizim|bana)\\s+", true), ""); if (ADSIZ.matches(sade(x)) || rx("\\b(?:aç|al|hatırlat\\S*|yarın|bugün)\\b", true).containsMatchIn(x)) return null; return buyuk(x + if (tur.startsWith("list", true)) " listesi" else "") }
    private val GOSTERME = r("^(?:bunu|sunu|onu|bunlari|sunlari|onlari|bu|su|o|burayi|ekrani|bu ekrani|bu sayfayi|bu yaziyi|bu resmi|buradakileri|az once\\w*.*|son\\w* (?:soyle|dedig|yazdig)\\w*|konus\\w*|sohbet\\w*|cevab\\w*)$")
    private val DEGIL = r("^(?:ban$|san$|on$|bana|sana|ona(?:$|\\s)|bize|size|onlara|biz|siz|word|excel|not|defter|dosya|google|gogil|youtube|yutub|chrome|claude|cloud|telegram|masa|depo|egemen|ekran|bilgisayar|telefon|(?:bu|su|o)(?:n|na|nu|nlar|nlara|nlari)?(?:$|[\\s'’])|bura(?:$|y|d|s)|ora(?:$|y|d|s)|sura(?:$|y|d|s)|liste|tablo|sayfa|kagi|grub|nere|arama|arat|internet|harita|adres|kutu|not)")
    private val MESAJ1 = rx("^(?:(?:whatsapp|sms|mesaj)(?:['’]?(?:tan|ten|dan|den|la|le))?\\s+)?(.{2,40}?)(?:['’][yn]?[ea]|[yn]?[ea])\\s+(?:whatsapp(?:['’]?(?:tan|ten|dan|den))?\\s+)?(?:bir\\s+)?(?:(mesaj|sms|whatsapp mesajı)\\s+)?(?:yaz|at|gönder|yolla)(?:ıver|ar mısın|er misin|sana)?(?:\\s*[:,.]\\s*|\\s+(?:de ki\\s+|ki\\s+)?)(.{2,300})$", true)
    // «Orhan'a söyle ekmek alsın», «Orhan'a geliyorum de»: ad kesmeyle ayrılmış ya da yakın sözü olmalı
    private const val KIME3 = "(?:([^\\s'’]{2,20}(?:\\s[^\\s'’]{2,20})?)['’][yn]?[ea]|(annem|babam|eşim|karım|kocam|hanım|abim|ablam|kardeşim|oğlum|kızım|amcam|dayım|teyzem|halam|yengem|eniştem|patron|usta|ortağım)[yn]?[ea])"
    private val MESAJ3 = rx("^$KIME3\\s+(?:de ki|söyle|söylesene|ilet|bildir|haber ver)(?:\\s+ki)?[\\s,:]+(.{2,300})$", true); /** «Ahmete de ki ekmekler hazır»: kesme işareti yazılmamış */ private val MESAJ5 = rx("^(\\S{2,20}?(?:\\s\\S{2,20}?)?)()[yn]?[ea]\\s+de ki[\\s,:]+(.{2,300})$", true); private val MESAJ4 = rx("^$KIME3\\s+(.{2,300}?)\\s+(?:diye\\s+)?(?:de|söyle|ilet|bildir)[.!]*$", true); private val NUMARA = rx("^(?:$KIME3|(.{2,30}?)(?:['’][yn]?[ıiuü]n|n[ıiuü]n|[ıiuü]n))\\s+(?:telefon\\s+|cep\\s+)?numaras[ıi](?:n[ıi])?(?:\\s+(?:ne|neydi|nedir|kaç|kaçtı|söyle|ver|bul|göster))?[?.!]*$", true)
    private fun kim3(m: MatchResult): String? = (m[1] ?: m[2])?.trim()?.takeIf { !DEGIL.containsMatchIn(duz(it)) && !r("^(?:saat|bugun|yarin|sesi|bana|sana|ona|listeye|nota)").containsMatchIn(duz(it)) }
    /** «at yarın gelemiyorum de» → «Yarın gelemiyorum»; «yaz bakalım nerede kaldın» → «Nerede kaldın» */
    /** «Komşuma kısa bir özür mesajı (yaz)»: gönderilecek söz değil, yazdırılacak metnin tarifidir; sohbet beyni yazar. */
    private fun yazdirma(m: String) = r("(?:^|\\s)(?:kisa|guzel|kibar|nazik|resmi|samimi|bir|ozur|tesekkur|kutlama|tebrik|davet|dogum gunu|bayram|taziye|hatirlatma|sikayet)\\s+(?:\\w+\\s+)?(?:mesaji?|yazisi|metni|metin|maili?|e-posta(?:si)?|cevabi?|mektubu?)$").containsMatchIn(duz(m).trim())
    private fun mesajMetni(x: String) = buyuk(x.trim().replace(rx("^(?:(?:bakalım|bakayım|hadi|şunu|de ki|ki|şöyle)[\\s,:]+)+", true), "").replace(rx("(?<=\\S\\s\\S{2,30}|\\S{5,30})[\\s,]+(?:de|diye|diye yaz|diye söyle|yaz)[.!]*$", true), "").trim())
    private val MESAJ2 = rx("^(?:whatsapp(?:['’]?(?:tan|ten|dan|den))?\\s+)?(\\S{2,20}?(?:\\s\\S{2,20}?){0,2}?)(?:['’][yn]?[ea]|[yn]?[ea])\\s+(?:whatsapp(?:['’]?(?:tan|ten|dan|den))?\\s+)?(.{2,300}?)\\s+(diye\\s+)?(?:bir\\s+)?(?:(mesaj|sms|whatsapp mesajı)\\s+)?(?:yaz|at|gönder|yolla|ilet)(?:ıver|ar mısın|er misin|sana)?[.!]*$", true)
    private val YAZ_GONDER = rx("\\s+(?:yaz|yazıp|yazarak)(?:ıver|sana)?[\\s,]*(?:ve\\s+|sonra\\s+)?(?:gönder|yolla|ilet)(?:er misin|sene|sana|iver)?(?:\\s+gitsin)?[.!]*$", true)      // «Orhan'a merhaba yaz gönder»: yazılacak söz «gönder» değildir
    private val POSTA = r("\\b(?:e ?-?posta|email|e-mail|mail|tweet)\\w*")
    private val YERE_YAZ = r("\\b(?:listeye|listesine|listeme|kenara|yere|masrafa|tabloya)\\b")
    /** «Evde yumurta kalmamış, listeye yaz»: «Evd» adında biri yok; kesmesiz yazılan sözde yer söylenmişse mesaj değildir. */
    private fun kisiMi(m0: String, m: MatchResult): Boolean { val g = m.groups[1]!!; if (m0.getOrNull(g.range.last + 1) !in listOf('\'', '’') && YERE_YAZ.containsMatchIn(duz(m0))) return false; return !DEGIL.containsMatchIn(duz(m0.substring(g.range.first).split(" ").take(g.value.split(" ").size).joinToString(" "))) }
    private val SESSIZ = r("^(?:telefon\\w* |sesi |sesini )?(?:sessiz\\w*(?: (?:al|yap|gec|moda al|mod\\w*(?: ac| gec)?))?$KIP|sustur\\w*|sesi (?:tamamen )?(?:kapat|kes)$KIP|sesini (?:kapat|kes)$KIP)$"); private val SES_GERI = r("^(?:telefon\\w* )?(?:sesli\\w*(?: (?:al|yap|gec|moda al))?|sessiz\\w* (?:cikar|kapat|cik|kaldir)|sesi geri ac)$KIP$")
    private val SES_K = r("^(?:\\S+ )?(?:telefon\\w* |muzi\\w* |video\\w* )?ses\\w* (?:biraz |iyice |daha |cok |azicik )*(?:kis|azalt|dusur|alcalt)\\w*(?: m[iu]s[iu]n)?$|^(?:biraz |daha )*(?:kis|sesini kis|sessiz ol)$"); private val SES_A = r("^(?:\\S+ )?(?:telefon\\w* |muzi\\w* |video\\w* )?ses\\w* (?:biraz |iyice |daha |cok |azicik |sonuna kadar |en )*(?:ac|yukselt|arttir|artir|fazla)\\w*(?: m[iu]s[iu]n)?$|^(?:biraz |daha )*(?:yuksek sesle|sesi ac)$")
    private const val ON = "\\d{1,3}|(?:on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan|yuz|bes)(?: (?:bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz))?"
    /** 1.0.47: «sesi yüzde yirmi azalt» (o kadar) ile «yüzde yirmiye indir» (oraya) ayrıdır. */ private val SES_F = r("^(?:telefon\\w* |muzi\\w* )?(?:ses\\w* )?(?:yuzde |%)($ON)(?:['’]?(y?[ea]))? (azalt|kis|dusur|indir|arttir|artir|yukselt|cogalt)$KIP$")
    private val SAR = r("^(?:videoyu |sarkiyi |muzigi |podcasti |biraz )*(?:(\\d{1,3}|\\w+(?: \\w+)?) (saniye|sn|dakika|dk) )?(?:biraz )?(ileri|geri)(?:ye|ya)?(?: dogru)? (?:sar|al|atla|git)$KIP$"); private val BASA = r("^(?:videoyu |sarkiyi |muzigi )?(?:en )?basa (?:al|sar|dondur)$KIP$|^(?:videoyu |sarkiyi )?bastan (?:baslat|oynat|cal)$KIP$")
    private val SES_Y = r("^(?:telefon\\w* |muzi\\w* )?ses\\w*(?: seviye\\w*| duzey\\w*)? (?:yuzde |%)(\\d{1,3}|(?:on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan|yuz|bes)(?: (?:bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz))?)(?:['’]?\\w{1,3})? ?(?:yap|getir|al|olsun|ayarla)?$KIP$"); private val SES_YARI = r("^(?:telefon\\w* |muzi\\w* )?ses\\w* yari\\w*(?: (?:yap|getir|al|indir|olsun))?$KIP$")
    private val FENER = r("^(?:el |telefonun )?(?:fener\\w*|flas\\w*|isi[gk]\\w*)(?: (?:ac|yak|kapat|sondur)$KIP)?$"); private val KAPA = r("\\b(?:kapa|sondur)")
    private val MUZ_D = r("^(?:muzi\\w*|sarki\\w*|calan\\w*|video\\w*|parca\\w*) (?:durdur|duraklat|kapat|kes|sustur)$KIP$"); private val MUZ_S = r("^(?:sonraki|siradaki|oteki|diger) (?:sarki|parca|muzik|video)\\w*(?: (?:gec|cal|ac)$KIP)?$|^(?:sarki|parca)\\w* (?:gec|degistir|atla)$KIP$"); private val MUZ_O = r("^(?:onceki|bir onceki) (?:sarki|parca|muzik|video)\\w*(?: (?:gec|don|cal|ac)$KIP)?$"); private val MUZ_C = r("^(?:muzi\\w*|sarki\\w*|parca\\w*) (?:cal|baslat|devam et|devam ettir|oynat|ac)$KIP$|^kaldigi yerden (?:cal|devam et)$")
    private val SAAT = r("^(?:su an )?(?:acaba )?saat(?:in)? kac(?: oldu| simdi| su an| soyle| acaba|ti)*(?: soyler misin)?$|^saati (?:soyle|soyler misin)$"); private val GUNSOR = r("^(?:(bugun|yarin|dun|obur gun)\\w* )?(?:ayin kaci|gunlerden (?:ne|hangi gun)|hangi gun\\w*|(?:tarih|gun) (?:ne|kac|nedir)|tarihi soyle|tarih|ne gunu|ayin kaciydi|hangi tarih\\w*)$"); private val KAC_GUN = r("^(.+?)(?:['’]?[yns]?[ea])? (?:daha )?kac gun (?:kaldi|var|kalmis)$"); private val HANGI_GUN = r("^(.+?) (?:hangi gun\\w*|gunlerden ne|ne gunu\\w*)(?: (?:denk )?gel\\w*)?$")
    private val PIL = r("^(?:telefon\\w* )?(?:pil\\w*|sarj\\w*|batarya\\w*) (?:yuzde )?(?:ne kadar|kac|yuzde kac|ne durumda|kaldi mi|durumu ne|bitiyor mu|var mi|nasil)(?: kaldi| kalmis| var)?$|^(?:ne kadar|kac) (?:pilim|sarjim) (?:kaldi|var)$|^yuzde kac (?:pilim|sarjim) (?:kaldi|var)$")
    private val AYARLAR = listOf("wifi" to "wi ?-?fi\\w*|kablosuz\\w*|internet\\w*", "bluetooth" to "blu\\w*|bulutut\\w*", "ucak" to "ucak (?:mod|kip)\\w*", "veri" to "mobil veri\\w*|hucresel\\w*", "konum" to "konum\\w*|gps\\w*", "parlaklik" to "(?:ekran\\w* )?parlakli\\w*|ekran\\w* isi[gk]\\w*|ekran\\w*(?= (?:biraz )?(?:karart|aydinlat|kis))", "hotspot" to "hotspot\\w*|kisisel erisim\\w*|internet paylas\\w*").map { (a, b) -> a to r("^(?:telefon\\w* )?(?:$b)(?:['’ ]?(?:y[iu]|n[iu]|[iu]))?(?: ayar\\w*)? (?:biraz )?(?:ac|kapat|goster|kis|karart|aydinlat|azalt|dusur|arttir|artir|yukselt|baglan)\\w*(?: m[iu]s[iu]n)?$") }
    private val RESIM = r("^(?:bir )?(?:ekran\\w* (?:goruntusu|resmi|fotografi)\\w*|ekrani|ekranin (?:resmini|fotografini|goruntusunu)) (?:al|cek|yakala|kaydet)$KIP$"); private val KILIT = r("^(?:telefonu|ekrani) (?:kilitle|kapat)$KIP$"); private val BILDIRIM = r("^bildirim\\w* (?:ac|goster|bak|oku)$KIP$|^bildirim var mi$"); private val OKU = r("^(?:bana )?(?:(?:bu |su )?(?:ekran|sayfa|yazi|mesaj|haber|metin)\\w*(?: yazan\\w*)?|bunu|sunu|burada yazanlari|burayi) (?:sesli )?(?:oku)$KIP$")
    private val BAS = rx("^(.{1,50}?)['’]?(?:[yn]?[ae])?\\s+(?:düğmesine |tuşuna |butonuna |yazısına |yazana )?(?:bas|tıkla|dokun)(?:ar mısın|sana|ıver|ıp)?[.!]*$", true); private val BAS_DEGIL = r("^(?:bura|ora|sura|bu|su|ona|una|geri|ilk|ikinci|ucuncu|son|en )|\\b(?:ve|sonra)\\b")
    private val YARDIM = r("^(?:sen )?(?:neler|ne|nasil) (?:yapabil\\w*|yapiyorsun|ise yar\\w*)(?: (?:bana )?(?:soyle|anlat))?$|^(?:bana )?ne(?:ler)? (?:diyebilirim|soyleyebilirim|sorabilirim)$|^yardim(?: et)?$|^internetsiz ne\\w* yap\\w*$")
    private val UYANACAK = r("^(?:(yarin|bugun) )?(?:sabah )?(?:ben )?(?:kacta|ne zaman|saat kacta) (?:uyanacagim|kalkacagim|kalkiyorum|uyaniyorum|kalkicam|uyanicam)$|^(?:yarin )?(?:sabah )?(?:alarm\\w* )?(?:kacta|kaca) (?:kurulu|kurdum|kurmustum)$"); private val HATIR = r("hatirlat|alarm|uyandir"); private val ZAMAN_SORUSU = r("^(?:ne|neden|niye|nasil|kim|neyi|hangi)\\b|\\b(?:hatirlatti|hatirlatmisti|hatirlatacakti|hatirlatmadi|hatirlatiyor)\\w*|\\bhatirlat\\w* m[iu]$|hatirla(?:di|mi|yor|r mi)")

    private val BOL = rx("\\s*(?:[,;]\\s*(?:sonra |bir de |ayrıca )?|\\s(?:ve|bir de|bi de|ayrıca) )", true); private val GUNLU = rx("\\b(?:yarın|bugün|öbür gün|pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar)(?: günü| sabah| akşam)?\\b", true); private val DAHASI = rx("\\bher\\b|\\bkadar\\b|\\bhatta\\b|\\byok\\b|\\bdeğil\\b|doğrusu|arası", true)
    /** «Sekizde Ahmet'i aramayı, dokuzda depoyu kapatmayı hatırlat» → iki ayrı hatırlatma. Her parçanın kendi saati ve konusu yoksa null. */
    private fun saatliBol(m: String, simdi: An): List<ZamanSoz.Hatirlatma>? {
        if (DAHASI.containsMatchIn(m)) return null; val p = BOL.split(m).map { it.trim() }.filter { it.isNotEmpty() }; if (p.size !in 2..5) return null; val g = GUNLU.find(p[0])?.value
        return p.map { x -> val y = (if (g != null && !GUNLU.containsMatchIn(x)) "$g " else "") + if (ZamanSoz.HATIRLAT.containsMatchIn(ZamanSoz.kucuk(x))) x else x.trimEnd('.', ' ') + " hatırlat"; val h = ZamanSoz.coz(y, simdi)?.singleOrNull() ?: return null
            if (h.zaman == null || h.metin == "Hatırlatma" || !r("\\d|(?:bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on)(?:d[ae]|t[ae]|e|a|ye| bucuk)").containsMatchIn(duz(x)) || ZamanSoz.supheli(h, y) !in listOf("", ZamanSoz.TAMAMI)) return null; h }
    }
    private val Y_SAAT = rx("(\\b(?:yarın|bugün|öbür gün|sabah|akşam|gece|öğlen|öğleden sonra|saat|(?:pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar)(?: günü|y?[ea])?)\\s+|^)(on bir|on iki|bir|iki|üç|dörd|beş|altı|yedi|sekiz|dokuz|on)(?:y[ea]|[ea])\\b(?!\\s+(?:çeyrek|kadar|böl|\\d|on\\b|yirmi|beş|var|kala))(?=(.*))", true)
    private val Y_VAR = rx("\\d|buçuk|çeyrek|sonra|\\b(?:bir|iki|altı|yedi)de\\b|\\b(?:üç|dört|beş)te\\b|\\b(?:sekiz)de\\b|\\b(?:dokuz|on)da\\b", true); private val Y_KUR = rx("hatırlat|alarm|uyandır|ayarla|kur\\b", true)
    /** «Yarın sekize alarm kur» → «Yarın 8'de alarm kur». «İkiye böl», «ona söyle» gibi sözlere dokunmaz. */
    fun yonelme(m: String): String { if (Y_VAR.containsMatchIn(m) || !Y_KUR.containsMatchIn(m)) return m
        return Y_SAAT.replace(m) { x -> val on = x[1]!!; val s = ZamanSoz.kucuk(x[2]!!); if (on.isBlank() && !rx("^\\s+(?:bir )?(?:alarm|hatırlatma|hatırlatıcı)").containsMatchIn(x[3] ?: "") || s == "on" && on.trim().lowercase() !in listOf("saat", "sabah", "akşam", "gece")) x.value else on + ZamanSoz.SAYI[s.replace("dörd", "dört")] + "'de" } }
    private val DUY_H = r("hatirlatt\\w*$")
    private fun buyuk(s: String) = ZamanSoz.buyut(s.trim().trim('"', '«', '»').trimEnd('.', ',', ':', ' '))
    private fun sayi(s: String): Int? { s.toIntOrNull()?.let { return it }; val t = s.split(" ").map { mapOf("bir" to 1, "iki" to 2, "uc" to 3, "dort" to 4, "bes" to 5, "alti" to 6, "yedi" to 7, "sekiz" to 8, "dokuz" to 9, "on" to 10, "yirmi" to 20, "otuz" to 30, "kirk" to 40, "elli" to 50, "altmis" to 60, "yetmis" to 70, "seksen" to 80, "doksan" to 90, "yuz" to 100)[it] ?: return null }; return t.sum() }
    private fun gunu(g: String?, simdi: An) = when (g) { "bugun" -> simdi.gun; "yarin" -> simdi.gun + 1; "obur gun" -> simdi.gun + 2; "dun" -> simdi.gun - 1; else -> null }
    fun uzunGun(g: Int): String { val (y, a, d) = An.tarih(g); return "$d ${listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık")[a - 1]} $y, ${Tekrar.GUN_AD[Math.floorMod(g + 3, 7)]}" }

    private val GUC = r("^(?:guc|kapatma) (?:menusu(?:nu)?|dugmesi(?:ni)?) (?:ac|goster|getir)$|^telefonu (?:tamamen |komple )kapat$|^telefonu yeniden baslat$")
    private val NOT_SIL = r("^(?:bana |lutfen )*(?:(?:en )?(son) (?:yazdigim |aldigim |eklenen )?|(.{2,40}?) (?:adli |isimli |baslikli )?)(?:not(?:u|umu|unu))(?:mu)? (?:sil|cope at|kaldir)(?:er misin|iver|sene|sana)?$")
    /** «Listeye alarm pili ekle», «alışveriş listesine bir çuval kepek yaz»: içindeki «alarm», «saat», «bir» listeye yazılacak sözdür. */
    private val NOT_ALARM = trR("(?iu)^(?:bana )?not (?:al|et|düş)[ :,]+(?=.*alarm)(?!.*(?:kur|hatırlat|uyandır|çal|sil|kapat)\\p{L}*[.! ]*$)(.{4,200})$")
    private val LISTE_SOZ = trR("(?iu)^(?:bana |lütfen )*(?:(?!(?:bu|şu|son) )(.{2,30}?) )?(?:listeye|listesine) ((?:.{0,40}(?<!\\p{L})(?:alarm|hatırlat|saat|takvim|sayaç|not)\\p{L}*(?!\\p{L}).{0,60})|bir (?:çuval|kilo|koli|paket|kasa|tane|adet|litre|metre|şişe|kutu|torba|düzine) .{2,60}) (?:ekle|yaz|koy)[.! ]*$")
    fun coz(metin00: String, simdi: An): Is? { NOT_ALARM.find(metin00.trim())?.let { return Is.Not(ZamanSoz.buyut(it.groupValues[1].trim())) }; LISTE_SOZ.find(metin00.trim())?.let { g -> val a = g.groupValues[1].trim(); return Is.NotaEkle(if (a.isEmpty()) "" else ZamanSoz.buyut("$a listesi"), g.groupValues[2].trim()) }; NOT_SIL.find(sade(metin00))?.let { g -> val a = g.groupValues[2]; if (g.groupValues[1].isNotEmpty()) return Is.NotSil(""); if (a.isNotEmpty() && !r("^(?:bu|su|o|tum|butun|hepsi|bir|son|her|eski)$").matches(a)) return Is.NotSil(a) }
        val metin = Onceden.saatDuz(metin00, simdi); (Onceden.gunBoyu(metin, simdi) ?: Onceden.cokSaat(metin))?.let { l -> val k = l.map { coz(it, simdi) as? Is.Kur }; if (k.none { it == null }) return Is.Kur(Onceden.yakinla(k.flatMap { it!!.l }, metin, simdi), k.firstOrNull { it!!.suphe.isNotEmpty() }?.suphe ?: "") }; Onceden.haric(metin)?.let { (x, d) -> (coz(x, simdi) as? Is.Kur)?.let { return it.copy(l = it.l.map { h -> Onceden.haricYap(h, d, simdi) }) } }
        val t = TarihYazi.al(metin, simdi); val u = Uyandir.duz(t.metin); val i = TarihYazi.tasi(coz0(u, simdi), t.gun).let { if (it is Is.Kur && Uyandir.alarmMi(u)) it.copy(l = Uyandir.duzelt(it.l, u, simdi)) else it }.let { if (it is Is.Kur) it.copy(l = Onceden.gunduz(Genis.metinler(it.l, u), u, simdi)) else it }; return if (t.gecmis && (i is Is.Kur || i is Is.NeZaman)) Is.Cevap(An.tarih(t.gun!!).let { "Söylediğiniz tarih geçmiş (%02d.%02d.%d). Hatırlatma kurmadım.".format(java.util.Locale.ROOT, it.third, it.second, it.first) }) else i }
    private fun coz0(metin: String, simdi: An): Is? {
        val ham = ZamanSoz.harfle(Gundelik.sadele(metin)); val s = sade(ham); if (s.isEmpty() || s.length > 400) return null
        // gürültüde «hatırlat» sonu «hatırlattı» diye duyulabiliyor: zamanı açıksa sorularak kurulur
        if (DUY_H.containsMatchIn(s) && !r("^(?:ne|neden|niye|nasil|kim|neyi|hangi|dun|gecen)\\b|\\b(?:ne|dun|bana mi)\\b").containsMatchIn(s)) ZamanSoz.coz(rx("hatırlatt\\w*", true).replace(ham, "hatırlat"), simdi)?.let { l -> if (l.all { it.zaman != null && it.metin != "Hatırlatma" }) return Is.Kur(l, "tahmin") }
        val m0 = yonelme(Gundelik.saatDuz(rx("^(?:hey\\s+)?egemen[,.]?\\s+", true).replace(ham, "")))
        if (YARDIM.matches(s)) return Is.Yardim
        com.bilgin.soz.Cevir.coz(rx("^(?:hey\\s+)?egemen[,.]?\\s+", true).replace(metin.trim(), ""))?.let { return Is.Cevir(it.dil, it.metin) }; if (com.bilgin.soz.Cevir.taraMi(s)) return Is.Tara
        if (SAAT.matches(s)) return Is.Cevap("Saat ${simdi.saatYazi}.")
        GUNSOR.find(s)?.let { val g = gunu(it.groupValues[1].ifEmpty { "bugun" }, simdi)!!; return Is.Cevap((if (it.groupValues[1].isEmpty()) "Bugün" else mapOf("bugun" to "Bugün", "yarin" to "Yarın", "dun" to "Dün", "obur gun" to "Öbür gün")[it.groupValues[1]]!!) + " " + uzunGun(g) + ".") }
        if (PIL.matches(s)) return Is.Pil
        // hatırlatmalar
        Onceden.gunSor(m0, simdi)?.let { return it }; Onceden.coz(m0, simdi)?.let { return it }; Gundelik.tasi(m0)?.let { return it }
        UYANACAK.find(s)?.let { return Is.Listele(gunu(it.groupValues[1], simdi)) }
        LISTE.find(s)?.let { if (!s.contains(r("\\b(?:kur|ekle|ayarla|koy|sil|iptal)"))) return Is.Listele(gunu(it.groupValues[1], simdi)) }
        LISTE2.find(s)?.let { return Is.Listele(gunu(it.groupValues[1].ifEmpty { it.groupValues[2] }, simdi)) }
        LISTE3.find(s)?.let { return Is.Listele(gunu(it.groupValues[1], simdi)) }
        GOSTER.find(s)?.let { return Is.Listele(gunu(it.groupValues[1], simdi)) }
        Gundelik.aralik(s, simdi)?.let { return it }; Genis.once(m0, s, simdi)?.let { return it }
        SIL.find(s)?.let { m -> val a = m.groupValues[1].trim().removePrefix("bana ").trim(); val hp = HEPSI.containsMatchIn(s) || a.isEmpty() && r("^(?:hatirlatma|hatirlatici|alarm)l[ae]r").containsMatchIn(m.groupValues[2]); val gn = r("^(?:bana )?(bugun|yarin|bu sabah|sabah|aksam|bu aksam)\\w*\\b").find(a)?.groupValues?.get(1); if (hp && gn != null) return Is.Sil(gn, true); return Is.Sil(if (hp || SON.matches(a)) "" else a.replace(r("\\b(?:kurdugum|kurulu|olan|icin|kurulan)\\b"), " ").trim(), hp, SON.matches(a)) }
        SIL2.find(s)?.let { m -> if (!ZAMAN_SORUSU.containsMatchIn(s) && HATIR.findAll(s).count() == 1) return Is.Sil(m.groupValues[1]) }
        SAYAC.find(s)?.let { m -> val g = m.groupValues; val (a, b) = if (g[1].isNotEmpty()) g[1] to g[2] else if (g[3].isNotEmpty()) g[3] to g[4] else g[5] to g[6]; val n = if (a == "yarim" && b == "saat") 30 * 60 else (sayi(a) ?: return@let) * if (b.startsWith("sa") && b != "saniye") 3600 else if (b == "saniye" || b == "sn") 1 else 60; if (n in 5..86400) return Is.Sayac(n) }
        if (!ZAMAN_SORUSU.containsMatchIn(s)) ZamanSoz.coz(Gundelik.zamanDuz(m0, simdi), simdi)?.let { l0 -> var l = Gundelik.adla(l0); if (l.size == 1 && l[0].zaman == null) return Is.NeZaman(m0, l[0].metin); if (l.size == 1) saatliBol(m0, simdi)?.let { l = it }; return Is.Kur(l, if (l.size > 1) "" else ZamanSoz.supheli(l[0], ZamanSoz.sureSozu(Gundelik.zamanDuz(m0, simdi)))) }
        Namaz.coz(m0, s)?.let { return it }; Deprem.coz(m0, s)?.let { return it }
        // hesap ve tarih
        SayiSoz.bol(s)?.let { return Is.Cevap(it) }
        if (r("^(?:\\d|yarim|bir|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan|yuz|bin).* (?:yarisi|(?:ucte|dortte|beste|onda) (?:bir|iki|uc|dort)\\w*)(?: (?:kac|ne|nedir|lira|tl|eder|yapar|kadar|olur))*$").matches(s)) SayiSoz.gundelik(s)?.let { return Is.Cevap(it) }
        SayiSoz.hesap(AYRIK.replace(s, "$1'$2"))?.let { return Is.Cevap(it) }
        Birim.coz(s)?.let { return Is.Cevap(it) }; Gundelik.doviz(s)?.let { return it }; Gundelik.hava(m0, s, simdi)?.let { return it }
        KAC_GUN.find(s)?.let { m -> (ozelGun(s, simdi.gun) ?: gunBul(m.groupValues[1], simdi))?.let { g -> return Is.Cevap(if (g == simdi.gun) "Bugün." else "${g - simdi.gun} gün kaldı: ${uzunGun(g)}.") } }
        HANGI_GUN.find(s)?.let { m -> gunBul(m.groupValues[1], simdi)?.let { return Is.Cevap(uzunGun(it) + ".") } }
        // not
        if (NOT_L.matches(s) || NOT_L2.matches(s)) return Is.NotListe
        if (NOT_YENI.matches(s)) return Is.NotYeni
        NOT_ARA.find(s)?.let { m -> val h = rx("^not\\S*\\s+(.+?)\\s+(?:ara|bul|var|geçiyor)", true).find(m0)?.get(1) ?: m.groupValues[1]; return Is.NotAra(h) }
        (EKLE2.find(m0)?.takeIf { it[3]!!.trim().split(' ').size > 0 && !rx("\\s(?:ekle|yaz|koy|kaydet)[.!?]*$", true).containsMatchIn(it[3]!!) } ?: EKLE1.find(m0))?.let { m -> notAdi(m[1]!!, m[2]!!)?.let { return Is.NotaEkle(it, m[3]!!.trim().trimEnd('.', '!', '?')) } }
        NOT_AC.find(m0)?.let { m -> notAdi(m[1]!!, m[2]!!)?.let { return Is.NotAc(it) } }
        Gundelik.notlar(m0, s)?.let { return it }; Gundelik.enCok(m0)?.let { return it }; Gundelik.tablo(m0)?.let { return it }
        NOT1.find(m0)?.let { m -> val x = m[2]!!.trim(); if (r("^(?:defteri|al$|et$)").containsMatchIn(duz(x)) || m[1]!!.trim().equals("not", true) && !m0.contains(':')) return@let; if (!GOSTERME.matches(sade(x)) && x.length > 1) return Is.Not(buyuk(x)) }
        NOT2.find(m0)?.let { m -> val x = m[1]!!.trim(); if (!GOSTERME.matches(sade(x)) && x.length > 2) return Is.Not(buyuk(x.replace(rx("^(?:şunu|bunu|bana)\\s+(?=\\S+\\s)|(?<=\\S\\s\\S{2,40})\\s+(?:ve|sonra|ardından)$", true), ""))) }
        NOT3.find(m0)?.let { m -> if (!GOSTERME.matches(sade(m[1]!!))) return Is.Not(buyuk(m[1]!!)) }
        // mesaj
        if (YAZ_GONDER.containsMatchIn(m0)) return coz0(YAZ_GONDER.replace(m0, " yaz"), simdi).let { if (it is Is.Mesaj || it == null) it else null }
        MESAJ1.find(m0)?.let { m -> if (kisiMi(m0, m) && !yazdirma(m[3]!!) && !POSTA.containsMatchIn(s) && m[1]!!.split(" ").size <= 3) return Is.Mesaj(m[1]!!.trim(), mesajMetni(m[3]!!), m[2] != null || r("whatsapp|mesaj|sms").containsMatchIn(s)) }
        NUMARA.find(m0)?.let { m -> (m[3] ?: m[1] ?: m[2])?.let { return Is.Numara(it.trim()) } }
        (MESAJ3.find(m0) ?: MESAJ4.find(m0) ?: MESAJ5.find(m0))?.let { m -> kim3(m)?.let { k -> if (!yazdirma(m[3]!!) && !POSTA.containsMatchIn(s)) return Is.Mesaj(k, mesajMetni(m[3]!!), false) } }
        MESAJ2.find(m0)?.let { m -> if (!yazdirma(m[2]!!) && !r("^(?:bir )?(?:mesaj|sms|whatsapp)$").matches(duz(m[2]!!)) && kisiMi(m0, m) && !POSTA.containsMatchIn(s) && !r("\\b(?:para|havale|eft|dosya|resim|foto\\w*|konum\\w*)\\b").containsMatchIn(s)) return Is.Mesaj(m[1]!!.trim(), buyuk(m[2]!!), m[3] != null || m[4] != null || r("whatsapp|mesaj|sms").containsMatchIn(s)) }
        return telefon(s.replace(Regex("['’]"), ""), m0) ?: Genis.sonra(m0, s) ?: Gundelik.fiilsiz(m0, simdi)
    }
    /** Telefonun kendisi: ses, fener, müzik, ayar sayfaları, ekran. */
    private fun telefon(s: String, m0: String): Is? {
        if (SES_GERI.matches(s)) return Is.Ses(3); if (SESSIZ.matches(s)) return Is.Ses(0)
        SES_F.find(s)?.let { m -> sayi(m.groupValues[1])?.let { if (it in 1..100) return if (m.groupValues[2].isNotEmpty()) Is.Ses(2, it) else Is.Ses(if (r("^(?:az|kis|dus|ind)").containsMatchIn(m.groupValues[3])) -1 else 1, it) } }
        SAR.find(s)?.let { m -> val g = m.groupValues; if (g[1].isEmpty() && !r("\\bsar|^(?:video|sarki|muzi|podcast)").containsMatchIn(s)) return@let; val n = if (g[1].isEmpty()) 10 else (sayi(g[1]) ?: return@let) * (if (g[2].startsWith("d")) 60 else 1); return Is.Medya(if (g[3].startsWith("ileri")) "ileri" else "geri", ((n + 5) / 10).coerceIn(1, 60)) }; if (BASA.matches(s)) return Is.Medya("onceki")
        SES_Y.find(s)?.let { m -> sayi(m.groupValues[1])?.let { if (it in 0..100) return Is.Ses(2, it) } }; if (SES_YARI.matches(s)) return Is.Ses(2, 50)
        if (SES_K.matches(s)) return Is.Ses(-1); if (SES_A.matches(s)) return Is.Ses(1)
        if (FENER.matches(s)) return Is.Fener(!KAPA.containsMatchIn(s))
        if (MUZ_D.matches(s)) return Is.Medya("dur"); if (MUZ_S.matches(s)) return Is.Medya("sonraki"); if (MUZ_O.matches(s)) return Is.Medya("onceki"); if (MUZ_C.matches(s)) return Is.Medya("cal")
        for ((ad, x) in AYARLAR) if (x.matches(s)) return Is.AyarSayfasi(ad)
        if (RESIM.matches(s)) return Is.Ekran("resim"); if (KILIT.matches(s)) return Is.Ekran("kilit"); if (GUC.matches(s)) return Is.Ekran("guc"); if (BILDIRIM.matches(s)) return Is.Ekran("bildirim"); if (OKU.matches(s)) return Is.Ekran("oku")
        BAS.find(m0)?.let { m -> val x = m[1]!!.trim().trim('"', '«', '»', '\'', '’'); if (!BAS_DEGIL.containsMatchIn(duz(x))) return Is.Bas(x) }
        return null
    }
    private val OZEL = mapOf("yilbasi" to (1 to 1), "yeni yil" to (1 to 1), "cumhuriyet bayrami" to (10 to 29), "23 nisan" to (4 to 23), "19 mayis" to (5 to 19), "30 agustos" to (8 to 30), "15 temmuz" to (7 to 15))
    // Diyanet'in yayımladığı 2027 takvimi; sonraki yıl yayımlanınca eklenir, bilinmeyen yıl uydurulmaz
    private val DINI = listOf("mirac kandil" to An.gunNo(2027, 1, 4), "berat kandil" to An.gunNo(2027, 1, 22), "kadir gece" to An.gunNo(2027, 3, 5), "ramazan bayram" to An.gunNo(2027, 3, 9), "seker bayram" to An.gunNo(2027, 3, 9), "kurban bayram" to An.gunNo(2027, 5, 16), "ramazan" to An.gunNo(2027, 2, 8), "bayram" to An.gunNo(2027, 3, 9), "bayram" to An.gunNo(2027, 5, 16)); private val SABIT = listOf("yilbasi|yeni yil" to (1 to 1), "sevgililer" to (2 to 14), "cocuk bayram|ulusal egemenlik" to (4 to 23), "isci bayram|emek" to (5 to 1), "genclik" to (5 to 19), "zafer" to (8 to 30), "cumhuriyet" to (10 to 29))
    /** «bayram», «kurban bayramı», «yılbaşı»: sıradaki tarihi. */
    // «dişçi ne zamandı», «toplantı kaçtaydı», «dişçiyi ne zamana kurmuştum»
    private val NEYDI = r("^(.{2,40}?)(?: (?:hatirlatma\\w*|randevu\\w*|alarm\\w*))? (?:(ne zamandi|ne zamana kur\\w*|ne zaman kur\\w*|(?:saat )?kacta(?:ydi|di)|hangi gundu|ne gundu)|ne zaman|saat kacta|kacta|hangi gun)$")
    /** Kurulu bir hatırlatma mı soruluyor: (aranan sözler, kesin mi). Kesin değilse yalnız uyan hatırlatma varsa cevaplanır, yoksa söz başka yoldan sürer. */
    fun neydi(m: String): Pair<List<String>, Boolean>? { val s = sade(m); val g = NEYDI.find(s) ?: return null; val w = g.groupValues[1].split(" ").filter { it.length > 2 && !r("benim|bizim|bugun\\w*|yarin\\w*|simdi|acaba|egemen|hatirlatma\\w*|randevu\\w*|alarm\\w*").matches(it) }; return if (w.isEmpty() || w.size > 4) null else w to g.groupValues[2].isNotEmpty() }
    /** Aranan sözlerin hepsi hatırlatmanın metninde geçiyor mu; ekler sayılmaz («dişçim» = «Dişçiye git»). */
    fun neydiUyar(w: List<String>, metin: String): Boolean { val d = sade(metin).split(" "); return w.all { a -> d.any { b -> val n = a.commonPrefixWith(b).length; n >= 3 && n >= minOf(a.length, b.length) - 2 && n * 10 > maxOf(a.length, b.length) * 5 } } }
    fun ozelGun(s: String, b: Int): Int? { SABIT.firstOrNull { r("\\b(?:${it.first})").containsMatchIn(s) }?.second?.let { (a, g) -> val y = An.tarih(b).first; return An.gunNo(y, a, g).let { if (it < b) An.gunNo(y + 1, a, g) else it } }; val ad = DINI.firstOrNull { r("\\b" + it.first).containsMatchIn(s) }?.first ?: return null; return DINI.firstOrNull { it.first == ad && it.second >= b }?.second }
    private fun gunBul(s: String, simdi: An): Int? {
        ozelGun(s, simdi.gun)?.let { return it }
        for ((k, v) in OZEL) if (s.startsWith(k)) { val y = An.tarih(simdi.gun).first; return listOf(y, y + 1).map { An.gunNo(it, v.first, v.second) }.first { it >= simdi.gun } }
        val aylar = listOf("ocak", "subat", "mart", "nisan", "mayis", "haziran", "temmuz", "agustos", "eylul", "ekim", "kasim", "aralik")
        val m = r("^(\\d{1,2}|\\w+(?: \\w+)?) (${aylar.joinToString("|")})\\b(?: (\\d{4}))?").find(s) ?: return null; val g = sayi(m.groupValues[1]) ?: return null; val a = aylar.indexOf(m.groupValues[2]) + 1
        if (m.groupValues[3].isNotEmpty()) { val y = m.groupValues[3].toInt(); return if (g in 1..An.ayGun(y, a)) An.gunNo(y, a, g) else null }
        val y = An.tarih(simdi.gun).first; return listOf(y, y + 1).filter { g in 1..An.ayGun(it, a) }.map { An.gunNo(it, a, g) }.firstOrNull { it >= simdi.gun }
    }

    /** Zamanı sorulan hatırlatmaya verilen cevap: «yarın sekizde». */
    fun birlestir(ham: String, cevap0: String, simdi: An): Is? { val cevap = Rahat.vakitCevap(cevap0)
        if (Onceden.mi(ham)) { val c = cevap.trim().trimEnd('.', '!', '?'); for (x in listOf(c, "$c'de", "saat $c")) Onceden.coz("$x $ham", simdi)?.let { if (it !is Is.NeZaman) return it }; return null }
        for (x in listOf(cevap.trim().trimEnd('.', '!', '?') + " " + ham, cevap.trim().trimEnd('.', '!', '?') + "'de " + ham, "saat " + cevap.trim().trimEnd('.', '!', '?') + " " + ham)) { val l = ZamanSoz.coz(Onceden.saatDuz(x, simdi), simdi)?.let { Onceden.gunduz(it, x, simdi) } ?: continue; if (l.all { it.zaman != null }) return Is.Kur(l, if (l.size > 1) "" else ZamanSoz.supheli(l[0], x)) }
        return null
    }
    private val DUY = listOf(rx("\\b(o)n (?=sipariş(?:i|ini|inin|ine|leri|lerini)\\b)", true) to { m: MatchResult -> (if (m[1] == "O") "Un " else "un ") }, rx("\\balan (?=kur\\b)", true) to { _: MatchResult -> "alarm " }, rx("\\bsaya[çc]? çukur\\b", true) to { _: MatchResult -> "sayaç kur" }, rx("\\b(ses(?:i|ini)(?: biraz)?) kız\\b", true) to { m: MatchResult -> m[1] + " kıs" },
        rx("\\b(bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|on bir|on iki|buçuk) ([dt][ae]) (?=.*hatırlat)", true) to { m: MatchResult -> m[1] + m[2] + " " }, rx("\\bgünlerde anne\\b", true) to { _: MatchResult -> "günlerden ne" }, rx("^not ad (?=\\S+ \\S+)", true) to { _: MatchResult -> "Not al, " }, rx("\\bbıçak (?=mod)", true) to { _: MatchResult -> "uçak " })
    /** Yalnız konuşulan sözde: tanımanın sık karıştırdığı birkaç söyleyiş düzeltilir («on siparişini» → «un siparişini»). */
    fun duyus(m: String): String { var s = m; for ((r, f) in DUY) s = r.replace(s, f); return s }
    /** «Üç yirmi gecedeki», «3.20'deki», «üç buçuktaki»: söylenen saat; içindeki «üç» bir hatırlatmanın yazısında aranmaz. */
    private val SAATLE = r("(?<![\\p{L}\\d])(on bir|on iki|bir|iki|[uü][cç]|d[oö]rt|be[sş]|alt[iı]|yedi|sekiz|dokuz|on|\\d{1,2})[ .:](bu[cç]uk|(?:(?:yirmi|otuz|k[iı]rk|elli|on)(?: be[sş])?|be[sş])|[0-5]\\d)(?:['’]?[dt][ae](?:ki)?n?[iı]?)?(?=\\s|$)(?! (?:tane|adet|kilo|kg|lira|tl|çuval|dakika|saat|gün|kişi))")
    /** «Yedi alarmı», «yediye kurduğum», «yarınki altı buçuk»: yalnız saat söylenmiş. */
    private val YALIN_SAAT = r("^(?:(yar[ıi]nki|yar[ıi]n|bug[uü]nk[uü]|bug[uü]n) )?(?:(gece|sabah|akşam|aksam)(?:ki)? )?(?:saat )?(on bir|on iki|bir|iki|üç|dört|dörd|beş|altı|yedi|sekiz|dokuz|on|\\d{1,2})( bu[cç]u[kğg])?(?:['’]?(?:[dt][ae](?:ki)?|y?[ea]))?(?: (?:kurduğum|kurdugum|kurulu|kurulan|olan|için kurduğum))?(?: alarm(?:[ıi]n?|[ıi]m[ıi]?)?)?$")
    /** Söylenen ada / zamana uyan hatırlatmalar: önce sözcükler, «yarınki», «sekizdeki» gibi zamanlar. */
    fun <T> bul(aranan1: String, l: List<T>, metin: (T) -> String, an: (T) -> An, simdi: An): List<T> {
        YALIN_SAAT.find(ZamanSoz.kucuk(aranan1.trim()))?.groupValues?.let { g -> val h = sayi(duz(g[3])) ?: g[3].toIntOrNull(); if (h != null && h < 24) { val dk = h * 60 + (if (g[4].isNotEmpty()) 30 else 0); var y = l.filter { an(it).dk % 720 == dk % 720 }; if (g[1].startsWith("yar", true)) y = y.filter { an(it).gun == simdi.gun + 1 } else if (g[1].startsWith("bug", true)) y = y.filter { an(it).gun == simdi.gun }
            val v = when (duz(g[2])) { "gece" -> y.filter { an(it).dk < 360 || an(it).dk >= 1200 }; "sabah" -> y.filter { an(it).dk in 240..719 }; "aksam" -> y.filter { an(it).dk >= 960 }; else -> y }; if (y.isNotEmpty()) return v } }
        var aranan0 = aranan1; SAATLE.find(aranan1)?.let { g -> val h = sayi(duz(g.groupValues[1])) ?: g.groupValues[1].toIntOrNull(); val d = when (val x = duz(g.groupValues[2])) { "bucuk" -> 30; else -> x.toIntOrNull() ?: x.split(" ").sumOf { w -> when (w) { "yirmi" -> 20; "otuz" -> 30; "kirk" -> 40; "elli" -> 50; "on" -> 10; "bes" -> 5; else -> 0 }.toInt() } }
            if (h != null && h < 24 && d < 60) { val y = l.filter { an(it).dk % 720 == (h * 60 + d) % 720 }; val s = duz(aranan1); val v = if ("gece" in s) y.filter { an(it).dk < 360 || an(it).dk >= 1200 } else if ("sabah" in s) y.filter { an(it).dk in 240..719 } else if ("aksam" in s) y.filter { an(it).dk >= 960 } else y
                if (y.isNotEmpty()) return v.ifEmpty { y }; aranan0 = aranan1.removeRange(g.range).replace(r("(?<!\\p{L})(?:gece|sabah|ak[sş]am|[oö][gğ]len|saat|bug[uü]n|yar[iı]n)\\p{L}{0,4}(?!\\p{L})"), " ").trim(); if (aranan0.isEmpty()) return emptyList() } }
        val kok = { x: String -> duz(x).split(r("[^a-z0-9]+")).filter { it.length > 1 } }; val zs = r("^(?:bugun\\w*|yarin\\w*|sabah\\w*|aksam\\w*|gece\\w*|saat|ki|de|da|teki|deki|her|gun\\w*|icin|kurdugum|kurulu|olan|benim|bana)$"); val aranan = r("(\\w+?)['’]?[dt][ae](?:ki)?(?=\\s|$)").replace(r("(?:saat )?(\\d{1,2}[:.]\\d{2})['’]?\\w*").replace(duz(aranan0), "saat $1")) { m -> sayi(m.groupValues[1])?.let { "saat $it" } ?: m.value }.let { y -> r("\\b(saat|sabah|aksam|gece|yarin|gun) (\\w{2,8}(?: bucuk)?)(?=\\s|$)").replace(y) { m -> val t = m.groupValues[2]; if (t.first().isDigit()) m.value else sayi(t.removeSuffix(" bucuk"))?.let { "${m.groupValues[1]} saat $it" + if (t.endsWith(" bucuk")) ":30" else "" } ?: m.value } }; val a = kok(aranan); val ad = a.filterNot { zs.matches(it) || r("^\\d+$").matches(it) }
        var u = l; if (a.any { it.startsWith("yarin") }) u = u.filter { an(it).gun == simdi.gun + 1 } else if (a.any { it.startsWith("bugun") }) u = u.filter { an(it).gun == simdi.gun }
        if (a.any { it.startsWith("sabah") }) u = u.filter { an(it).dk in 240..719 } else if (a.any { it.startsWith("aksam") }) u = u.filter { an(it).dk >= 960 }
        val saatli = r("(?:^| )(\\d{1,2})(?:[:.](\\d{2}))?").find(aranan); val saatSozu = r("\\b(?:saat|sabah|aksam)|(?:d[ae]|t[ae])ki\\b").containsMatchIn(duz(aranan))
        if (saatli != null && saatSozu) { val s = saatli.groupValues[1].toInt(); val d = saatli.groupValues[2].toIntOrNull() ?: 0; val y = u.filter { an(it).dk % 720 == (s * 60 + d) % 720 }; if (y.isNotEmpty()) return y }
        val g = ad.filterNot { r("d[ae]ki$|t[ae]ki$").containsMatchIn(it) && saatSozu }; if (g.isEmpty()) return if (saatli == null && a.any { r("^(?:yarin|bugun|sabah|aksam)").containsMatchIn(it) }) u else emptyList()
        fun uyar(x: String, y: String): Boolean { var n = 0; while (n < x.length && n < y.length && x[n] == y[n]) n++; return n == minOf(x.length, y.length) && n >= 2 || n >= maxOf(3, minOf(x.length, y.length) - 2) }
        return u.map { it to g.count { w -> kok(metin(it)).any { uyar(w, it) } } }.let { p -> val en = p.maxOfOrNull { it.second } ?: 0; if (en == 0 || en * 2 < g.size) emptyList() else p.filter { it.second == en }.map { it.first } }
    }
    /** «12:40» → «12:40'ta» */
    fun saatEki(s: String): String { val d = s.takeLast(2).toInt(); val n = if (d == 0) s.take(2).toInt() else d; val son = if (n % 10 != 0) n % 10 else n; return s + when (son) { 3, 4, 5 -> "'te"; 1, 2, 7, 8 -> "'de"; 6, 9, 10, 30 -> "'da"; 40 -> "'ta"; 20, 50, 0 -> if (son == 0) "'da" else "'de"; else -> "'de" } }
    private val EVET = r("^(?:evet|olur|tamam|dogru|aynen|yap|kur|sil|he|hee|hi hi|tabii?|onayliyorum|oyle|ara|gonder)(?: .{0,18})?$"); private val HAYIR = r("^(?:hayir|yok|vazgec|istemiyorum|dur|iptal|olmaz|yanlis|bosver|kalsin|yapma|silme|kurma|gerek yok).*")
    /** true evet, false hayır, null başka bir söz. */
    fun onay(m: String): Boolean? { val s = sade(m); return if (HAYIR.matches(s)) false else if (EVET.matches(s) && s.split(" ").size <= 4) true else null }
}
