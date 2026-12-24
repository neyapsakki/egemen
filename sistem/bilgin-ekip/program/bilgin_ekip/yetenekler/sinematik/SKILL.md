---
name: sinematik
description: Fizik, ışık, takip kamerası ve sesi olan hareketli sahne ya da kısa film (canlı sayfa ve video): doğa, canlı, bilim, organ, makine, ürün tanıtımı, reklam. Animasyon, canlandırma, sinematik görüntü istenince kullan.
tetik: \bsinematik\w*|\bcanlandır\w*|\b(animasyon|hareketli (sahne|resim|görüntü|çizim))\w*|\b(tanıtım|reklam|açılış) (video|film|klib)\w*|\b(yüzen|uçan|dönen|akan|atan)\b.{0,30}\b(yap|çiz|göster|göstersin)
oncelik: 60
---
# Sinematik sahne

Formül ve geometri anlatımı için «ders-animasyonu» (Manim); canlı, doğa, fizik, makine, ürün ve reklam için bu.

**Boş dosyadan başlama.** Hazır sahnelerden en yakınını kopyala, isteğe göre değiştir:
1. `python -m bilgin_ekip.uzman.sinema liste` · `python -m bilgin_ekip.uzman.sinema sablon balik denizanasi.js` (hazırlar: `balik` canlı / kıvrılan, `dalga` 3 boyutlu bilim, `kalp` ritimle çalışan organ / makine, `urun` GERÇEK FOTOĞRAFLA ürün / yemek / dükkân tanıtımı, `motor` makine kesiti / mekanizma)
2. Kopyayı BİR KEZ oku, sonra konuyu kendi çizimine çevir. Rengini değiştirip bırakma: istenen şeyin siluetini, parçalarını, hareketini yaz.
3. `python -m bilgin_ekip.uzman.sinema yap denizanasi.js` → `denizanasi.html` (dokununca oynar, sesli, internetsiz) + `denizanasi-kareler.jpg`. Video istendiyse sonuna `--video` ekle → `.mp4`.
4. `-kareler.jpg` resmine `bilgin_resme_bak` ile bak, yalnız şunu sor: «Bu ne? Kopuk, ters, üst üste binen ya da taşan parça var mı?» Ne olduğu anlaşılmıyorsa ya da kusur varsa düzelt, yeniden yap; en çok 2 tur.

## Çizim mi, fotoğraf mı? (önce buna karar ver)
Yiyecek, ürün, insan, yer, araba gibi **gerçek görünmesi gereken şeyi kodla ÇİZME**; oyuncak gibi durur (elle çizilen ekmeği fırıncı «ekmeğe benzememiş» diye geri çevirdi). `urun` sahnesini kullan:
- Kullanıcı fotoğraf eklediyse onu kullan; en iyisi budur. Eklemediyse `bilgin_resim_uret` ile gerçekçi fotoğraf üret, sahnenin yanına `urun.jpg` adıyla koy, `bilgin_resme_bak` ile ürünün yerini öğren.
- `BAKIS` (kamera), `BUHAR`, `YAZILAR`, `MARKA` satırlarını değiştir; gerisine dokunma. Telefon videosu 1080 x 1920, yatay 1920 x 1080.
- Cevapta fotoğrafın üretilmiş olduğunu ve kendi fotoğrafını göndermesinin daha iyi olacağını söyle.
Canlı, organ, makine kesiti, dalga, uzay gibi anlatım sahneleri kodla çizilir. Herhangi bir sahneye fotoğraf koymak için: `foto: { ad: 'dosya.jpg' }` → çizimde `Y.foto.ad`.

