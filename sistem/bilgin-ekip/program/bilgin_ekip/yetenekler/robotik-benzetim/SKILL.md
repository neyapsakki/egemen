---
name: robotik-benzetim
description: Robot kolu, tekerlekli robot, sarkaç, denge gibi düzenekleri fizik benzetimiyle deneme (MuJoCo) ve denetleyici (PID) ayarlama.
tetik: \b(robot|robotik|mujoco|ters sarkaç|pid\b|kinematik)\w*
oncelik: 44
---
# Robotik benzetimi (paket: robotik)

`benzetim.py` yaz: MJCF modeli `mujoco.MjModel.from_xml_string(...)`, döngüde `mujoco.mj_step`. `bilgin_studyo(islem="calistir", paket="robotik", dosya="benzetim.py")`.
- Önce modeli bilinen bir formülle sına (sarkaç periyodu 2π√(L/g), serbest düşüş ½gt²); %2 içinde değilse model yanlıştır.
- Sonucu sayıyla ver: oturma süresi, aşma, enerji. Grafik: `plt.savefig("sonuc.png")`.
- Görüntü gerekiyorsa `mujoco.Renderer` ile kareler al, `bilgin_video_isle` ile birleştir.
Benzetimin gerçek robottan farklı olabileceğini yaz (sürtünme, gecikme, motor sınırı).
