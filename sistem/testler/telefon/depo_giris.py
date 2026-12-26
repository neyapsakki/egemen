"""Yalnız Depo bölümü: uygulama içinden giriş, yeniden açınca parola sormaması, görünüm değişince notun açık kalması."""
import os
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "defter_test.py"); k = open(P, encoding="utf-8").read(); a = k.index("    # ---- Depo'dan gelir, telefonda"); b = k.index("    # ---- Depo bölümü")
exec(compile(k[:a] + k[b:], P, "exec"), {"__file__": P, "__name__": "__main__"})
