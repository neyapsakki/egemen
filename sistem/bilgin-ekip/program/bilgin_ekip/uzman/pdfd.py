"""2.7 — PDF denetimi (teslimde yapılan denetimin aynısı): açılıyor mu, yazısı var mı, Türkçe harfleri sağlam mı, sayfa sayısı.

  python -m bilgin_ekip.uzman.pdfd denetle cizelge.pdf"""
import os
import sys


def main(a):
    if len(a) != 2 or a[0] != "denetle" or not os.path.isfile(a[1]):
        print(__doc__)
        return 2
    from .. import kontrol
    l = kontrol.pdf(a[1])
    kotu = [x for x in l if x[1] is False]
    print("\n".join(["✘ SORUN VAR" if kotu else "✔ SORUN YOK"] + ["- %s: %s" % (x[0], x[2]) for x in kotu] + ["· %s: %s" % (x[0], x[2]) for x in l if x[1] is not False]))
    return 1 if kotu else 0


if __name__ == "__main__":
    for x in (sys.stdout, sys.stderr):
        try:
            x.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main(sys.argv[1:]))
