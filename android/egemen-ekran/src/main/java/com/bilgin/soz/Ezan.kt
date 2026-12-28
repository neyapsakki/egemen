package com.bilgin.soz

/**
 * 1.0.54 — «Akşam ezanında haber ver», «ikindiye yarım saat kala hatırlat», «sahura uyandır»: vaktin o günkü saati telefonda hesaplanır, söz saatle söylenmiş gibi sürer.
 * Şehir bir kez sorulur. Vakit her gün değiştiği için «her gün» denirse yalnız sıradaki kurulur ve bu söylenir. Android'e bağımlı değildir.
 */
object Ezan {
    private fun r(s: String) = Regex(s, setOf(RegexOption.IGNORE_CASE))
    private const val EN = "ezan|namaz|vakt|vakit"
    private const val AD = "sabah (?:ezan|namaz)\\p{L}*|(?:öğle|öğlen) (?:$EN)\\p{L}*|cuma (?:ezan|namaz)\\p{L}*|ikindi (?:$EN)\\p{L}*|akşam (?:ezan|namaz)\\p{L}*|yatsı (?:$EN)\\p{L}*|teravih namaz\\p{L}*|teravih\\p{L}*|ikindi\\p{L}*|yatsı\\p{L}*|iftar (?:$EN)\\p{L}*|iftar\\p{L}*|sahur (?:$EN)\\p{L}*|sahur\\p{L}*|imsa[kğ]\\p{L}*"
    private const val SAYI = "(?:on|yirmi|otuz|kırk|elli)(?: (?:bir|iki|üç|dört|beş))?|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|\\d{1,3}"
    private const val SURE = "((?:(?:$SAYI) (?:dakika|dk)|yarım saat|çeyrek saat|(?:bir|iki|1|2) saat|bir buçuk saat))"
    private val BUL = r("(?<!\\p{L})($AD)(?:['’]?\\p{L}{1,4})?(?: (?:okununca|girince|okunduğunda|okunurken|girmeden|okunmadan|gelince|olunca))?(?: (?:tam )?(?:$SURE )?(?:(önce|evvel|kala|var)(?:sinde|den|ken)?|(sonra)(?:sında)?)(?!\\p{L}))?(?: (?:tam )?(?:saatinde|vaktinde|vakti))?")
    private val ISTEK = r("(?<!\\p{L})(?:hatırlat|haber ver|uyandır|kaldır|uyar|söyle|dürt|alarm|unutturma|çağır)"); private val SORU = r("(?<!\\p{L})(?:kaçta|ne zaman|ne kadar|kaç)(?!\\p{L})"); private val HER = r("(?<!\\p{L})her (?:gün|akşam|sabah|gece|öğlen|cuma)?\\s*")
    private val GUN = r("(?<!\\p{L})(bugün|yarın|öbür gün|bu akşam|bu sabah|yarın akşam|yarın sabah|bu gece)(?!\\p{L})\\s*"); private val HAFTA = r("(?<!\\p{L})(?:pazartesi|salı|çarşamba|perşembe|cumartesi|pazar|cuma)(?: günü)?(?!\\p{L})(?! (?:ezan|namaz))|\\d|ocak|şubat|haftaya|ayın")
    private val BOS = r("^(?:[\\s,.!?]|bana|beni|bizi|bir|tam|lütfen|de|da|diye|hatırlat\\p{L}*|haber ver\\p{L}*|uyar\\p{L}*|söyle\\p{L}*|dürt\\p{L}*|kur\\p{L}*|mısın|misin)*$")
    private val SOYLE = r("(?<!\\p{L})(?:bana |beni )?(?:haber ver|uyar|söyle|dürt|unutturma|çağır)(?:sana|ıver|iver|ir misin|er misin|ar mısın)?(?: (?:bana|beni))?(?!\\p{L})")
    /** [soz]: saatli söz; [bir]: «her gün» denmişti, yalnız sıradaki kuruldu. */
    data class Sonuc(val soz: String, val bir: Boolean)

