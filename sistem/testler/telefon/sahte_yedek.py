"""Apple'ın yedek düzeninde (iOS 10.2+), GERÇEKTEN şifreli küçük bir iPhone yedeği üretir: anahtarlık (keybag), sınıf anahtarları, Manifest.db, dosyalar. iTunes'un yazdığı yapının aynısı."""
import hashlib, os, plistlib, sqlite3, tempfile, datetime as D
from pathlib import Path
from plistlib import UID
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.keywrap import aes_key_wrap
be = lambda n: n.to_bytes(4, "big")
def aes(k, b):
    b += bytes([16 - len(b) % 16]) * (16 - len(b) % 16); c = Cipher(algorithms.AES(k), modes.CBC(b"\0" * 16)).encryptor(); return c.update(b) + c.finalize()
def db(sql, wal=False):
    p = tempfile.mktemp(suffix=".db"); c = sqlite3.connect(p)
    if wal: c.execute("PRAGMA journal_mode=WAL"); c.execute("PRAGMA wal_autocheckpoint=0")
    c.executescript(sql); c.commit(); w = open(p + "-wal", "rb").read() if wal else None; b = open(p, "rb").read(); c.close(); return (b, w) if wal else b
def icerik(foto=40):
    n = lambda t, k, ek="": "CREATE TABLE %s (id INTEGER PRIMARY KEY%s);" % (t, ek) + "".join("INSERT INTO %s (id) VALUES (%d);" % (t, i) for i in range(1, k + 1))
    W = "AppDomainGroup-group.net.whatsapp.WhatsApp.shared"
    wa, wal = db(n("ZWACHATSESSION", 58) + "CREATE TABLE ZWAMESSAGE (Z_PK INTEGER PRIMARY KEY, ZTEXT TEXT);" + "".join("INSERT INTO ZWAMESSAGE (ZTEXT) VALUES ('Mesaj %d ğüşiöç 🙂');" % i for i in range(5231)), wal=True)
    d = {("HomeDomain", "Library/AddressBook/AddressBook.sqlitedb"): db(n("ABPerson", 412)), ("HomeDomain", "Library/SMS/sms.db"): db(n("message", 1893)), ("HomeDomain", "Library/CallHistoryDB/CallHistory.storedata"): db(n("ZCALLRECORD", 77)),
         ("AppDomainGroup-group.com.apple.notes", "NoteStore.sqlite"): db("CREATE TABLE ZICCLOUDSYNCINGOBJECT (ZTITLE1 TEXT); INSERT INTO ZICCLOUDSYNCINGOBJECT VALUES ('a'),('b'),(NULL);"), (W, "ChatStorage.sqlite"): wa, (W, "ChatStorage.sqlite-wal"): wal}
    for i in range(foto): d[("CameraRollDomain", "Media/DCIM/100APPLE/IMG_%04d.HEIC" % i)] = os.urandom(3000 + i * 17)
    for i in range(9): d[(W, "Message/Media/905/%d.jpg" % i)] = os.urandom(900 + i)
    return d
def yap(kok, udid, sifre, dosyalar=None, ad="Kardeşimin iPhone'u"):
    p = Path(kok) / udid; p.mkdir(parents=True, exist_ok=True); dosyalar = dosyalar or icerik(); kb = b""; mk = os.urandom(32); sk = os.urandom(32); sifreli = bool(sifre)
    if sifreli:
        s1, s2 = os.urandom(20), os.urandom(20); k = hashlib.pbkdf2_hmac("sha1", hashlib.pbkdf2_hmac("sha256", sifre.encode(), s1, 1000, 32), s2, 500, 32)
        T = lambda t, v: t + be(len(v)) + v
        kb = T(b"VERS", be(5)) + T(b"TYPE", be(1)) + T(b"UUID", os.urandom(16)) + T(b"HMCK", os.urandom(40)) + T(b"WRAP", be(0)) + T(b"SALT", s2) + T(b"ITER", be(500)) + T(b"DPWT", be(1)) + T(b"DPIC", be(1000)) + T(b"DPSL", s1)
        for c in range(1, 12): kb += T(b"UUID", os.urandom(16)) + T(b"CLAS", be(c)) + T(b"WRAP", be(2)) + T(b"KTYP", be(0)) + T(b"WPKY", aes_key_wrap(k, sk))
    t = tempfile.mktemp(suffix=".db"); m = sqlite3.connect(t); m.execute("CREATE TABLE Files (fileID TEXT PRIMARY KEY, domain TEXT, relativePath TEXT, flags INTEGER, file BLOB)")
    for (dom, y), b in dosyalar.items():
        f = hashlib.sha1((dom + "-" + y).encode()).hexdigest(); dk = os.urandom(32); (p / f[:2]).mkdir(exist_ok=True); (p / f[:2] / f).write_bytes(aes(dk, b) if sifreli else b)
        o = ["$null", {"$class": UID(5), "RelativePath": UID(2), "LastModified": 1766000000, "LastStatusChange": 1766000000, "Birth": 1766000000, "Size": len(b), "Mode": 0o100644, "GroupID": 501, "UserID": 501, "InodeNumber": 1, "ProtectionClass": 3, "Flags": 0}, y,
             {"$class": UID(4), "NS.data": (3).to_bytes(4, "little") + aes_key_wrap(sk, dk)}, {"$classname": "NSMutableData", "$classes": ["NSMutableData", "NSData", "NSObject"]}, {"$classname": "MBFile", "$classes": ["MBFile", "NSObject"]}]
        if sifreli: o[1]["EncryptionKey"] = UID(3)
        m.execute("INSERT INTO Files VALUES (?,?,?,1,?)", (f, dom, y, plistlib.dumps({"$version": 100000, "$archiver": "NSKeyedArchiver", "$top": {"root": UID(1)}, "$objects": o}, fmt=plistlib.FMT_BINARY)))
    m.commit(); m.close(); b = open(t, "rb").read(); (p / "Manifest.db").write_bytes(aes(mk, b) if sifreli else b)
    j = {"IsEncrypted": sifreli, "Version": "10.0", "Lockdown": {"ProductVersion": "26.1", "DeviceName": ad}, "Date": D.datetime(2026, 12, 22)}
    if sifreli: j.update(BackupKeyBag=kb, ManifestKey=(3).to_bytes(4, "little") + aes_key_wrap(sk, mk))
    (p / "Manifest.plist").write_bytes(plistlib.dumps(j)); (p / "Status.plist").write_bytes(plistlib.dumps({"SnapshotState": "finished", "BackupState": "new", "IsFullBackup": True, "Version": "3.3", "Date": D.datetime(2026, 12, 22, 21, 5)}))
    (p / "Info.plist").write_bytes(plistlib.dumps({"Device Name": ad, "Product Type": "iPhone15,3", "Installed Applications": ["net.whatsapp.WhatsApp", "com.ziraat.mobil"], "Target Identifier": udid}))
    return p
