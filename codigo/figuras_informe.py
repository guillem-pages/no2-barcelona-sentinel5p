"""Proyecto NO2 Barcelona · figuras del informe (Guillem Pagès, 2026).
Ejecutar desde la carpeta codigo/:  python figuras_informe.py

Figuras del informe: misma tipografía que el PDF (Inter), sin título interno
(el título va en el pie de figura del informe) y a ancho de caja de texto (170 mm)."""
import glob
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager, ticker
from matplotlib.patches import Patch

# Tipografía Inter si está instalada; si no, matplotlib usa la de por defecto
for f in glob.glob("/usr/share/fonts/opentype/inter/Inter-*.otf") + glob.glob("C:/Windows/Fonts/Inter*.ttf"):
    font_manager.fontManager.addfont(f)

A = "../datos/"  # ejecutar desde la carpeta codigo/
INK, INK2, GRID, AX = "#1B2330", "#5B6573", "#E6E8EC", "#B9BEC6"
COL = {"tráfico": "#E0602F", "fondo": "#2874D0", "industrial": "#12936A"}
MM = 1 / 25.4
W = 170 * MM
plt.rcParams.update({
    "font.family": ["Inter", "DejaVu Sans"], "font.size": 8, "axes.edgecolor": AX, "axes.linewidth": 0.7,
    "axes.labelcolor": INK2, "axes.labelsize": 8, "xtick.color": INK2, "ytick.color": INK2,
    "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "savefig.dpi": 400, "figure.dpi": 100, "svg.fonttype": "none",
})
coma = ticker.FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))


def limpiar(ax, grid_axis="y"):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis=grid_axis, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


# ---------------- Figura 1: serie mensual ----------------
d = pd.read_csv(A + "serie_mensual_satelite.csv")
d["fecha"] = pd.to_datetime(d["system:time_start"], format="%b %d, %Y")
S = [("Barcelona centro", "#D9532B"), ("Sabadell", "#2874D0"), ("Sant Cugat", "#12936A"), ("Montseny (fondo rural)", "#8A5CC2")]
fig, ax = plt.subplots(figsize=(W, 78 * MM))
for a, b, lab in (("2024-12-01", "2025-02-01", "Invierno"), ("2025-06-01", "2025-08-01", "Verano")):
    ax.axvspan(pd.Timestamp(a) - pd.Timedelta(days=15), pd.Timestamp(b) + pd.Timedelta(days=15), color="#F2F3F5", lw=0, zorder=0)
    mid = pd.Timestamp(a) + (pd.Timestamp(b) - pd.Timestamp(a)) / 2
    ax.text(mid, 4, lab, ha="center", va="bottom", fontsize=7.5, color=INK2)
for name, c in S:
    ax.plot(d.fecha, d[name], color=c, lw=1.6, marker="o", ms=2.6, zorder=3)
    dy = {"Barcelona centro": 3, "Sabadell": 2, "Sant Cugat": -5, "Montseny (fondo rural)": 0}[name]
    ax.text(d.fecha.iloc[-1] + pd.Timedelta(days=14), d[name].iloc[-1] + dy, name.replace(" (fondo rural)", ""),
            color=c, fontsize=7.8, fontweight="semibold", va="center")
pk = d.loc[d["Barcelona centro"].idxmax()]
ax.annotate("máximo: feb 2025 · 161,6", (pk.fecha, pk["Barcelona centro"]), xytext=(9, 0),
            textcoords="offset points", fontsize=7.3, color=INK, va="center")
ax.set_ylim(0, 175)
ax.set_xlim(pd.Timestamp("2023-12-12"), pd.Timestamp("2026-03-25"))
ax.set_xticks(pd.date_range("2024-01-01", "2025-10-01", freq="3MS"))
M = {1: "ene", 4: "abr", 7: "jul", 10: "oct"}
ax.xaxis.set_major_formatter(ticker.FuncFormatter(
    lambda v, _: (lambda t: f"{M[t.month]}\n{t.year}" if t.month == 1 else M[t.month])(mdates.num2date(v))))
ax.set_ylabel("Columna troposférica de NO₂ (µmol/m²)")
limpiar(ax)
fig.subplots_adjust(left=0.085, right=0.865, top=0.97, bottom=0.15)
fig.savefig("../figuras/fig1_mensual.png")
plt.close(fig)

# ---------------- Figura 2: estaciones ----------------
e = pd.read_csv(A + "estaciones_con_satelite.csv").dropna(subset=["NO2_2025"])
b = e.sort_values("NO2_2025")
fig, ax = plt.subplots(figsize=(W, 150 * MM))
ax.barh(b.nom_estacio, b.NO2_2025, color=[COL[t] for t in b.tipo], height=0.7, zorder=2)
for y, (v, t) in enumerate(zip(b.NO2_2025, b.tipo)):
    ax.text(v + 0.35, y, f"{v:.1f}".replace(".", ","), va="center", fontsize=6.6, color=INK2, zorder=5,
            bbox=dict(boxstyle="square,pad=0.08", fc="white", ec="none"))
