"""Bilgin Depo — bu bilgisayarın IPv4 adresleri (Korgun isletim/guvenli_adres.adresler'in birebir kopyası; yerel_ag.py kullanır)."""
import socket


def adresler():
    adlar = {"127.0.0.1"}
    try:
        adlar.update(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    try:
        adlar.update(x[4][0] for x in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET))
    except OSError:
        pass
    try:      # varsayılan ağ kartının adresi (UDP «bağlanma» paket göndermez; yalnız hangi kartın kullanılacağını öğrenir)
        u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        u.connect(("10.255.255.255", 1))
        adlar.add(u.getsockname()[0])
        u.close()
    except OSError:
        pass
    return sorted(adlar)
