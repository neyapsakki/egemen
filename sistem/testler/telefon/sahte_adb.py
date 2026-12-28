#!/usr/bin/python3
"""DENEME TAKLİDİ adb: telefonun /sdcard'ı ve içerik sorguları /tmp/sahte-android altında."""
import os, re, subprocess, sys, shutil
K = "/tmp/sahte-android"; a = sys.argv[1:]
if a[0] == "start-server": sys.exit()
if a[0] == "version": print("Android Debug Bridge"); sys.exit()
if a[0] == "devices":
    print("List of devices attached"); d = open(K + "/durum").read().strip() if os.path.exists(K + "/durum") else ""
    if d: print("R58N%s %s usb:1-1 product:x model:SM_S918B device:dm3q transport_id:1" % ("0A1B2C3", d))
    sys.exit()
assert a[0] == "-s" and a[1] == "R58N0A1B2C3", a; a = a[2:]
def kabuk(q):
    q = q.replace("/data/local/tmp", K + "/tmp").replace("/storage/emulated/0", K + "/sdcard").replace("/sdcard", K + "/sdcard").replace(K + K, K)
    if q.startswith("getprop"): print("15" if "version" in q else "samsung\nSM-S918B"); return 0
    if q.startswith("content query"):
        if os.path.exists(K + "/izin-yok") and "sms" in q: print("SecurityException", file=sys.stderr); return 1
        ad = re.search(r"content://([a-z_./]+)", q)[1].replace("/", "_"); sys.stdout.write(open("%s/%s.txt" % (K, ad)).read()); return 0
    if q.startswith("pm list"): print("package:com.whatsapp\npackage:com.ziraat"); return 0
    if q.startswith("pm path"): print("package:/data/app/%s/base.apk" % q.split()[-1]); return 0
    if "tar -c" in q and os.path.exists(K + "/eski-tar"): return 1
    r = subprocess.run(["sh", "-c", q], stdout=subprocess.PIPE); b = r.stdout
    if q.startswith("find"): b = b.replace((K + "/sdcard").encode(), b"/sdcard")
    if "tar -c" in q and os.path.exists(K + "/kop"): os.rename(K + "/kop", K + "/koptu"); b = b[:len(b) * 6 // 10]
    sys.stdout.buffer.write(b); return r.returncode
if a[0] in ("shell", "exec-out"): sys.exit(kabuk(a[1]))
if a[0] == "push": shutil.copy(a[1], a[2].replace("/data/local/tmp", K + "/tmp"))
if a[0] == "pull":
    a = [x for x in a if x != "-a"]
    if os.path.exists(K + "/koptu"): sys.exit(1)
    if a[1].startswith("/data/app"): open(a[2], "wb").write(b"PK" + a[1].encode())
    else: shutil.copy2(a[1].replace("/sdcard", K + "/sdcard"), a[2])