for x, ls, lab in ((10, (0, (1, 1.6)), "Guía OMS · 10"), (20, (0, (4, 2)), "Límite UE 2030 · 20"), (40, "-", "Límite UE vigente · 40")):
    ax.axvline(x, color="#3A4250", lw=0.9, ls=ls, zorder=3)
    ax.text(x, len(b) - 0.15, lab, ha="right" if x == 40 else "center", va="bottom", fontsize=7.2, color=INK, clip_on=False)
ax.set_xlim(0, 42)
ax.set_ylim(-0.6, len(b) - 0.25)
ax.set_xticks(range(0, 45, 5))
ax.tick_params(axis="y", length=0, labelsize=7.3, colors=INK)
ax.set_xlabel("NO₂, media anual 2025 (µg/m³)")
limpiar(ax, "x")
ax.spines["left"].set_visible(False)
ax.legend(handles=[Patch(color=COL[k], label=k.capitalize()) for k in ("tráfico", "fondo", "industrial")],
          loc="lower right", bbox_to_anchor=(0.94, 0.0), frameon=True, facecolor="white", edgecolor="none",
          framealpha=1, fontsize=7.5, title="Tipo de estación", title_fontsize=7.5, handlelength=1.1,
          borderaxespad=0.4)
fig.subplots_adjust(left=0.30, right=0.975, top=0.955, bottom=0.085)
fig.savefig("../figuras/fig2_estaciones.png")
plt.close(fig)

# ---------------- Figura 3: dispersión ----------------
s = e.dropna(subset=["SAT_1"])
x, y = s.SAT_1.values, s.NO2_2025.values
r = np.corrcoef(x, y)[0, 1]
m, c = np.polyfit(x, y, 1)
fig, ax = plt.subplots(figsize=(W, 100 * MM))
xx = np.array([35, 89])
ax.plot(xx, m * xx + c, color="#2B3340", lw=1.1, zorder=2)
ax.text(40.5, m * 40.5 + c - 0.9, "recta de ajuste", fontsize=7, color=INK2, ha="left", va="top", rotation=16.5,
        rotation_mode="anchor")
for t in ("fondo", "tráfico", "industrial"):
    q = s[s.tipo == t]
    ax.scatter(q.SAT_1, q.NO2_2025, s=30, color=COL[t], edgecolor="white", lw=0.9, zorder=3, label=t.capitalize())
LAB = {"Barcelona (Eixample)": ("Eixample", (7, 5), "left"),
       "Mollet del Vallès": ("Mollet del Vallès", (-9, 8), "right"),
       "Sant Andreu de la Barca": ("Sant Andreu de la Barca", (-8, 6), "right"),
       "Terrassa": ("Terrassa", (-8, 4), "right"),
       "Barcelona (Observatori Fabra)": ("Observatori Fabra", (-8, -4), "right"),
       "Barcelona (Palau Reial)": ("Palau Reial", (8, -7), "left"),
       "Montseny (La Castanya)": ("Montseny", (7, 3), "left"),
       "Gavà": ("Gavà", (-8, -3), "right")}
for _, p in s.iterrows():
    if p.nom_estacio in LAB:
        txt, off, ha = LAB[p.nom_estacio]
        ax.annotate(txt, (p.SAT_1, p.NO2_2025), xytext=off, textcoords="offset points", ha=ha, va="center",
                    fontsize=7.3, color=INK,
                    arrowprops=dict(arrowstyle="-", color="#9AA1AB", lw=0.5, shrinkA=0, shrinkB=3.5))
ax.text(0.015, 0.97, f"r = {r:.2f}   ·   R² = {r*r:.2f}   ·   n = {len(s)}".replace(".", ","),
        transform=ax.transAxes, fontsize=8.2, va="top", color=INK, fontweight="semibold")
ax.text(0.015, 0.905, f"y = {m:.2f} x − {abs(c):.1f}".replace(".", ","), transform=ax.transAxes, fontsize=7.5,
        va="top", color=INK2)
ax.set_xlim(35, 89)
ax.set_ylim(0, 33)
ax.set_xlabel("Satélite: columna troposférica de NO₂ en el píxel de la estación, 2025 (µmol/m²)")
ax.set_ylabel("Estación: NO₂ en superficie, 2025 (µg/m³)")
limpiar(ax, "both")
ax.legend(loc="lower right", frameon=False, fontsize=7.5, title="Tipo de estación", title_fontsize=7.5,
          handletextpad=0.3, borderaxespad=0.2)
fig.subplots_adjust(left=0.08, right=0.985, top=0.98, bottom=0.12)
fig.savefig("../figuras/fig3_dispersion.png")
plt.close(fig)
print(round(r, 3), round(m, 3), round(c, 2))
