"""Seslendirme: araç dosyayı kendisi denetler; sesi hazır işte «kanıt turu» açılmaz (iş 75: 8 dakika → 1)."""
import os,sys,tempfile,wave,types,math,array; T=tempfile.mkdtemp(); os.environ["BILGIN_EKIP_KOK"]=T; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../bilgin-ekip/program"))
from pathlib import Path
from bilgin_ekip import medya as M, kontrol as K, motor as MO
def w(ad,g):
    a=array.array("h",[int(g*32767*math.sin(i/5)) for i in range(32000)]); f=wave.open(T+"/"+ad,"wb"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(16000); f.writeframes(a.tobytes()); f.close(); return T+"/"+ad
hata=0
def d(ad,k,e=""):
    global hata; hata+=not k; print("SNC","✔" if k else "✘",ad,"" if k else e)
d("ses düzeyi",M.ses_tepesi(w("a.wav",.5))>.4 and M.ses_tepesi(w("b.wav",0))==0); d("sessiz dosya geçmez",K.medya(T+"/a.wav")[0][1] and not K.medya(T+"/b.wav")[0][1])
Path(T+"/c.mp3").write_text("bozuk"); d("bozuk dosya",M.ses_tepesi(T+"/c.mp3")==0)
class PV:
    def synthesize_wav(s,m,f,syn_config=None): f.setnchannels(1); f.setsampwidth(2); f.setframerate(16000); f.writeframes(open(w("s.wav",G),"rb").read()[44:])
M._PIPER["v"]=PV(); b=types.SimpleNamespace(calisma=Path(T),degisiklik=[],kanitlar=[])
for m in ("piper_tts","piper","piper.config"):
    x=types.ModuleType(m); x.PiperVoice=PV; x.SynthesisConfig=lambda **k:None; sys.modules[m]=x
G=.5; r=M.seslendir(b,"Taze ekmek çıktı, buyurun","taze_ekmek.mp3"); d("denetlendi, ad çift uzantılı değil","taze_ekmek.mp3 " in r and "DENETLENDİ" in r,r)
G=0; r=M.seslendir(b,"Taze ekmek","bos"); d("boş ses hata verir",r.startswith("HATA"),r)
class S:      # hedefli tur açılırsa ajan çağrılır
    def _sure_bitti(s,x): return False
    def _program_kosuldu(s,b): return False
    def _calistir_guvenli(s,*a,**k): raise RuntimeError("açıldı")
def acildi(profil,kanit):
    try: MO.Motor.hedefli(S(),types.SimpleNamespace(olay=lambda *a:0,calisma=Path(T)),{"metin":"x"},"o",{"kanit":kanit},[{"no":"M1","metin":"a","durum":"kanitsiz"}],9e9,{"denemeler":[]},profil,""); return False
    except RuntimeError: return True
d("sesi denetlenmiş işte kanıt turu yok",not acildi("medya",["✔ Ses «a.mp3»: 2.2 sn, ses var"])); d("kod işinde kanıt turu sürer",acildi("kod",["✔ x"]) and acildi("medya",[]))
print("HATASIZ" if not hata else "HATA"); sys.exit(bool(hata))
