"""Depo bağlıyken Egemen'in kendi notunda «Konuşarak not»: basınca hemen dinler mi, sözü yazar mı. İki kez ve Depo kapalıyken. /tmp/deneme.apk"""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(P, encoding="utf-8").read(); __file__ = P; son = """
    t = time.time()
    while time.time() - t < 260 and "tamam" not in sh("run-as %s ls files/ses-1" % PK): time.sleep(3)
    print("SNC not: ses", sh("run-as %s ls files files/ses-1 files/ses-2" % PK).split(), "%.0f sn" % (time.time() - t), flush=True)
    for tur in ("depo açık 1", "depo açık 2", "internet yok"):
        if tur == "internet yok": ag(False, False)
        ana(); ev(); sh("logcat -c"); d(tur + " · düğme", bas("Konuşarak not", 5, bekle=.2)); iz = []; b = time.time()
        while time.time() - b < 12: iz.append(("%.0f" % (time.time() - b), [q["m"] for q in agac() if q["m"] in ("Bitir", "Konuşarak yaz", "Bağlanıyor", "Dinliyor")], next((q["t"] for q in agac() if q["yaz"] and len(q["t"]) > 9), "")[:40])); time.sleep(.6)
        print("SNC not:", tur, iz, flush=True); gor(tur); d(tur + " · dinledi", any("Bitir" in x[1] for x in iz)); d(tur + " · yazdı", any("mantıklı" in x[2].lower() for x in iz)); x = bul("Bitir", 1, True); x and bas("Bitir", tam=True); time.sleep(3)
        print("SNC günlük:", " ## ".join(x[31:200] for x in adb("logcat", "-d").splitlines() if "gemen" in x and not re.search("ActivityTask|WindowMan|InputDisp|ViewRoot|Choreo|AccessibilityManagerS|Insets|SurfaceF|InputMethod|nativeloader|ziparchive", x))[-2500:], flush=True)
        sh("input keyevent BACK"); time.sleep(1); sh("input keyevent BACK"); time.sleep(1)
except Exception: d("beklenmedik", False, traceback.format_exc()[-600:])
print("SNC SONUÇ", "HATASIZ" if not hata else "HATA %d" % hata, flush=True); os._exit(bool(hata))
"""
exec(compile(k[:k.index("    # ---- iki yönlü\n")] + son, P, "exec"))
