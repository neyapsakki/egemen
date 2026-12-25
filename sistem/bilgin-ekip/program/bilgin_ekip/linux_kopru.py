"""2.9.48 — Linux masaüstünü Egemen'e taşıyan köprü (Asıl bilgisayar tarafı).

Bu bilgisayarda dışarıya kapı AÇILMAZ: Ekip Depo'ya kendisi bağlanır; telefon isteyince Linux'un yalnız kendi içinden görülen ekranına (dosya kapısı) bağlanıp taşır.
Yalnız standart kitaplık (küçük WebSocket istemcisi: RFC 6455)."""
import base64
import hashlib
import json
import logging
import os
import socket
import ssl
import struct
import subprocess
import threading
import time
from urllib.parse import urlsplit

from . import ayar

log = logging.getLogger("ekip.linux")


class WS:
    """Küçük WebSocket istemcisi. oku() → (tür, bayt) ya da None (kapandı)."""

    def __init__(self, adres, basliklar=None, sure=20, baglam=None):
        u = urlsplit(adres)
        guvenli = u.scheme in ("https", "wss")
        s = socket.create_connection((u.hostname, u.port or (443 if guvenli else 80)), timeout=sure)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        if guvenli:
            s = (baglam or ssl.create_default_context()).wrap_socket(s, server_hostname=u.hostname)
        a = base64.b64encode(os.urandom(16)).decode()
        b = {"Host": u.netloc, "Upgrade": "websocket", "Connection": "Upgrade", "Sec-WebSocket-Key": a, "Sec-WebSocket-Version": "13", **(basliklar or {})}
        s.sendall(("GET %s HTTP/1.1\r\n%s\r\n\r\n" % (u.path + ("?" + u.query if u.query else ""), "\r\n".join("%s: %s" % x for x in b.items()))).encode())
        self.s, self.tampon, self.kilit = s, b"", threading.Lock()
        while b"\r\n\r\n" not in self.tampon:
            v = s.recv(4096)
            if not v or len(self.tampon) > 65536:
                raise ConnectionError("el sıkışma yarım kaldı")
            self.tampon += v
        bas, self.tampon = self.tampon.split(b"\r\n\r\n", 1)
        sat = bas.decode("latin-1").split("\r\n")
        beklenen = base64.b64encode(hashlib.sha1((a + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        if " 101 " not in sat[0] + " " or not any(x.lower().startswith("sec-websocket-accept:") and x.split(":", 1)[1].strip() == beklenen for x in sat[1:]):
            s.close()
            raise ConnectionError("bağlantı kabul edilmedi: " + sat[0][:80])
        s.settimeout(None)

    def _al(self, n):
        while len(self.tampon) < n:
            v = self.s.recv(65536)
            if not v:
                raise ConnectionError("kapandı")
            self.tampon += v
        v, self.tampon = self.tampon[:n], self.tampon[n:]
        return v

    def yaz(self, v, tur=2):
        if isinstance(v, str):
            v, tur = v.encode("utf-8"), 1
        n, m = len(v), os.urandom(4)
        b = bytes([0x80 | tur]) + (bytes([0x80 | n]) if n < 126 else bytes([0xFE]) + struct.pack(">H", n) if n < 65536 else bytes([0xFF]) + struct.pack(">Q", n)) + m
        if n:
            k = (m * (n // 4 + 1))[:n]
            v = (int.from_bytes(v, "big") ^ int.from_bytes(k, "big")).to_bytes(n, "big")
        with self.kilit:
            self.s.sendall(b + v)

    def oku(self):
        par, tur = b"", 0
        try:
            while True:
                a, b = self._al(2)
                n = b & 127
                n = struct.unpack(">H", self._al(2))[0] if n == 126 else struct.unpack(">Q", self._al(8))[0] if n == 127 else n
                if n > 16 * 1024 * 1024:
                    return None
                m = self._al(4) if b & 128 else None
                v = self._al(n)
                if m:
                    v = bytes(x ^ m[i & 3] for i, x in enumerate(v))
                k = a & 15
                if k == 8:
                    return None
                if k == 9:
                    self.yaz(v, 10)
                elif k in (0, 1, 2):
                    par, tur = par + v, k or tur
                    if a & 128:
                        return tur, par
        except (OSError, ConnectionError, ValueError):
            return None

    def kapat(self):
        for f in (lambda: self.yaz(b"\x03\xe8", 8), lambda: self.s.shutdown(socket.SHUT_RDWR), self.s.close):
            try:
                f()
            except OSError:
                pass


class Boru:
    """Bir programın giriş ve çıkışını soket gibi kullanır (Linux'un ekranına ağ kapısı açmadan bağlanmak için)."""

    def __init__(self, komut):
        self.p = subprocess.Popen(komut, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

    def recv(self, n):
        return self.p.stdout.read(n) or b""

    def sendall(self, v):
        v = memoryview(v)
        while v:
            v = v[self.p.stdin.write(v):]

    def close(self):
        try:
            self.p.stdin.close()
        except OSError:
            pass
        try:
            self.p.wait(3)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.wait(5)


def tasi(ws, komut):
    """Bir masaüstü bağlantısını taşır; biri kapanınca öteki de kapanır."""
    t = Boru(komut)

    def geri():
        try:
            while True:
                v = t.recv(65536)
                if not v:
                    break
                ws.yaz(v)
        except (OSError, ValueError):
            pass
        ws.kapat()
    g = threading.Thread(target=geri, daemon=True)
    g.start()
    try:
        while True:
            m = ws.oku()
            if m is None:
                break
            t.sendall(m[1])
    except (OSError, ValueError):
        pass
    ws.kapat()
    t.close()
    g.join(5)


class Kopru:
    """depo: adres() ve _ssl'i olan istemci · durum(): {hazir, metin, yuzde} · ac(): masaüstünü ayağa kaldırır, ekrana bağlanan komutu döner."""

    def __init__(self, depo, durum, ac, anahtar=None):
        self.depo, self.durum, self.ac, self.anahtar, self.bagli = depo, durum, ac, anahtar or (lambda: ayar.gizli_oku("isci.anahtar")), False

    def _ws(self, yol):
        return WS(self.depo.adres() + yol, {"X-Ekip-Anahtar": self.anahtar() or "", "X-Depo": "1", "User-Agent": "BilginEkip"}, baglam=getattr(self.depo, "_ssl", None))

    def _goster(self, k, no):
        try:
            h = self.ac()
            tasi(self._ws("/api/ekip/isci/linux/" + no), h)
        except Exception as h:      # noqa: BLE001 — bir bağlantı ötekileri bozmaz
            log.warning("linux: açılamadı", exc_info=True)
            try:
                k.yaz(json.dumps({"olmadi": no, "neden": str(h)[:180]}))
            except OSError:
                pass

    def bir_tur(self, bitti):
        """Kumanda bağlantısı kopana kadar döner."""
        k = self._ws("/api/ekip/isci/linux")
        self.bagli, dur = True, threading.Event()

        def soyle():
            son, z = None, 0
            while not dur.is_set() and not bitti.is_set():
                d = self.durum()
                if d != son or time.time() - z > 25:      # değişince hemen, yoksa 25 sn'de bir (bağlantı da canlı kalır)
                    try:
                        k.yaz(json.dumps({"durum": d}, ensure_ascii=False))
                    except OSError:
                        break
                    son, z = d, time.time()
                dur.wait(1)
            if bitti.is_set():
                k.kapat()
        threading.Thread(target=soyle, daemon=True).start()
        try:
            while not bitti.is_set():
                m = k.oku()
                if m is None:
                    break
                j = json.loads(m[1].decode("utf-8", "replace") or "{}") if m[0] == 1 else {}
                if j.get("ac"):
                    threading.Thread(target=self._goster, args=(k, str(j["ac"])), daemon=True).start()
        finally:
            dur.set()
            self.bagli = False
            k.kapat()

    def dongu(self, bitti):
        bekle = 5
        while not bitti.is_set():
            t = time.time()
            try:
                self.bir_tur(bitti)
            except Exception as h:      # noqa: BLE001
                log.info("linux köprüsü: %s", h)
            bekle = 5 if time.time() - t > 60 else min(120, bekle * 2)
            bitti.wait(bekle)
