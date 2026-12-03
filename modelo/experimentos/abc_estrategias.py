"""Ficha 017: estrategias de envío desde el posterior ABC (datos/cache/abc.npz, de nivel_contraste_abc.py).

Todo se elige con la mitad A de los sorteos y se mide en la mitad B (E[MAE privado], 14 perfiles fuera de S).
  S1 envío único Bayes-óptimo: mediana posterior por perfil de la tasa real (óptimo para MAE).
  S2 trío por k-medianas (Lloyd en L1): cada sorteo se asigna al envío que mejor le va; cada envío pasa a ser
     la mediana por perfil de sus sorteos. Arranca del trío de nivel de la ficha 011.
  S3 trío por terciles de T: mediana por perfil dentro de cada tercil del nivel.
  S4 trío por terciles de γ.
Uso: .venv/bin/python modelo/experimentos/abc_estrategias.py
"""
import numpy as np

d = np.load("datos/cache/abc.npz")
T, gam, r, S, f = d["T"], d["gam"], d["r"], d["S"], d["f"]
priv = np.ones_like(r, dtype=bool)
np.put_along_axis(priv, S, False, 1)
A = np.arange(T.size) % 2 == 0


def mae(sub, idx):  # (k × 20) envíos → (sorteos × k) MAE privado
    sub = np.atleast_2d(sub)
    return np.stack([(np.abs(s[None, :] - r[idx]) * priv[idx]).sum(1) / 14 for s in sub], 1)


def mediana_priv(idx):
    rr = np.where(priv[idx], r[idx], np.nan)
    return np.nanmedian(rr, 0)


def informe(nombre, sub):
    print(f"{nombre}: E[min MAE privado] en B {mae(sub, ~A).min(1).mean():.5f}")


informe("ref 3 × v1 a 0.200", 0.2 * f)
informe("ref trío nivel 0.1925/0.200/0.21 (011)", np.stack([L * f for L in (0.1925, 0.2, 0.21)]))
s1 = mediana_priv(A)
informe("S1 único Bayes-óptimo (mediana por perfil)", s1)
print("   S1 / (0.200·f):", np.round(s1 / (0.2 * f), 3).tolist())
sub = np.stack([L * f for L in (0.1925, 0.2, 0.21)])
iA = np.where(A)[0]
for _ in range(15):
    asig = mae(sub, A).argmin(1)
    sub = np.stack([mediana_priv(iA[asig == j]) if (asig == j).sum() > 50 else sub[j] for j in range(3)])
informe("S2 trío k-medianas", sub)
np.save("datos/cache/trio_kmedianas.npy", sub)
for nombre, z in (("S3 trío por terciles de T", T), ("S4 trío por terciles de γ", gam)):
    q = np.quantile(z[A], [1 / 3, 2 / 3])
    grp = np.digitize(z, q)
    informe(nombre, np.stack([mediana_priv(A & (grp == j)) for j in range(3)]))
