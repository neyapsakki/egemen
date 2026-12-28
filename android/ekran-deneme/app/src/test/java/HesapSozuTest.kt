import com.bilgin.soz.*
import org.junit.Test
/** 1.0.50: binlerce rastgele hesap sözü; hiçbirinde yanlış sonuç söylenmemeli. */
class HesapSozuTest { 
  val B = listOf("", "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz"); val O = listOf("", "on", "yirmi", "otuz", "kırk", "elli", "altmış", "yetmiş", "seksen", "doksan")
  fun s(n: Int): String { var x = n; val l = ArrayList<String>(); if (x >= 1000) { val b = x / 1000; if (b > 1) l.add(s(b)); l.add("bin"); x %= 1000 }; if (x >= 100) { val y = x / 100; if (y > 1) l.add(B[y]); l.add("yüz"); x %= 100 }; if (x >= 10) { l.add(O[x / 10]); x %= 10 }; if (x > 0) l.add(B[x]); return l.joinToString(" ") }
  fun e(w: String, a: String, b: String): String { val u = w.last { it in "aıoueiöü" }; return w + if (u in "aıou") a else b }      // ünlü uyumu
  fun yon(n: Int): String { val w = s(n); val son = w.last(); val y = if (son in "aıoueiöü") "y" else ""; return (if (w.endsWith("dört")) w.dropLast(1) + "d" else w) + y + e(w, "a", "e").removePrefix(w) }
  fun den(n: Int): String { val w = s(n); val t = if (w.last() in "çfhkpsşt") "t" else "d"; return w + t + e(w, "an", "en").removePrefix(w) }
  @Test fun f() { val r = java.util.Random(7); val an = An(An.gunNo(2026, 12, 27), 1250); val hata = HashMap<String, MutableList<String>>(); var n = 0; val say = HashMap<String, IntArray>()
    fun dene(k: String, m: String, bek: Double) { n++; val g = Gunluk.coz(m); val i = if (g == null) Isler.coz(Zincir.temizle(m), an) else null; val c = (g as? Gunluk.G.Cevap)?.soz ?: (i as? Is.Cevap)?.soz; val x = say.getOrPut(k) { IntArray(3) }; if (c == null) { x[1]++; if (x[1] <= 2) hata.getOrPut(k) { ArrayList() }.add("BİLMEDİ $m → ${g ?: i}"); return }
      val y = c.substringAfterLast('=').let { Regex("-?\\d[\\d.]*(?:,\\d+)?").findAll(it).map { q -> q.value.trimEnd('.').replace(".", "").replace(',', '.').toDouble() }.toList() }; if (y.any { Math.abs(it - bek) < 0.011 }) x[0]++ else { x[2]++; if (x[2] <= 5) hata.getOrPut(k) { ArrayList() }.add("YANLIŞ $m → $c (doğrusu $bek)") } }
    repeat(400) { val a = r.nextInt(if (it % 2 == 0) 900 else 12000) + 2; val b = r.nextInt(if (it % 3 == 0) 2500 else 90) + 2; val c = r.nextInt(9) + 2; val y = r.nextInt(60) + 1
      dene("adet", "${s(a)} ekmek ${s(b)} liradan ne eder", a.toDouble() * b); dene("adet kaç para", "${s(a)} ekmek ${s(b)} liradan kaç para", a.toDouble() * b); dene("çuval un", "${s(b)} çuval un ${s(a)} liradan ne tutar", a.toDouble() * b); dene("liraya bucuk", "${s(a)} ekmek ${s(b)} buçuktan ne tutar", a * (b + .5))
      dene("çarpı", "${s(a)} çarpı ${s(b)}", a.toDouble() * b); dene("kere", "${s(a)} kere ${s(b)} kaç eder", a.toDouble() * b); dene("artı", "${s(a)} artı ${s(b)}", a + b + .0); dene("eksi", "${s(a)} eksi ${s(b)}", a - b + .0); dene("bölü", "${s(a)} bölü ${s(c)}", Math.round(a * 100.0 / c) / 100.0)
      dene("böl", "${s(a)} lirayı ${yon(c)} böl", Math.round(a * 100.0 / c) / 100.0); dene("yüzdesi", "${s(a)} liranın yüzde ${e(s(y), "ı", "i")}", Math.round(a * y.toDouble()) / 100.0); dene("zam", "${s(a)} liraya yüzde ${s(y)} zam", Math.round(a * (100.0 + y)) / 100.0); dene("indirim", "${s(a)} liradan yüzde ${s(y)} indirim", Math.round(a * (100.0 - y)) / 100.0)
      dene("üçlü", "${s(a)} artı ${s(b)} artı ${s(c)}", a + b + c + .0); dene("kâr", "${s(b)} liraya alıp ${s(b + a)} liraya satarsam karım ne kadar", a + .0) }
    org.junit.Assert.assertTrue(hata.values.flatten().take(12).joinToString("\n"), say.values.all { it[1] == 0 && it[2] == 0 }) } }
