package com.bilgin.soz

import com.bilgin.egemen.ekran.Komut.duz

/** 1.0.43 — «Claude'u aç, merhaba yaz, gönder»: yazılacak söz herkesin kullandığı birkaç sözcükse telefonun duyduğu yeterlidir, bilgisayara bir daha okutulmaz. Android'e bağımlı değildir. */
object Yaygin {
    private val SOZ = ("merhaba merhabalar selam selamlar gunaydin iyi aksamlar geceler gunler nasilsin nasilsiniz naber ne haber tesekkur tesekkurler ederim ederiz sagol sagolun tamam olur evet hayir peki geliyorum gelirim yoldayim geldim ciktim " +
        "musait misin musaitim degilim birazdan simdi sonra bugun yarin seni sizi ararim ariyorum arar misin beni bekle bekliyorum gelme gel neredesin nerdesin evdeyim isteyim bir dakika rica kolay gelsin hayirli olsun gecmis bayraminiz kutlu dogum gunun test deneme").split(' ').toSet()
    fun belli(z: List<Zincir.Adim>?): Boolean { z ?: return false; if (z.any { it !is Zincir.Adim.Ac && it !is Zincir.Adim.Yaz }) return false; val y = z.filterIsInstance<Zincir.Adim.Yaz>(); return y.isNotEmpty() && y.all { x -> val w = duz(x.metin).split(Regex("[^a-z0-9]+")).filter { it.isNotEmpty() }; w.size in 1..5 && w.all { it in SOZ } } }
}
