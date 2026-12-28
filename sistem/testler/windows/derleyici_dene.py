"""C/C++ alanı, içinde başka derleyici OLMAYAN yalın PATH ile (sıradan bir Windows gibi)."""
import os, shutil, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace"); W = os.environ["SystemRoot"]
os.environ["PATH"] = os.pathsep.join([W + r"\System32", W, W + r"\System32\WindowsPowerShell\v1.0", str(Path(sys.executable).parent)])
print("SNC PATH'te derleyici:", shutil.which("gcc"), shutil.which("as"), shutil.which("ld"))
from bilgin_ekip.uzman import studyo as S
S.kur("masaustu", lambda m: print("SNC", m, flush=True)); k = Path(os.environ["BILGIN_EKIP_KOK"]) / "d"; k.mkdir(exist_ok=True)
(k / "a.cpp").write_text('#include <iostream>\n#include <vector>\nint main() { std::vector<int> v{1, 2, 3}; std::cout << v.size() << "\\n"; }\n'); r = S.denetle(k / "a.cpp"); print("SNC C++:", r)
sys.exit(0 if S.hazir("masaustu") and r[0] and not shutil.which("gcc") else 1)
