import com.bilgin.soz.*
import org.junit.Test
/** 1.0.50: günün dört ayrı saatinde iki binden çok hatırlatma sözü; hepsi doğru saate kurulmalı. */
class ZamanSozuTest {
  val H = listOf("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "on", "on bir", "on iki"); val HD = listOf("", "birde", "ikide", "üçte", "dörtte", "beşte", "altıda", "yedide", "sekizde", "dokuzda", "onda", "on birde", "on ikide"); val HI = listOf("", "biri", "ikiyi", "üçü", "dördü", "beşi", "altıyı", "yediyi", "sekizi", "dokuzu", "onu", "on biri", "on ikiyi"); val HE = listOf("", "bire", "ikiye", "üçe", "dörde", "beşe", "altıya", "yediye", "sekize", "dokuza", "ona", "on bire", "on ikiye")
  val M = mapOf(5 to "beş", 10 to "on", 15 to "çeyrek", 20 to "yirmi", 25 to "yirmi beş"); val AY = listOf("Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"); val GUN = listOf("pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi", "pazar")
  @Test fun f() { val say = LinkedHashMap<String, IntArray>(); val hata = HashMap<String, MutableList<String>>()
    fun dene(k: String, m: String, s: An, bek: An, alarm: Boolean) { val i = Isler.coz(Zincir.temizle(m), s) as? Is.Kur; val x = say.getOrPut(k) { IntArray(2) }; val z = i?.l?.singleOrNull(); if (z?.zaman == bek && z.alarm == alarm) x[0]++ else { x[1]++; if (x[1] <= 4) hata.getOrPut(k) { ArrayList() }.add("[$s] $m → ${i?.l?.map { it.zaman.toString() + " " + it.metin }} (doğrusu $bek)") } }
    val g0 = An.gunNo(2026, 12, 28)
    for (simdi in listOf(An(g0, 5 * 60 + 3), An(g0, 10 * 60 + 41), An(g0, 16 * 60 + 17), An(g0, 22 * 60 + 52))) for ((son, al) in listOf("ilacı hatırlat" to false, "alarm kur" to true, "beni uyandır" to true)) {
      for (h in 5..11) { dene("yarın sabah saat", "Yarın sabah ${HD[h]} $son", simdi, An(g0 + 1, h * 60), al); dene("yarın sabah buçuk", "Yarın sabah ${H[h]} buçukta $son", simdi, An(g0 + 1, h * 60 + 30), al)
        for ((d, w) in M) { dene("geçe", "Yarın sabah ${HI[h]} $w geçe $son", simdi, An(g0 + 1, h * 60 + d), al); dene("kala", "Yarın sabah ${HE[h]} $w kala $son", simdi, An(g0 + 1, h * 60 - d), al) } }
      for (h in 6..11) { val d = (h + 12) * 60; dene("akşam", "Akşam ${HD[h]} $son", simdi, An(if (d > simdi.dk) g0 else g0 + 1, d), al); dene("yarın akşam", "Yarın akşam ${H[h]} buçukta $son", simdi, An(g0 + 1, d + 30), al) }
      for (h in 1..5) dene("yarın öğleden sonra", "Yarın öğleden sonra ${HD[h]} $son", simdi, An(g0 + 1, (h + 12) * 60), al)
      for (h in 13..23) dene("24 saat", "Yarın saat $h:30'da $son", simdi, An(g0 + 1, h * 60 + 30), al)
      for (n in listOf(1, 2, 3, 4, 5, 6, 8, 10)) { dene("saat sonra", "${H[n]} saat sonra $son", simdi, simdi.arti(n * 60), al); dene("buçuk saat sonra", "${H[n]} buçuk saat sonra $son", simdi, simdi.arti(n * 60 + 30), al) }
      for ((n, w) in listOf(5 to "beş", 10 to "on", 15 to "on beş", 20 to "yirmi", 25 to "yirmi beş", 30 to "otuz", 40 to "kırk", 45 to "kırk beş", 50 to "elli", 90 to "doksan", 30 to "yarım saat")) dene("dakika sonra", if ("saat" in w) "$w sonra $son" else "$w dakika sonra $son", simdi, simdi.arti(n), al)
      for (w in 1..6) { val gg = GUN[w]; dene("gün adı", "$gg sabah sekizde $son", simdi, An(g0 + w, 480), al); dene("haftaya gün", "Haftaya $gg sabah dokuzda $son", simdi, An(g0 + 7 + w, 540), al) }
      for (a in 0..10) dene("tarih", "15 ${AY[a]}'ta sabah dokuzda $son", simdi, An(An.gunNo(2027, a + 1, 15), 540), al)
      for (n in 2..6) dene("gün sonra", "${H[n]} gün sonra sabah dokuzda $son", simdi, An(g0 + n, 540), al)
    }
    org.junit.Assert.assertTrue(hata.values.flatten().take(12).joinToString("\n"), say.values.all { it[1] == 0 }) } }