## Sahnenin yapısı
```js
SAHNE({ ad: 'Denizanası', sure: 8, boy: [1920, 1080], tohum: 7, isinma: 2,      // telefon için boy: [1080, 1920]
  kamera: { hiz: 3, dolu: .45, yakin: 1.5, uzak: .55 },        // özneyi yumuşak izler; dolu: ekranın ne kadarını kaplasın. Ders / şema için { sabit: true }
  ses: { ortam: 'su', muzik: 'gizem', surekli: 'su', olaylar: { itis: { tur: 'hisirti', guc: .5 } } },
  kur(r) { return { ... }; },                   // başlangıç; r() 0..1 rastgele (Math.random ve Date YASAK)
  adim(S, dt, t, olay) { ... olay('itis', .8); },   // fizik; olay() yalnız an gelince, her karede değil
  sesGucu: S => S.hiz / 500,                    // surekli sesin gücü 0..1
  ozne: S => [sol, ust, sag, alt],              // öznenin dünyadaki kutusu; kamera buna göre kadraj yapar
  arka(c, S, t) { ... },                        // ekran boyunda arka plan
  ciz(c, S, t) { ... },                         // dünya: ortası 0,0; y aşağı
  on(c, S, t) { ... } });                       // yazı ve kenar karartması, ekran koordinatı (Y.W, Y.H)
```
Durum yalnız `S` içinde durur. `c` bilinen Canvas 2D'dir. Yardımcılar:

| İş | Yardımcı |
|---|---|
| Işık | `Y.arkaplan(c,[üst,orta,alt])` · `Y.isinlar(c,t,{renk,guc})` · `Y.parilti(c,x,y,r,renk,guc)` · `Y.vinyet(c)` · `Y.golgeli(c,()=>{…})` · `Y.zeminGolge(c,x,y,en,boy)` |
| Kıvrılan gövde | `o=Y.omurga(n,boy,x,y)` · başı oynat, `Y.surukle(o,boy)` · `yan=Y.govde(c,o,en,burun); c.fill()` · clip içinde `Y.hacim(c,yan)` yuvarlaklık verir · `Y.yon(o,i)` |
| Kumaş, bayrak, ağ | `k=Y.kumas(sutun,satir,aralik,x,y,(i,j)=>i===0)` · `Y.kumasAdim(k,dt,{cekim,kuvvet:q=>[x,y,z]})` · noktalar `k.p[j*sutun+i].x` |
| Buhar, kıvılcım, toz | `Y.sac(l,{x,y,vx,vy,r,buyu,omur,cekim})` · `Y.parcacikAdim(l,dt)` · `Y.parcacikCiz(c,l,renk,guc,parlak)` · `Y.tozKur(r)` / `Y.toz(c,l,t)` |
| 3 boyut | `p=Y.uc(donus,egim,uzaklik)`, `p(x,y,z)` → `[ekranX,ekranY,ölçek,derinlik]` (x sağ, y yukarı, z uzağa); uzaktakini önce çiz |
| Çizim | `Y.kure(c,x,y,r,renk)` · `Y.yumusak(c,noktalar,kapali)` · `Y.ok(c,x1,y1,x2,y2,renk)` |
| Yazı | `Y.yazi(c,'…',x,y,{boy,hiza,renk,gorunur})` · `Y.altyazi(c,t,bas,son,'…')` |
| Geçiş | `Y.gecis(a,b,t)` 0→1 · `Y.yay({x,v},hedef,sert,dt)` · `Y.gurultu(x,y,t)` -1..1 · `Y.karis(renk1,renk2,u)` · `Y.acik(renk,±u)` |

Ses türleri: `vurus kalp damla kabarcik cin hisirti tik kivilcim metal ton` (hz, guc, uzun). Ortam: `su ruzgar elektrik firin uzay`. Müzik: `sicak umut gizem guclu`. Sürekli: `su ruzgar motor hisirti`. Hepsi burada üretilir; telif derdi yok.

## Güzel görünmesi için
- **Tek ana ışık** (sol üst): her cisimde aydınlık yan, koyu yan, zemine gölge. Düz tek renk dolgu bırakma; geçişli boya (`createRadialGradient`) kullan.
- **Üç katman derinlik:** arkada bulanık ışık, ortada özne, önde uçuşan toz. En çok 3 ana renk.
- **Hareket gecikmeli olsun:** uç parçalar (kuyruk, yüzgeç, saç) gövdeyi biraz geriden izler. Hiçbir şey sabit hızla kaymasın.
- **Yazı az:** aynı anda en çok bir cümle; etiketi nesnenin üstüne değil köşeye koy.
- Bilim konusunda önce doğrusunu kur: yön, oran, sıra. Emin olmadığın sayıyı yazma.

Cevapta: hangi dosya ne işe yarar, sahnede ne görülüyor, kaç saniye; bilim konusuysa iki cümleyle ne anlattığı.