    /** Söz bir vakte göre hatırlatma istiyor mu? */
    fun mi(m: String): Boolean { val s = ZamanSoz.kucuk(m); if (s.length > 160 || !ISTEK.containsMatchIn(s) || SORU.containsMatchIn(s)) return false; val g = BUL.find(s) ?: return false; val k = s.replaceRange(g.range, " "); return !HAFTA.containsMatchIn(k) && !Regex("not (?:al|et)|listeye|mesaj|yaz(?!ı)").containsMatchIn(k) && gecerli(g) }
    private fun gecerli(g: MatchResult): Boolean { val v = g.value; return g.groupValues[3].isNotEmpty() || g.groupValues[4].isNotEmpty() || Regex("(?:[dt][ae]|y[ae]|n[ae]|[ae]|(?:namaz|ezan|imsağ)ını|okununca|girince|okunduğunda|okunurken|gelince|olunca|vakti|saatinde|okunmadan|girmeden)$").containsMatchIn(v) }
    private fun dk(x: String): Int = when { x.startsWith("yarım") -> 30; x.startsWith("çeyrek") -> 15; x.startsWith("bir buçuk") -> 90; else -> { val n = x.substringBeforeLast(' '); (n.toIntOrNull() ?: TarihSoz.sayi(n) ?: 0) * (if (x.endsWith("saat")) 60 else 1) } }
    private fun vakit(a: String) = when { a.startsWith("sahur") || a.startsWith("imsa") || a.startsWith("sabah") -> 0; a.startsWith("öğle") || a.startsWith("cuma") -> 2; a.startsWith("ikindi") -> 3; a.startsWith("akşam") || a.startsWith("iftar") -> 4; else -> 5 }
    private fun ad(a: String, once: Boolean) = when { a.startsWith("sahur") -> "sahur vakti"; a.startsWith("imsa") -> "imsak"; a.startsWith("iftar") -> if (once) "iftara az kaldı" else "iftar vakti"; a.startsWith("teravih") -> if (once) "teravihe az kaldı" else "teravih"; "namaz" in a -> if (once) "namaza az kaldı" else "namaz vakti"; else -> if (once) "ezana az kaldı" else "ezan okunuyor" }

    fun coz(m: String, simdi: An, en: Double, boy: Double): Sonuc? { if (!mi(m) || !Namaz.turkiyeMi(en, boy)) return null; val s = m.trim(); val g = BUL.find(s) ?: return null; val a = ZamanSoz.kucuk(g.groupValues[1]); val once = g.groupValues[3].isNotEmpty() || Regex("(?:okunmadan|girmeden)").containsMatchIn(g.value); val sonra = g.groupValues[4].isNotEmpty()
        val uyan = r("uyandır|kaldır|alarm").containsMatchIn(s); val n = ZamanSoz.kucuk(g.groupValues[2]).let { if (it.isNotEmpty()) dk(it) else if (once || sonra) 15 else 0 }; val kay = (if (once) -n else n) - (if (a.startsWith("sahur") && !once && !sonra) (if (uyan) 60 else 45) else if (a.startsWith("sahur")) 45 else 0)
        var kalan = s.replaceRange(g.range, " \u0001 "); val her = HER.containsMatchIn(kalan); kalan = HER.replace(kalan, ""); val gs = GUN.find(kalan)?.groupValues?.get(1)?.let { ZamanSoz.kucuk(it) }; kalan = GUN.replace(kalan, "")
        val ofs = when { gs == null -> -1; gs.startsWith("yarın") -> 1; gs.startsWith("öbür") -> 2; else -> 0 }; fun an(k: Int) = An(simdi.gun + k, 0).arti(Namaz.vakitler(simdi.gun + k, en, boy)[vakit(a)] + kay)
        val z = if (ofs > 0) an(ofs) else if (a.startsWith("cuma")) (0..7).firstNotNullOfOrNull { k -> if (Math.floorMod(simdi.hafta + k, 7) == 4) an(k).takeIf { it > simdi } else null } ?: return null else listOf(an(0), an(1)).firstOrNull { it > simdi } ?: return null
        val sa = (when (z.gun - simdi.gun) { 0 -> "bugün"; 1 -> "yarın"; else -> Isler.uzunGun(z.gun).substringBefore(',') }) + " saat " + z.saatYazi + "'" + Isler.saatEki(z.saatYazi).substringAfter("'")
        kalan = SOYLE.replace(kalan, "hatırlat"); val gov = kalan.replace("\u0001", " ").replace(Regex("\\s+"), " ").trim(); val bos = BOS.matches(gov); val c = if (uyan) kalan.replace("\u0001", sa) else if (bos) "$sa ${ad(a, once)} diye hatırlat" else kalan.replace("\u0001", sa)
        return Sonuc(ZamanSoz.buyut(c.replace(Regex("\\s+"), " ").replace(" ,", ",").trim()), her) }
}
