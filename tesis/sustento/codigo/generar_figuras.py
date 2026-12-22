"""Genera las figuras de sustento del proyecto de tesis de Daisy Quelca (DoRA y riesgo académico).

Todas las figuras son conceptuales, normativas o de datos verificados. Las que usan valores
hipotéticos lo indican en su nota. Salida: PNG a 300 ppp y SVG en ../figuras.
Uso: python generar_figuras.py
"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = Path(__file__).resolve().parent.parent / "figuras"
OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 9, "axes.edgecolor": "black",
                     "axes.linewidth": 0.8, "savefig.bbox": "tight"})
G1, G2, G3 = "#f2f2f2", "#d0d0d0", "#8c8c8c"


def guardar(fig, nombre):
    for ext, kw in (("png", {"dpi": 300}), ("svg", {})):
        fig.savefig(OUT / f"{nombre}.{ext}", **kw)
    plt.close(fig)


def caja(ax, x, y, w, h, texto, fondo=G1, borde="black", estilo="-", fs=8.5, negrita=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                                fc=fondo, ec=borde, lw=0.9, ls=estilo))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs,
            fontweight="bold" if negrita else "normal", wrap=True)


def flecha(ax, x1, y1, x2, y2, estilo="-"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color="black", ls=estilo))


def lienzo(w=7, h=4):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    return fig, ax


# Figura 1. Marco normativo del riesgo académico
fig, ax = lienzo(7, 4.2)
niveles = [
    ("Ley N.° 30220 (2014), art. 102\nMatrícula condicionada: separación por 3.ª desaprobación,\nretiro definitivo por 4.ª", 0.80),
    ("Estatuto UNA 2023, arts. 40, 255.4 y 264\nNota mínima aprobatoria 11; escala 0 a 20; tutoría obligatoria\ndesde la 2.ª desaprobación", 0.60),
    ("Reglamento de Evaluación del Aprendizaje 2021 (RR 2359-2021-R-UNA)\nArts. 28, 29, 31, 36 y 37: escala cualitativa, inasistencia = 00,\nredondeo, aprobación con 11 o más", 0.40),
    ("Reglamento de Matrícula 2025 (RR 0974-2025-R-UNA)\nArts. 44 a 47: observado (1.ª y 2.ª desaprobación),\nriesgo académico (3.ª y 4.ª matrícula)", 0.20),
]
for t, y in niveles:
    caja(ax, 0.01, y - 0.075, 0.62, 0.16, t, fondo=G1, fs=6.8)
for (_, y1), (_, y2) in zip(niveles[:-1], niveles[1:]):
    flecha(ax, 0.32, y1 - 0.075, 0.32, y2 + 0.08)
caja(ax, 0.68, 0.36, 0.30, 0.30,
     "Decisión metodológica\nde la investigación\n\nRiesgo académico temprano:\ndesaprobar al menos un curso\nen el periodo siguiente\nal registro de la ficha",
     fondo="white", estilo="--", fs=7.5)
flecha(ax, 0.63, 0.40, 0.68, 0.48, "--"); flecha(ax, 0.63, 0.60, 0.68, 0.56, "--")
ax.text(0.03, 0.02, "Línea continua: disposición normativa. Línea discontinua: decisión metodológica propia.", fontsize=7, style="italic")
guardar(fig, "Figura_01_marco_normativo")

# Figura 2. Escala oficial de evaluación
fig, ax = plt.subplots(figsize=(7, 1.9))
tramos = [(0, 10.5, "Deficiente\n0 a 10\nNo logra el aprendizaje", G3),
          (10.5, 13.5, "Regular\n11 a 13\nEn proceso", G2),
          (13.5, 16.5, "Bueno\n14 a 16\nAceptable", G1),
          (16.5, 20.5, "Excelente\n17 a 20\nEficaz", "white")]
for a, b, t, c in tramos:
    ax.add_patch(Rectangle((a, 0), b - a, 1, fc=c, ec="black", lw=0.8))
    ax.text((a + b) / 2, 0.5, t, ha="center", va="center", fontsize=7.5)
ax.axvline(10.5, color="black", lw=2)
ax.annotate("Umbral aprobatorio: 11", xy=(10.5, 1.0), xytext=(10.5, 1.35), ha="center", fontsize=8,
            arrowprops=dict(arrowstyle="-|>", lw=0.8))
ax.set_xlim(-0.5, 20.5); ax.set_ylim(0, 1.6); ax.set_yticks([])
ax.set_xticks(range(0, 21, 2)); ax.set_xlabel("Calificación vigesimal")
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
guardar(fig, "Figura_02_escala_evaluacion")

# Figura 3. Evolución conceptual de las dificultades académicas
fig, ax = lienzo(7.2, 2.8)
estados = ["Regular\n(invicto)", "Observado\n1.ª y 2.ª\ndesaprobación", "Riesgo académico\n3.ª y 4.ª\nmatrícula", "Separación\ntemporal\n(3.ª desaprob.)", "Retiro\ndefinitivo\n(4.ª desaprob.)"]
xs = np.linspace(0.02, 0.82, 5)
for i, (x, t) in enumerate(zip(xs, estados)):
    caja(ax, x, 0.40, 0.16, 0.30, t, fondo=[ "white", G1, G2, G2, G3][i], fs=7.5)
    if i:
        flecha(ax, xs[i - 1] + 0.16, 0.55, x, 0.55)
ax.annotate("Punto de intervención\ndel modelo predictivo", xy=(0.10, 0.40), xytext=(0.20, 0.08), fontsize=7.5,
            ha="center", arrowprops=dict(arrowstyle="-|>", lw=0.9))
ax.text(0.5, 0.92, "No todo estudiante que desaprueba avanza a las condiciones siguientes", ha="center", fontsize=7.5, style="italic")
guardar(fig, "Figura_03_evolucion_dificultades")

# Figura 4. Situación académica UNA 2023-II (Escobar-Mamani y Cuentas, 2024)
fig, axs = plt.subplots(1, 2, figsize=(7, 2.6))
axs[0].bar(["En riesgo\nacadémico", "Sin riesgo\nacadémico"], [1690, 18435 - 1690], color=[G3, G2], edgecolor="black", lw=0.7)
for i, v in enumerate([1690, 18435 - 1690]):
    axs[0].text(i, v + 300, f"{v:,}".replace(",", " "), ha="center", fontsize=8)
axs[0].set_ylabel("Estudiantes"); axs[0].set_title("Matriculados 2023-II: 18 435", fontsize=8.5)
axs[0].set_ylim(0, 19000)
axs[1].barh(["Mujeres", "Varones"], [19.94, 80.06], color=[G2, G3], edgecolor="black", lw=0.7)
for i, v in enumerate([19.94, 80.06]):
    axs[1].text(v + 1, i, f"{v:.2f} %", va="center", fontsize=8)
axs[1].set_xlim(0, 100); axs[1].set_xlabel("Porcentaje de los 1 690 en riesgo")
axs[1].set_title("Distribución por sexo del riesgo académico", fontsize=8.5)
for a in axs:
    for s in ("top", "right"): a.spines[s].set_visible(False)
guardar(fig, "Figura_04_situacion_UNA_2023II")

# Figura 5. Comparación de criterios con estudiantes hipotéticos
ejemplos = {"Estudiante A": ([14, 15, 13, 16], [4, 3, 4, 3]),
            "Estudiante B": ([15, 16, 9, 14], [4, 4, 2, 3]),
            "Estudiante C": ([8, 10, 12, 9], [4, 3, 4, 3])}
fig, ax = plt.subplots(figsize=(7, 2.6))
filas = []
for nombre, (notas, cred) in ejemplos.items():
    pps = np.dot(notas, cred) / sum(cred)
    filas.append([nombre, " ".join(map(str, notas)), f"{pps:.2f}", "Sí" if min(notas) < 11 else "No", "Sí" if pps < 11 else "No"])
tab = ax.table(cellText=filas, colLabels=["Caso", "Notas finales", "PPS", "Desenlace principal\n(algún curso < 11)", "Desenlace secundario\n(PPS < 11)"],
               loc="center", cellLoc="center", colWidths=[0.16, 0.18, 0.1, 0.28, 0.28])
tab.auto_set_font_size(False); tab.set_fontsize(8); tab.scale(1, 1.9)
for (r, c), cell in tab.get_celld().items():
    cell.set_edgecolor("black"); cell.set_linewidth(0.6)
    if r == 0: cell.set_facecolor(G2)
ax.axis("off")
ax.text(0.5, 0.02, "Valores hipotéticos e ilustrativos. B tiene un curso desaprobado con PPS aprobatorio; todo PPS < 11 implica algún curso < 11.",
        ha="center", fontsize=7, style="italic", transform=ax.transAxes)
guardar(fig, "Figura_05_comparacion_criterios")

# Figura 6. Diagrama temporal de predicción
fig, ax = lienzo(7, 2.4)
ax.add_patch(Rectangle((0.03, 0.45), 0.45, 0.2, fc=G1, ec="black"))
ax.text(0.255, 0.55, "Información disponible:\ndatos de la ficha socioeconómica", ha="center", va="center", fontsize=7.5)
ax.add_patch(Rectangle((0.52, 0.45), 0.45, 0.2, fc=G3, ec="black", hatch="//"))
ax.text(0.745, 0.55, "Periodo objetivo t+1: notas finales\n(solo para construir el desenlace)", ha="center", va="center", fontsize=7.5,
        bbox=dict(fc="white", ec="none", pad=1))
ax.axvline(0.50, ymin=0.25, ymax=0.85, color="black", lw=1.5)
ax.text(0.50, 0.90, "Corte: registro de la ficha\n= momento de la predicción", ha="center", fontsize=7.5)
flecha(ax, 0.03, 0.30, 0.97, 0.30); ax.text(0.97, 0.22, "tiempo", ha="right", fontsize=7.5)
ax.text(0.745, 0.12, "Desenlace observado al cierre de t+1", ha="center", fontsize=7.5)
ax.text(0.255, 0.12, "Historial previo excluido de los predictores", ha="center", fontsize=7.5, style="italic")
guardar(fig, "Figura_06_diagrama_temporal")

# Figura 7. Ajuste fino completo, LoRA y DoRA
fig, axs = plt.subplots(1, 3, figsize=(7.4, 2.8))
for a in axs: a.set_xlim(0, 1); a.set_ylim(0, 1); a.axis("off")
a = axs[0]; a.set_title("Ajuste fino completo", fontsize=8.5)
caja(a, 0.25, 0.3, 0.5, 0.45, "W\n(d × k)\nentrenable", fondo=G3, fs=8)
a.text(0.5, 0.12, "Parámetros: d·k", ha="center", fontsize=7.5)
a = axs[1]; a.set_title("LoRA (Hu et al., 2022)", fontsize=8.5)
caja(a, 0.05, 0.3, 0.38, 0.45, "W₀\ncongelada", fondo="white", fs=8)
caja(a, 0.55, 0.55, 0.40, 0.18, "B (d × r)", fondo=G3, fs=7.5)
caja(a, 0.55, 0.30, 0.40, 0.18, "A (r × k)", fondo=G3, fs=7.5)
a.text(0.5, 0.12, "W′ = W₀ + BA\nParámetros: r(d + k)", ha="center", fontsize=7.5)
a = axs[2]; a.set_title("DoRA (Liu et al., 2024)", fontsize=8.5)
caja(a, 0.03, 0.55, 0.42, 0.18, "Magnitud m\n(1 × k)", fondo=G3, fs=7.5)
caja(a, 0.03, 0.30, 0.42, 0.18, "Dirección\nW₀ + BA", fondo=G2, fs=7.5)
caja(a, 0.55, 0.30, 0.40, 0.43, "W′ = m ·\n(W₀ + BA) /\n‖W₀ + BA‖c", fondo="white", fs=7.5)
a.text(0.5, 0.12, "Parámetros: r(d + k) + k", ha="center", fontsize=7.5)
fig.text(0.5, -0.02, "Gris oscuro: parámetros entrenables. Blanco: pesos congelados.", ha="center", fontsize=7, style="italic")
guardar(fig, "Figura_07_arquitectura_ajuste_fino")

# Figura 8. Arquitectura general de la solución
fig, ax = lienzo(7.2, 3.2)
cols = [("Fuentes\ninstitucionales", ["Ficha\nsocioeconómica", "Historial\nacadémico", "Registro de\nbeneficios"]),
        ("Preparación", ["Seudonimización", "Limpieza e\nimputación", "Panel estudiante\npor periodo"]),
        ("Modelado", ["Perfiles por\nagrupamiento", "TabPFN + DoRA\ny 8 comparadores", "Valores de\nShapley"]),
        ("Salida", ["Probabilidad\nde riesgo", "Matriz de\npriorización", "Evaluación y\nequidad"])]
for j, (tit, items) in enumerate(cols):
    x = 0.02 + j * 0.25
    ax.text(x + 0.1, 0.95, tit, ha="center", fontsize=8.5, fontweight="bold")
    for i, it in enumerate(items):
        caja(ax, x, 0.66 - i * 0.29, 0.20, 0.2, it, fondo=[G1, G1, G2, "white"][j], fs=7.5)
    if j:
        flecha(ax, x - 0.05, 0.47, x, 0.47)
guardar(fig, "Figura_08_arquitectura_solucion")

# Figura 9. Flujo metodológico experimental
pasos = ["Obtención autorizada de datos", "Integración y seudonimización", "Auditoría de calidad y limpieza",
         "Definición de cohorte y desenlace", "Predictores disponibles al corte", "Validación cruzada anidada",
         "Nueve condiciones con igual presupuesto", "Evaluación, calibración y equidad", "No inferioridad y sensibilidad",
         "Shapley y priorización", "Documentación reproducible"]
fig, ax = lienzo(7, 4.6)
for i, p in enumerate(pasos):
    col, fila = divmod(i, 6)
    x = 0.06 + col * 0.48; y = 0.86 - fila * 0.155
    caja(ax, x, y, 0.40, 0.11, f"{i + 1}. {p}", fondo=G1 if i % 2 == 0 else "white", fs=7.5)
    if fila < 5 and i + 1 < len(pasos) and (i + 1) // 6 == col:
        flecha(ax, x + 0.20, y, x + 0.20, y - 0.045)
ax.text(0.5, 0.02, "Los pasos 1 a 6 continúan en la columna derecha (pasos 7 a 11).", ha="center", fontsize=7, style="italic")
guardar(fig, "Figura_09_flujo_metodologico")

# Figura 10. Validación cruzada anidada
fig, ax = lienzo(7, 3)
for i in range(5):
    y = 0.80 - i * 0.14
    for j in range(5):
        ax.add_patch(Rectangle((0.10 + j * 0.10, y), 0.10, 0.10, fc=G3 if j == i else G1, ec="black", lw=0.6))
    ax.text(0.06, y + 0.05, f"E{i + 1}", ha="center", va="center", fontsize=7.5)
ax.text(0.35, 0.95, "Ciclo externo: 5 particiones estratificadas × 3 repeticiones", ha="center", fontsize=8)
for j in range(3):
    ax.add_patch(Rectangle((0.70 + j * 0.08, 0.62), 0.08, 0.10, fc=G2 if j == 0 else "white", ec="black", lw=0.6))
ax.text(0.82, 0.78, "Ciclo interno: 3 particiones\n30 configuraciones por condición", ha="center", fontsize=7.5)
flecha(ax, 0.60, 0.85, 0.70, 0.70)
ax.text(0.5, 0.06, "Gris oscuro: partición de prueba externa. El preprocesamiento se ajusta solo con entrenamiento.", ha="center", fontsize=7, style="italic")
guardar(fig, "Figura_10_validacion_anidada")

# Figura 11. Curva de precisión y exhaustividad conceptual
r = np.linspace(0, 1, 200)
fig, ax = plt.subplots(figsize=(4.2, 3.2))
ax.plot(r, 1 - 0.75 * r ** 2.2, color="black", lw=1.4, label="Clasificador hipotético")
ax.axhline(0.20, color=G3, ls="--", lw=1.1, label="Azar = prevalencia (0.20)")
ax.fill_between(r, 0, 1 - 0.75 * r ** 2.2, color=G1)
ax.set_xlabel("Exhaustividad (sensibilidad)"); ax.set_ylabel("Precisión")
ax.set_xlim(0, 1); ax.set_ylim(0, 1.02); ax.legend(fontsize=7, frameon=False, loc="lower left")
ax.text(0.5, 0.55, "AP ≈ área\nbajo la curva", ha="center", fontsize=8)
for s in ("top", "right"): ax.spines[s].set_visible(False)
guardar(fig, "Figura_11_curva_precision_exhaustividad")

# Figura 12. Prueba de no inferioridad (diferencias hipotéticas)
esc = [("Superioridad", 0.030, 0.010, 0.050), ("No inferioridad", -0.010, -0.035, 0.015),
       ("Inconcluso", -0.030, -0.070, 0.010), ("Inferioridad", -0.090, -0.120, -0.060)]
fig, ax = plt.subplots(figsize=(6, 2.8))
for i, (t, m, lo, hi) in enumerate(esc[::-1]):
    ax.errorbar(m, i, xerr=[[m - lo], [hi - m]], fmt="s", color="black", capsize=3, ms=4)
ax.set_yticks(range(4)); ax.set_yticklabels([e[0] for e in esc[::-1]])
ax.axvline(0, color="black", lw=0.8); ax.axvline(-0.05, color="black", ls="--", lw=0.9)
ax.text(-0.05, 3.55, "−δ = −0.05", ha="center", fontsize=7.5); ax.text(0, 3.55, "0", ha="center", fontsize=7.5)
ax.set_xlabel("D = AP(DoRA) − AP(comparador), IC bilateral 95 %"); ax.set_ylim(-0.5, 3.8)
for s in ("top", "right"): ax.spines[s].set_visible(False)
guardar(fig, "Figura_12_no_inferioridad")

# Figura 13. Sensibilidad al margen
fig, ax = plt.subplots(figsize=(6, 2.4))
lo, hi = -0.035, 0.015
ax.errorbar((lo + hi) / 2, 0, xerr=[[(hi - lo) / 2], [(hi - lo) / 2]], fmt="s", color="black", capsize=3)
for d, est in ((0.01, ":"), (0.03, "-."), (0.05, "--")):
    ax.axvline(-d, color="black", ls=est, lw=0.9); ax.text(-d, 0.55, f"−{d:.2f}", ha="center", fontsize=7.5)
ax.axvline(0, color="black", lw=0.8)
ax.set_yticks([]); ax.set_ylim(-0.5, 0.75); ax.set_xlabel("D (intervalo hipotético)")
fig.text(0.5, -0.16, "Valores ilustrativos: no inferior con δ = 0.05; inconcluso con δ = 0.03 y 0.01", fontsize=7, style="italic", ha="center")
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
guardar(fig, "Figura_13_sensibilidad_margen")

# Figura 14. Plantilla de eficiencia computacional (sin resultados)
fig, ax = plt.subplots(figsize=(7, 2.6)); ax.axis("off")
conds = ["Ajuste fino completo", "LoRA", "DoRA", "Mejor ensamble"]
tab = ax.table(cellText=[[c, "", "", "", "", ""] for c in conds],
               colLabels=["Condición", "Parámetros\nentrenables", "Tiempo de\nentrenamiento", "Memoria GPU\nmáxima", "Tiempo de\ninferencia", "AP"],
               loc="center", cellLoc="center", colWidths=[0.22, 0.15, 0.15, 0.15, 0.15, 0.1])
tab.auto_set_font_size(False); tab.set_fontsize(8); tab.scale(1, 1.8)
for (rr, c), cell in tab.get_celld().items():
    cell.set_edgecolor("black"); cell.set_linewidth(0.6)
    if rr == 0: cell.set_facecolor(G2)
ax.text(0.5, 0.02, "Plantilla vacía: se llenará con los registros de ejecución del experimento.", ha="center", fontsize=7, style="italic", transform=ax.transAxes)
guardar(fig, "Figura_14_plantilla_eficiencia")

# Figura 15. Esquema de operacionalización
fig, ax = lienzo(7, 3)
caja(ax, 0.02, 0.55, 0.26, 0.35, "Vulnerabilidad\nsocioeconómica\n(5 dimensiones\nde la ficha)", fondo=G1, fs=7.5)
caja(ax, 0.02, 0.10, 0.26, 0.30, "Estrategia de modelado\n(9 condiciones)", fondo="white", fs=7.5)
caja(ax, 0.38, 0.35, 0.24, 0.35, "Modelo predictivo\n(asociación, no causalidad)", fondo=G2, fs=7.5)
caja(ax, 0.72, 0.60, 0.26, 0.30, "Riesgo académico temprano\n(desenlace principal)\ny PPS < 11 (secundario)", fondo=G1, fs=7.5)
caja(ax, 0.72, 0.12, 0.26, 0.30, "Desempeño (AP, F1, ROC,\nBrier) y costo computacional", fondo="white", fs=7.5)
flecha(ax, 0.28, 0.72, 0.38, 0.58); flecha(ax, 0.28, 0.25, 0.38, 0.45)
flecha(ax, 0.62, 0.58, 0.72, 0.72); flecha(ax, 0.62, 0.45, 0.72, 0.28)
ax.text(0.15, 0.97, "Nivel sustantivo", ha="center", fontsize=8, fontweight="bold")
ax.text(0.15, 0.45, "Nivel experimental", ha="center", fontsize=8, fontweight="bold")
guardar(fig, "Figura_15_operacionalizacion")
print("figuras generadas en", OUT)
