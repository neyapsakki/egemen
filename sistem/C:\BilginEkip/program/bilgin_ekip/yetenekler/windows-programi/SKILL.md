---
name: windows-programi
description: Pencereli, düğmeli Windows programı (.exe) yapma (C#, WinForms): masaüstünde duran küçük iş programı, sayaç, hesap, liste, yazdırma. Windows programı ya da exe istenince kullan.
tetik: \b(windows|masaüstü|pencereli)\w*.{0,30}\b(program|uygulama)\w*|\b(c#|csharp|\.net|winforms|wpf)\b|\bexe\b.{0,20}\b(yap|üret|çıkar|oluştur)\w*
oncelik: 48
---
# Windows programı (paket: csharp · .NET 10)

Yalnız telefonda ya da tek ekranda kullanılacaksa önce «telefon-uygulamasi» / «tarayici-programi» daha kolaydır. Windows'ta çift tıkla açılan program istendiyse:

1. `bilgin_studyo(islem="csharp_iskelet", dosya="program", ek=["Fırın Sayacı"])` → derlenen, testli boş program.
2. **Hesapları `Hesap.cs`'e** yaz (ekrandan bağımsız), ekranı `Program.cs`'e. Para ve ağırlıkta `decimal` kullan, `double` değil.
3. Her hesap için `Testler/Test.cs`'e `Dene("ad", beklenen == çıkan);` ekle; sıfır, boş, eksi ve büyük sayıyı da sına.
4. `bilgin_studyo(islem="denetle", dosya="program/<Ad>.sln")`: uyarı bile hata sayılır, testler koşar. Geçmeden «hazır» deme.
5. Teslim: `bilgin_studyo(islem="csharp_yayinla", dosya="program/<Ad>.csproj")` → kurulum istemeyen tek `.exe`.
6. Yayından sonra exe «var» diye bırakılmaz: `yayin/<Ad>.exe` gerçekten çalıştırılır, istenen **her** işlev UIA ile denenir (alanlara yaz, düğmeye tıkla) ve her adımda ilgili denetimin değeri UIA'dan okunup deneme yazısına geçirilir (yazılan not, seçilen notun metin alanına çıkıyor mu; liste satırı, silinen satır). Her işlevden sonra `pencere.png` çekilir. Kanıtı olmayan işlev için «hazır» denmez; `denetle` True cevabı tek başına yeterli sayılmaz.

- Türkçe: sayı okurken `CultureInfo.GetCultureInfo("tr-TR")`; büyük / küçük harfte de aynı kültür (i / İ).
- Veri dosyası `Environment.SpecialFolder.LocalApplicationData` altında; önce `.yeni` adıyla yaz, sonra `File.Replace`. Kapanırken sormadan kaydet.
- Yazı en az 12 punto, düğme en az 44 piksel; pencere büyüyünce yerleşim bozulmasın (`TableLayoutPanel`, `Dock`).
- `async void` yalnız olay işleyicisinde; uzun iş ekranı dondurmasın.
Cevapta: ne yapıyor, nerede duruyor, neler sınandı. Her işlev için UIA'dan okunan denetim değerini ve çekilen `pencere.png` yolunu yaz; okunan değer yoksa o işlevi «hazır» sayma. Ekran hiç denenmediyse bunu açıkça yaz.
