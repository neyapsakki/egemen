---
name: gomulu-yazilim
description: Arduino, ESP32, STM32 gibi kartlara program: sensör, motor, ekran, Wi-Fi. Mikrodenetleyici programı istenince kullan.
tetik: \b(arduino|esp32|esp8266|stm32|mikrodenetleyici|raspberry pi pico|platformio|sensör\w*.{0,30}\b(oku|program)|servo|step motor)\w*
oncelik: 50
---
# Gömülü yazılım (paket: gomulu)

**Arduino kartı (Uno, Nano, Mega) istenmişse: TEK `.ino` dosyası ver**, adı işe uygun (`role_sicaklik.ino`); kullanıcı onu çift tıklayıp Arduino programında açar. İlk satır `// KART: uno` (nano, mega, esp32). Dış kitaplık gerekiyorsa `// KİTAPLIK: adafruit/DHT sensor library@^1.4.6`. Dene: `bilgin_studyo(islem="denetle", dosya="role_sicaklik.ino")` — «✔ Derlendi» yazdıysa derleme bitmiştir; başka derleme, dosya arama yapma. `platformio.ini` YAZMA.

Birden çok dosyalı / ESP32 projesi: `platformio.ini` + `src/main.cpp`.
```ini
[env:kart]
platform = espressif32      ; Arduino Uno: atmelavr · STM32: ststm32
board = esp32dev            ; uno · nucleo_f401re
framework = arduino
lib_deps =                  ; yalnız gerekiyorsa, sürümüyle
```
`main.cpp` ilk satırı `#include <Arduino.h>`. Derle: `bilgin_studyo(islem="denetle", dosya="platformio.ini")`; derlenmeden «hazır» deme. (ESP32 ilk derlemede ~1 GB araç indirir.)

- `delay()` ile bütün programı bekletme; `millis()` kullan. Pinleri en üstte adlandır. Wi-Fi parolasını koda yazma: `src/gizli.h` ayrı dosya, örneği `gizli.ornek.h`.
- Bağlantı çizelgesi yaz: hangi pin nereye, hangi gerilim (3,3 V kartlara 5 V verme uyarısı).
- Sıcaklık / nem ölçeri istenirse: Depo → Ayarlar → Egemen özellikleri → «Sıcaklık kaydı» açılır, Araçlar → Sıcaklık kaydı → Yeni ölçer hazır ESP32 + DS18B20 programını verir (`POST /v1/olcum`, `Authorization: Bearer olc_…`, gövde `{"deger": 4.2}`; dakikada bir). Başka ölçü için (nem, kapı, ağırlık) aynı adrese aynı biçimde yolla.
- Karta yükleme: kart bilgisayara takılıyken `python -m platformio run -t upload`. Gerçek kartta denenmediğini açıkça yaz.
- Motor, röle, zil gibi yükler Arduino ucuna DOĞRUDAN bağlanmaz: transistör (IRLZ44N ya da BC547) + ters paralel diyot + ortak eksi. Şemasını `elektronik-devre` becerisindeki `sema` ile tek çağrıda çizebilirsin.
- **Ustaya anlatır gibi bitir** (3-6 sade cümle): program ne yapıyor, hangi uç nereye, neden böyle (ör. «delay kullanmadım, yoksa beklerken düğmeyi kaçırırdı»), ilk denemede neye bakılacak.
