package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut

/**
 * 1.0.40 — Kullanıcı susunca söz bitti mi, düşünüyor mu? O ana kadar yazılan söze bakılır: «Trendyol'da», «yarın sabah saat» yarımdır, beklenir; «yarın yedide uyandır» tamdır, hemen yapılır.
 * 128 gündelik sözde ölçüldü: yarıda kesilmiş 451 parçanın yarıdan çoğunda beklemeyi seçti; hazır ses modeli (Smart Turn) aynı işte dörtte birini yakalayabildi. Android'e bağımlı değildir.
 */
object SozSonu {
    enum class Hal { TAM, BELIRSIZ, YARIM }
    private val ONCE = Regex("(?:^|\\s)(?:bir de|bide|not al|not et|de ki|diye not al|olarak not al)$")
    private val FIIL = Regex("(?:^|\\s)(?:ac|kapat|ara|yaz|kur|sil|ekle|cal|sor|soyle|goster|hatirlat|uyandir|unutturma|unutma|gonder|at|al|bul|bak|oku|git|cevir|baslat|durdur|dur|kis|yukselt|azalt|artir|iptal et|kaydet|cikar|listele|topla|hesapla|getir|calistir|koy|ver|temizle|paylas|yolla|kaldir|indir|yukle|atla|bitir|sustur|ozetle|sirala|isaretle|degistir|ertele|kilitle|tamam|evet|hayir|vazgec|tesekkurler|tesekkur ederim|sagol|merhaba|selam)$")
    private val YARIM = Regex("(?:^|\\s)(?:ve|ama|fakat|cunku|icin|ile|ki|bir|bi|bu|su|o|her|sey|yani|hani|iste|saat|diye|gibi|kadar|sonra|once|yarin|bugun|dun|aksam|sabah|ogle|oglen|ogleden|gece|beni|bana|sana|en|cok|daha|ya|veya|hem|eger|belki|acaba|sen|ben|bizim|benim|senin|onun|onu|bunu|sunu|ona|buna|suna|lutfen|egemen|hadi|hafta|haftaya|gun|gunu|ayin|dakika|dk|pazartesi|sali|carsamba|persembe|cuma|cumartesi|pazar|yeni|son|butun|tum|hakkinda|ilgili|simdi|bakalim simdi)$")
    private val SAYI = Regex("(?:^|\\s)(?:\\d[\\d.:,]*|iki|uc|dort|bes|alti|yedi|sekiz|dokuz|on|yirmi|otuz|kirk|elli|altmis|yetmis|seksen|doksan|yuz|bin|bucuk|yarim|ceyrek)$")
    private val TAM_EK = Regex("(?:sana|sene|iver|uver|r misin|r musun|rsin|alim|elim|[a-z]{3}(?:di|du|ti)|[a-z]{2}(?:dim|dum|tim|tum|dik|duk|tik|tuk)|yor|yorum|yorsun|yoruz|yorlar|cak|cek|cam|cem|cagim|cegim|cagiz|cegiz|gidicem|mis|mus|miyim|meliyim|maliyim|lazim|gerek|gerekiyor|\\svar|\\syok|misin|musun|yim|yum|degil|olur|olsun|gelsin|nedir|\\skimdir|nasil|nerede|nerde|neler|\\sneden|niye|istiyorum|isterim|\\smi|\\smu|kalmis|bitti)$")
    private val HAL = Regex("(?:'\\w{1,6}|\\w{2,}(?:dan|den|tan|ten|nin|nun|yi|yu|ya|ye|na|ne|da|de|ta|te|la|le|ip|up|arak|erek|ken|inca|unca|sini|sina|sine|ini|unu|ina|ine|una))$")
    fun bak(m: String): Hal { if (m.trimEnd().endsWith("?")) return Hal.TAM; val s = Komut.duz(m).trim().trimEnd('.', '!', '…', ',').trim(); if (s.isEmpty()) return Hal.BELIRSIZ
        if (ONCE.containsMatchIn(s)) return Hal.YARIM; if (FIIL.containsMatchIn(s)) return Hal.TAM; if (YARIM.containsMatchIn(s) || SAYI.containsMatchIn(s)) return Hal.YARIM; if (TAM_EK.containsMatchIn(s)) return Hal.TAM; return if (HAL.containsMatchIn(s)) Hal.YARIM else Hal.BELIRSIZ }
    private val KESIN = Regex("(?:^|\\s)(?:gonder|yolla|evet|hayir|vazgec|iptal et)$")      // bunların arkası gelmez
    /** Sustuktan sonra beklenecek süre (ms). [ara]: olağan bekleme. */
    fun sus(m: String, ara: Int): Int = when (bak(m)) { Hal.TAM -> minOf(ara, if (KESIN.containsMatchIn(Komut.duz(m).trim().trimEnd('.', '!', '…', ',').trim())) 500 else 800); Hal.BELIRSIZ -> maxOf(ara, 1300); Hal.YARIM -> maxOf(ara, 2300) }
}
