package egemen.acilis;

import android.app.Activity;
import android.content.*;
import android.graphics.*;
import android.os.Looper;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.util.*;
import org.junit.*;
import org.junit.runner.RunWith;
import org.robolectric.*;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.*;

/** Egemen'in açılış denemesi: uygulama gerçek Android koduyla (sanal ortamda) açılır, resmi alınır, alanlar doldurulur, her düğmeye basılır, ekran yeniden kurulur. Projeye konmaz; yalnız denetim kopyasında durur. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = 35)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@LooperMode(LooperMode.Mode.PAUSED)
public class EgemenAcilisDenemesi {
    static final File D = new File(System.getProperty("egemen.resim", "."));
    static final Set<String> YAZILDI = new LinkedHashSet<>();

    static void yaz(String tur, String s) throws IOException {
        s = tur + "\t" + s.replace('\n', ' ').replace('\t', ' ');
        if (!YAZILDI.add(s)) return;
        try (Writer w = new OutputStreamWriter(new FileOutputStream(new File(D, "sonuc.txt"), true), "UTF-8")) { w.write(s + "\n"); }
    }

    static String neden(Throwable t, String paket) {
        while (t.getCause() != null && t.getCause() != t) t = t.getCause();
        String yer = "";
        for (StackTraceElement e : t.getStackTrace()) if (e.getClassName().startsWith(paket)) { yer = " (" + e.getFileName() + ":" + e.getLineNumber() + ")"; break; }
        return t.getClass().getSimpleName() + (t.getMessage() == null ? "" : ": " + t.getMessage()) + yer;
    }

    /** Yalnız uygulamanın kendi satırından çıkan, gerçek telefonda da olacak hatalar HATA sayılır; sanal ortamın eksikleri bilgi olarak yazılır. */
    static void hata(String s, Throwable t, String paket) throws IOException {
        Throwable k = t; while (k.getCause() != null && k.getCause() != k) k = k.getCause();
        String a = k.getClass().getSimpleName(); boolean bizim = false;
        for (StackTraceElement e : k.getStackTrace()) if (e.getClassName().startsWith(paket)) { bizim = true; break; }
        boolean olagan = a.matches("(?:Number|Null|Index|String|Array|IllegalArg|IllegalSt|ClassCast|Arith|ActivityNot|NotFound|Inflate|Uninit|Concurrent|NoSuchEl|Input|Json|JSON|Date|NoSuchField|Resources|Unsupported).*Exception|NotFoundException|StackOverflowError|NotImplementedError|SuperNotCalledException");
        yaz(bizim && olagan ? "HATA" : "BILGI", s + ": " + neden(t, paket));
    }

    static void bekle() { for (int i = 0; i < 3; i++) Shadows.shadowOf(Looper.getMainLooper()).idleFor(java.time.Duration.ofMillis(400)); }

    static List<View> hepsi(View v, List<View> l) {
        if (v.getVisibility() != View.VISIBLE) return l;
        l.add(v);
        if (v instanceof ViewGroup) for (int i = 0; i < ((ViewGroup) v).getChildCount(); i++) hepsi(((ViewGroup) v).getChildAt(i), l);
        return l;
    }

    static String ad(View v) {
        CharSequence c = v instanceof TextView ? ((TextView) v).getText() : null;
        if (c == null || c.length() == 0) c = v.getContentDescription();
        if ((c == null || c.length() == 0) && v instanceof ViewGroup) for (View x : hepsi(v, new ArrayList<>())) if (x instanceof TextView && ((TextView) x).getText().length() > 0) { c = ((TextView) x).getText(); break; }
        if (c == null || c.length() == 0) c = v.getClass().getSimpleName();
        String s = c.toString();
        return s.length() > 40 ? s.substring(0, 40) + "…" : s;
    }

    static boolean kayar(View v) { for (ViewParent p = v.getParent(); p instanceof View; p = p.getParent()) if (p instanceof HorizontalScrollView) return true; return false; }

    static void resim(Activity a, String isim) throws Exception {
        bekle();
        View k = a.getWindow().getDecorView();
        int en = a.getResources().getDisplayMetrics().widthPixels, boy = a.getResources().getDisplayMetrics().heightPixels;
        k.measure(View.MeasureSpec.makeMeasureSpec(en, View.MeasureSpec.EXACTLY), View.MeasureSpec.makeMeasureSpec(boy, View.MeasureSpec.EXACTLY));
        k.layout(0, 0, en, boy);
        Bitmap b = Bitmap.createBitmap(en, boy, Bitmap.Config.ARGB_8888);
        k.draw(new Canvas(b));
        try (OutputStream o = new FileOutputStream(new File(D, isim + ".png"))) { b.compress(Bitmap.CompressFormat.PNG, 100, o); }
        Set<Integer> renk = new HashSet<>();
        for (int y = 0; y < boy; y += 3) for (int x = 0; x < en; x += 3) renk.add(b.getPixel(x, y));
        if (renk.size() < 3) yaz("HATA", isim + ": ekran bomboş görünüyor");
        int bar = 0; View cubuk = null;
        for (View v : hepsi(k, new ArrayList<>())) if (v.getClass().getSimpleName().equals("ActionBarContainer") && v.getHeight() > 0) { int[] p = new int[2]; v.getLocationInWindow(p); bar = p[1] + v.getHeight(); cubuk = v; }
        for (View v : hepsi(k, new ArrayList<>())) {
            if (!(v instanceof TextView) || ((TextView) v).getText().length() == 0 || v.getWidth() == 0) continue;
            TextView t = (TextView) v; int[] p = new int[2]; t.getLocationInWindow(p);
            boolean cubukta = false; for (ViewParent q = t.getParent(); q instanceof View; q = q.getParent()) if (q == cubuk) cubukta = true;
            if (cubuk != null && !cubukta && p[1] < bar - 6) yaz("HATA", isim + ": «" + ad(t) + "» üstteki başlık çubuğunun altında kalıyor");
            if (!kayar(t) && (p[0] < -2 || p[0] + t.getWidth() > en + 2)) yaz("HATA", isim + ": «" + ad(t) + "» ekranın yanından taşıyor");
            if (t.getLayout() != null && t.getEllipsize() == null && !(t instanceof EditText) && t.getLayout().getHeight() > t.getHeight() - t.getPaddingTop() - t.getPaddingBottom() + 6)
                yaz("HATA", isim + ": «" + ad(t) + "» yazısı kutusuna sığmıyor, kesiliyor");
        }
    }

    ActivityController<? extends Activity> ac(Class<? extends Activity> c, Intent i) { ActivityController<? extends Activity> k = Robolectric.buildActivity(c, i); k.setup(); bekle(); return k; }

    @Test(timeout = 240000) @SuppressWarnings("unchecked")
    public void acilir() throws Exception {
        Context x = RuntimeEnvironment.getApplication(); String paket = x.getPackageName();
        Intent i = x.getPackageManager().getLaunchIntentForPackage(paket);
        if (i == null || i.getComponent() == null) { yaz("BILGI", "açılış ekranı (MAIN/LAUNCHER) yok"); return; }
        Class<? extends Activity> c = (Class<? extends Activity>) Class.forName(i.getComponent().getClassName());
        String[][] tur = {{"acilis", "+w360dp-h780dp-port-notnight-xhdpi"}, {"koyu", "+w360dp-h780dp-port-night-xhdpi"}, {"yan", "+w780dp-h360dp-land-notnight-xhdpi"}};
        for (String[] t : tur) {
            RuntimeEnvironment.setQualifiers(t[1]);
            try { ActivityController<? extends Activity> k = ac(c, i); resim(k.get(), t[0]); k.pause().stop().destroy(); }
            catch (Throwable h) { hata("uygulama açılırken kapanıyor (" + t[0] + ")", h, paket); return; }
        }
        RuntimeEnvironment.setQualifiers(tur[0][1]);
        ActivityController<? extends Activity> k = ac(c, i);
        int basilan = 0;
        for (String deger : new String[]{"", "12"}) {
            for (int n = 0; n < 30; n++) {
                Activity a = k.get();
                if (a.isFinishing() || a.isDestroyed()) { k = ac(c, i); a = k.get(); }
                List<View> l = hepsi(a.getWindow().getDecorView(), new ArrayList<>());
                for (View v : l) if (v instanceof EditText && v.isEnabled()) { try { ((EditText) v).setText(deger); } catch (Throwable h) { hata("alana yazınca uygulama kapanıyor", h, paket); } }
                List<View> d = new ArrayList<>();
                for (View v : l) if (v.isClickable() && v.isEnabled() && !(v instanceof EditText)) d.add(v);
                if (n >= d.size()) break;
                View v = d.get(n); String isim = ad(v);
                try { v.performClick(); bekle(); basilan++; }
                catch (Throwable h) {
                    hata("«" + isim + "» düğmesine " + (deger.isEmpty() ? "alanlar boşken" : "alanlarda 12 yazarken") + " basınca uygulama kapanıyor", h, paket);
                    try { k = ac(c, i); } catch (Throwable q) { return; }
                }
            }
        }
        try { resim(k.get(), "kullanim"); } catch (Throwable h) { yaz("BILGI", "kullanım resmi alınamadı: " + neden(h, paket)); }
        try { k.recreate(); bekle(); } catch (Throwable h) { hata("ekran çevrilince uygulama kapanıyor", h, paket); }
        yaz("TAMAM", String.valueOf(basilan));
    }
}
