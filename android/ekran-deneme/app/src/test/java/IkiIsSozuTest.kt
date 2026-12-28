import com.bilgin.soz.*
import com.bilgin.egemen.ekran.Komut
import org.junit.Test
/** 1.0.50: on sekiz işin bütün ikilileri altı bağlaçla (1.836 söz): ikisi de ayrı ve doğru sırayla anlaşılmalı. */
class IkiIsSozuTest { @Test fun f() { val s = An(An.gunNo(2026, 12, 28), 641); val u = listOf("WhatsApp", "YouTube", "Chrome", "Claude", "Spotify", "Kamera").map { it to it }; val v = { a: String -> Komut.varMi(a, u) }; val say = LinkedHashMap<String, IntArray>(); val hata = HashMap<String, MutableList<String>>()
  val IS = listOf("feneri aç", "sesi kıs", "müziği kapat", "saat yediye alarm kur", "yarın saat onda dişçiyi hatırlat", "listeye süt ekle", "Selim'i ara", "WhatsApp'ı aç", "havayı söyle", "dolar kaç lira", "telefonu sessize al", "ekranı kilitle", "beş dakika sayaç kur", "notlarımı aç", "Selim'e geliyorum yaz", "bir saat sonra fırını kapatmayı hatırlat", "haberleri aç", "pil yüzde kaç")
  fun tek(m: String): String = try { val t = Zincir.temizle(m); (Gunluk.coz(m) ?: Isler.coz(t, s) ?: Uygulamada.coz(m, v) ?: Zincir.coz(m, s, v) ?: Komut.coz(t)).toString().replace(Regex("@[0-9a-f]+"), "") } catch (e: Exception) { "HATA $e" }
  val CIFT = listOf(" ", ", ", " ve ", " sonra ", " bir de ", ". ")
  for (b in CIFT) for (x in IS) for (y in IS) { if (x == y) continue; val m = (x + b + y).replaceFirstChar { it.uppercase() }; val p = try { Plan.coz(m, s, v) } catch (e: Exception) { null }; val k = "«$b»"; val q = say.getOrPut(k) { IntArray(3) }
    val ok = p != null && p.isler.size == 2 && p.atlanan.isEmpty() && tek(p.isler[0].trimEnd('.')) == tek(x) && tek(p.isler[1].trimEnd('.')) == tek(y); val z = if (p == null) try { (Uygulamada.coz(m, v) ?: Zincir.coz(m, s, v))?.toString() } catch (_: Exception) { null } else null
    if (ok) q[0]++ else if (p == null && z != null && !z.contains("Bilinmez")) q[2]++ else { q[1]++; if (q[1] % 9 == 1) hata.getOrPut(k) { ArrayList() }.add("$m → ${p?.isler} ${p?.atlanan ?: ""} ${z ?: ""}") } }
  org.junit.Assert.assertTrue(hata.values.flatten().take(12).joinToString("\n"), say.values.all { it[1] == 0 }) } }
