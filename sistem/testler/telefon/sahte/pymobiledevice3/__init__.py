"""DENEME TAKLİDİ: gerçek kütüphanenin yalnız kullanılan yüzü. Durum /tmp/sahte-iphone.json dosyasından okunur."""
import json, os
D = "/tmp/sahte-iphone.json"
def oku():
    try: return json.load(open(D))
    except OSError: return {}
def yaz(**k):
    d = oku(); d.update(k); json.dump(d, open(D, "w"))
