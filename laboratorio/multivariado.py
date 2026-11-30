"""E3 · Mapa multivariado: perfiles climaticos de costa, valle y sierra.

Decisiones (24/30-nov-2026, propuestas por Claude y pendientes de confirmar por la estudiante):
- Unidad de analisis: municipio-mes (solo meses completos de la capa Oro).
- Variables (7): lluvia total, dias de lluvia, temperatura maxima y minima, viento maximo, radiacion y
  evapotranspiracion.
- Grupos: las tres zonas del proyecto (costa, valle, sierra).
Usa solo numpy, pandas, scipy y matplotlib (ya estan en requirements.txt), asi que corre en cualquier computadora.

Uso: python -m laboratorio.multivariado
Escribe docs/E3/multivariado.md, docs/E3/figuras/*.png, docs/E3/multivariado.json y data/oro/pca_*.csv
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parent.parent
ORO = RAIZ / "data" / "oro" / "clima_municipio_mes.csv"
SALIDA = RAIZ / "docs" / "E3"
FIGURAS = SALIDA / "figuras"
VARIABLES = {
    "lluvia_total_mm": "lluvia total (mm)",
    "dias_lluvia": "dias con lluvia",
    "tmax_media_c": "temp. maxima (C)",
    "tmin_media_c": "temp. minima (C)",
    "viento_max_medio_kmh": "viento maximo (km/h)",
    "radiacion_media_mj_m2": "radiacion (MJ/m2)",
    "et0_total_mm": "evapotranspiracion (mm)",
}
ZONAS = ["costa", "valle", "sierra"]
COLORES = {"costa": "#1f77b4", "valle": "#2ca02c", "sierra": "#d62728"}


# ---------------- Calculos (funciones puras, con pruebas) ----------------

def cargar(ruta=ORO):
    oro = pd.read_csv(ruta)
    return oro[oro["mes_completo"]].dropna(subset=list(VARIABLES)).reset_index(drop=True)


def mardia(X):
    """Prueba de normalidad multivariada de Mardia: asimetria y curtosis con sus p-valores."""
    X = np.asarray(X, float)
    n, p = X.shape
    Z = X - X.mean(axis=0)
    S = np.cov(Z, rowvar=False, bias=True)
    D = Z @ np.linalg.inv(S) @ Z.T
    b1 = (D**3).sum() / n**2
    b2 = (np.diag(D) ** 2).mean()
    est_asim = n * b1 / 6
    gl = p * (p + 1) * (p + 2) / 6
    est_curt = (b2 - p * (p + 2)) / np.sqrt(8 * p * (p + 2) / n)
    return {"asimetria": float(b1), "chi2": float(est_asim), "gl": float(gl),
            "p_asimetria": float(stats.chi2.sf(est_asim, gl)),
            "curtosis": float(b2), "z": float(est_curt), "p_curtosis": float(2 * stats.norm.sf(abs(est_curt)))}


def distancias_mahalanobis(X):
    X = np.asarray(X, float)
    Z = X - X.mean(axis=0)
    S_inv = np.linalg.inv(np.cov(Z, rowvar=False))
    return np.einsum("ij,jk,ik->i", Z, S_inv, Z)


def pca(X):
    """PCA sobre variables estandarizadas (z-score). Devuelve varianza explicada, cargas y puntajes."""
    X = np.asarray(X, float)
    Z = (X - X.mean(axis=0)) / X.std(axis=0, ddof=1)
    R = np.corrcoef(Z, rowvar=False)
    valores, vectores = np.linalg.eigh(R)
    orden = np.argsort(valores)[::-1]
    valores, vectores = valores[orden], vectores[:, orden]
    # signo fijo para que el resultado sea reproducible: la carga mas grande de cada componente es positiva
    signos = np.sign(vectores[np.abs(vectores).argmax(axis=0), range(vectores.shape[1])])
    vectores = vectores * signos
    return {"valores": valores, "explicada": valores / valores.sum(), "cargas": vectores, "puntajes": Z @ vectores}


def manova(X, grupos):
    """MANOVA de una via: lambda de Wilks y traza de Pillai, con su aproximacion F."""
    X = np.asarray(X, float)
    grupos = np.asarray(grupos)
    niveles = pd.unique(grupos)
    n, p = X.shape
    g = len(niveles)
    media = X.mean(axis=0)
    E = np.zeros((p, p))
    H = np.zeros((p, p))
    for nivel in niveles:
        Xg = X[grupos == nivel]
        dif = Xg - Xg.mean(axis=0)
        E += dif.T @ dif
        d = (Xg.mean(axis=0) - media)[:, None]
        H += len(Xg) * (d @ d.T)
    wilks = np.linalg.det(E) / np.linalg.det(E + H)
    pillai = np.trace(H @ np.linalg.inv(H + E))
    # Wilks: transformacion de Rao
    a = n - g - (p - g + 2) / 2
    b = np.sqrt((p**2 * (g - 1) ** 2 - 4) / (p**2 + (g - 1) ** 2 - 5)) if p**2 + (g - 1) ** 2 - 5 > 0 else 1
    c = (p * (g - 1) - 2) / 2
    gl1_w = p * (g - 1)
    gl2_w = a * b - c
    f_w = (1 - wilks ** (1 / b)) / (wilks ** (1 / b)) * gl2_w / gl1_w
    # Pillai
    s = min(p, g - 1)
    m = (abs(p - (g - 1)) - 1) / 2
    nn = (n - g - p - 1) / 2
    gl1_p = s * (2 * m + s + 1)
    gl2_p = s * (2 * nn + s + 1)
    f_p = (2 * nn + s + 1) / (2 * m + s + 1) * pillai / (s - pillai)
    return {
        "n": int(n), "p": int(p), "g": int(g),
        "wilks": float(wilks), "F_wilks": float(f_w), "gl_wilks": (float(gl1_w), float(gl2_w)),
        "p_wilks": float(stats.f.sf(f_w, gl1_w, gl2_w)),
        "pillai": float(pillai), "F_pillai": float(f_p), "gl_pillai": (float(gl1_p), float(gl2_p)),
        "p_pillai": float(stats.f.sf(f_p, gl1_p, gl2_p)),
    }


def box_m(X, grupos):
    """Prueba M de Box (igualdad de matrices de covarianza entre grupos), aproximacion chi-cuadrada."""
    X = np.asarray(X, float)
    grupos = np.asarray(grupos)
    niveles = pd.unique(grupos)
    p, g = X.shape[1], len(niveles)
    covs, ns = [], []
    for nivel in niveles:
        Xg = X[grupos == nivel]
        covs.append(np.cov(Xg, rowvar=False))
        ns.append(len(Xg))
    ns = np.array(ns)
    N = ns.sum()
    S_p = sum((ni - 1) * Si for ni, Si in zip(ns, covs)) / (N - g)
    M = (N - g) * np.log(np.linalg.det(S_p)) - sum((ni - 1) * np.log(np.linalg.det(Si)) for ni, Si in zip(ns, covs))
    c1 = (sum(1 / (ns - 1)) - 1 / (N - g)) * (2 * p**2 + 3 * p - 1) / (6 * (p + 1) * (g - 1))
    chi2 = M * (1 - c1)
    gl = p * (p + 1) * (g - 1) / 2
    return {"M": float(M), "chi2": float(chi2), "gl": float(gl), "p": float(stats.chi2.sf(chi2, gl))}


def nombrar_componente(cargas_col, nombres):
    """Las dos variables con mayor carga (en valor absoluto) y su signo."""
    orden = np.argsort(np.abs(cargas_col))[::-1][:3]
    return ", ".join(f"{nombres[i]} ({'+' if cargas_col[i] > 0 else '-'})" for i in orden)


# ---------------- Programa principal ----------------

def main():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIGURAS.mkdir(parents=True, exist_ok=True)
    df = cargar()
    cols = list(VARIABLES)
    X = df[cols].to_numpy(float)
    r = {"n": len(df), "variables": cols, "municipios": int(df["municipio"].nunique()),
         "meses": f"{df['mes'].min()} a {df['mes'].max()}", "n_por_zona": df["zona"].value_counts().to_dict()}

    # 1. Matriz multivariada
    cov = df[cols].cov().round(2)
    corr = df[cols].corr().round(2)
    cov.to_csv(SALIDA / "covarianzas.csv")
    corr.to_csv(SALIDA / "correlaciones.csv")
    fig, eje = plt.subplots(figsize=(8, 6.5))
    im = eje.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    eje.set_xticks(range(len(cols)), [VARIABLES[c] for c in cols], rotation=45, ha="right")
    eje.set_yticks(range(len(cols)), [VARIABLES[c] for c in cols])
    for i in range(len(cols)):
        for j in range(len(cols)):
            eje.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
    fig.colorbar(im)
    eje.set_title("Correlaciones entre variables (municipio-mes)")
    fig.tight_layout()
    fig.savefig(FIGURAS / "correlaciones.png", dpi=120)
    plt.close(fig)

    # 2. Normalidad multivariada
    r["mardia"] = mardia(X)
    d2 = np.sort(distancias_mahalanobis(X))
    teoricos = stats.chi2.ppf((np.arange(1, len(d2) + 1) - 0.5) / len(d2), df=len(cols))
    fig, eje = plt.subplots(figsize=(6, 6))
    eje.scatter(teoricos, d2, s=8)
    lim = max(teoricos.max(), d2.max())
    eje.plot([0, lim], [0, lim], color="black", linewidth=0.8)
    eje.set_xlabel(f"cuantiles chi-cuadrada ({len(cols)} gl)")
    eje.set_ylabel("distancia de Mahalanobis al cuadrado")
    eje.set_title("Q-Q de distancias de Mahalanobis")
    fig.tight_layout()
    fig.savefig(FIGURAS / "qq_mahalanobis.png", dpi=120)
    plt.close(fig)

    # 3. PCA estandarizado
    res = pca(X)
    nombres = [VARIABLES[c] for c in cols]
    r["pca_explicada"] = [round(float(v) * 100, 1) for v in res["explicada"]]
    r["pca_valores_propios"] = [round(float(v), 3) for v in res["valores"]]
    r["n_componentes_kaiser"] = int((res["valores"] > 1).sum())
    cargas = pd.DataFrame(res["cargas"][:, :3], index=cols, columns=["PC1", "PC2", "PC3"]).round(3)
    cargas.to_csv(SALIDA / "cargas_pca.csv")
    r["cargas"] = cargas.to_dict(orient="index")
    r["pc_descripcion"] = {f"PC{k + 1}": nombrar_componente(res["cargas"][:, k], nombres) for k in range(3)}

    fig, eje = plt.subplots(figsize=(7, 4))
    k = np.arange(1, len(cols) + 1)
    eje.bar(k, res["explicada"] * 100, label="varianza explicada (%)")
    eje.plot(k, np.cumsum(res["explicada"]) * 100, color="black", marker="o", label="acumulada (%)")
    eje.axhline(100 / len(cols), color="gray", linestyle="--", linewidth=0.8, label="criterio de Kaiser")
    eje.set_xlabel("componente")
    eje.set_ylabel("%")
    eje.set_title("Grafica de sedimentacion")
    eje.legend()
    fig.tight_layout()
    fig.savefig(FIGURAS / "sedimentacion.png", dpi=120)
    plt.close(fig)

    puntajes = df[["municipio", "zona", "mes", "temporada"]].copy()
    puntajes["PC1"] = res["puntajes"][:, 0].round(3)
    puntajes["PC2"] = res["puntajes"][:, 1].round(3)
    puntajes.to_csv(RAIZ / "data" / "oro" / "pca_municipio_mes.csv", index=False)
    centroides = puntajes.groupby(["municipio", "zona"])[["PC1", "PC2"]].mean().round(3).reset_index()
    centroides.to_csv(RAIZ / "data" / "oro" / "pca_municipios.csv", index=False)
    r["centroides_zona"] = puntajes.groupby("zona")[["PC1", "PC2"]].mean().round(2).to_dict(orient="index")
    zt = puntajes.groupby(["zona", "temporada"])[["PC1", "PC2"]].mean().round(2)
    r["centroides_zona_temporada"] = {f"{z} / {t}": v for (z, t), v in zt.to_dict(orient="index").items()}
    puntajes["mes_num"] = puntajes["mes"].str[5:].astype(int)
    r["pc_por_mes"] = puntajes.groupby("mes_num")[["PC1", "PC2"]].mean().round(2).to_dict(orient="index")

    fig, eje = plt.subplots(figsize=(9, 7))
    for zona in ZONAS:
        sub = puntajes[puntajes["zona"] == zona]
        eje.scatter(sub["PC1"], sub["PC2"], s=10, alpha=0.45, color=COLORES[zona], label=zona)
    for _, fila in centroides.iterrows():
        eje.scatter(fila["PC1"], fila["PC2"], s=90, color=COLORES[fila["zona"]], edgecolor="black", zorder=3)
        eje.annotate(fila["municipio"], (fila["PC1"], fila["PC2"]), xytext=(4, 4), textcoords="offset points",
                     fontsize=8)
    escala = np.abs(res["puntajes"][:, :2]).max() * 0.8
    for i, nombre in enumerate(nombres):
        eje.arrow(0, 0, res["cargas"][i, 0] * escala, res["cargas"][i, 1] * escala, color="black", width=0.01,
                  head_width=0.12, alpha=0.7)
        eje.text(res["cargas"][i, 0] * escala * 1.1, res["cargas"][i, 1] * escala * 1.1, nombre, fontsize=8)
    eje.axhline(0, color="gray", linewidth=0.5)
    eje.axvline(0, color="gray", linewidth=0.5)
    eje.set_xlabel(f"PC1 ({r['pca_explicada'][0]} %)")
    eje.set_ylabel(f"PC2 ({r['pca_explicada'][1]} %)")
    eje.set_title("Biplot: municipio-mes en los dos primeros componentes")
    eje.legend(title="zona")
    fig.tight_layout()
    fig.savefig(FIGURAS / "biplot.png", dpi=120)
    plt.close(fig)

    # 4. MANOVA por zona y sus supuestos
    grupos = df["zona"].to_numpy()
    r["manova"] = manova(X, grupos)
    r["box_m"] = box_m(X, grupos)
    univ = {}
    for c in cols:
        muestras = [df.loc[df["zona"] == z, c] for z in ZONAS]
        f, pv = stats.f_oneway(*muestras)
        univ[c] = {"F": round(float(f), 2), "p": float(pv), "p_bonferroni": min(1.0, float(pv) * len(cols)),
                   **{f"media_{z}": round(float(df.loc[df["zona"] == z, c].mean()), 2) for z in ZONAS}}
    r["anova_seguimiento"] = univ
    (SALIDA / "multivariado.json").write_text(json.dumps(r, indent=2, ensure_ascii=False, default=float),
                                              encoding="utf-8")
    escribir_reporte(r)
    print(json.dumps({k: r[k] for k in ["pca_explicada", "pc_descripcion", "manova", "box_m"]}, indent=2,
                     ensure_ascii=False, default=float))


def escribir_reporte(r):
    def pv(x):
        return "< 0.001" if x < 0.001 else f"{x:.3f}"

    m, bm, md = r["manova"], r["box_m"], r["mardia"]
    filas_cargas = "\n".join(f"| {VARIABLES[c]} | {v['PC1']:+.2f} | {v['PC2']:+.2f} | {v['PC3']:+.2f} |"
                             for c, v in r["cargas"].items())
    filas_univ = "\n".join(
        f"| {VARIABLES[c]} | {v['media_costa']} | {v['media_valle']} | {v['media_sierra']} | {v['F']} | {pv(v['p_bonferroni'])} |"
        for c, v in r["anova_seguimiento"].items())
    texto = f"""# Mapa multivariado · perfiles climaticos de costa, valle y sierra

Generado por `python -m laboratorio.multivariado` a partir de `data/oro/clima_municipio_mes.csv`.
Unidad de analisis: municipio-mes (meses completos {r['meses']}), {r['n']} observaciones de {r['municipios']} municipios; por zona: {r['n_por_zona']}.
Variables ({len(r['variables'])}): {', '.join(VARIABLES[c] for c in r['variables'])}.

## 1. Matriz multivariada
Covarianzas en `docs/E3/covarianzas.csv` y correlaciones en `docs/E3/correlaciones.csv`.

![correlaciones](figuras/correlaciones.png)

## 2. Normalidad multivariada (Mardia y Q-Q de Mahalanobis)
- Asimetria de Mardia: b1 = {md['asimetria']:.2f}, chi2 = {md['chi2']:.1f} ({md['gl']:.0f} gl), p {pv(md['p_asimetria'])}.
- Curtosis de Mardia: b2 = {md['curtosis']:.2f} (esperada {len(r['variables']) * (len(r['variables']) + 2)} si fuera normal), z = {md['z']:.2f}, p {pv(md['p_curtosis'])}.

![qq](figuras/qq_mahalanobis.png)

## 3. Analisis de componentes principales (estandarizado)
Se estandarizan las variables (z-score) porque estan en unidades distintas (mm, C, km/h, MJ/m2).
Varianza explicada por componente (%): {r['pca_explicada']}. Valores propios: {r['pca_valores_propios']}.
Componentes con valor propio mayor que 1 (criterio de Kaiser): {r['n_componentes_kaiser']}.

![sedimentacion](figuras/sedimentacion.png)

| Variable | PC1 | PC2 | PC3 |
|---|---|---|---|
{filas_cargas}

Variables con mayor carga: PC1 = {r['pc_descripcion']['PC1']}; PC2 = {r['pc_descripcion']['PC2']}; PC3 = {r['pc_descripcion']['PC3']}.

![biplot](figuras/biplot.png)

Centro de cada zona en el mapa (PC1, PC2): {r['centroides_zona']}.
Centro por zona y temporada: {r['centroides_zona_temporada']}.
Promedio por mes del ano (1 = enero): {r['pc_por_mes']}.

### Nombres de negocio de los componentes (lectura para el organizador de eventos)
- **PC1 · "Sol y sequedad"**: sube con evapotranspiracion, viento y radiacion, y baja con lluvia y dias de lluvia.
  Valores altos = meses secos, soleados y con mas viento (marzo a mayo); valores bajos = meses de lluvia (junio a octubre).
  Para un evento: PC1 alto pide sombra, hidratacion y amarrar lonas; PC1 bajo pide toldo y plan B por lluvia.
- **PC2 · "Calor y bochorno"**: sube con la temperatura minima y maxima y con los dias de lluvia.
  Valores altos = noches calientes y humedas (junio a agosto); valores bajos = meses frescos (diciembre a febrero).
- Lectura por zona: en temporada de lluvias la **sierra** queda mas abajo en PC1 (la mas lluviosa: mas riesgo de
  suspender), la **costa** queda mas arriba en PC2 (la mas calurosa por la noche) y el **valle** queda en medio pero es
  el mas seco y soleado en secas. La estacion (secas o lluvias) separa mas que la zona; la zona agrega una diferencia
  menor pero clara (MANOVA, seccion 4).

## 4. MANOVA: ¿difieren las zonas en el conjunto de variables?
| Estadistico | Valor | F aproximada | gl | p |
|---|---|---|---|---|
| Lambda de Wilks | {m['wilks']:.3f} | {m['F_wilks']:.2f} | {m['gl_wilks'][0]:.0f}, {m['gl_wilks'][1]:.0f} | {pv(m['p_wilks'])} |
| Traza de Pillai | {m['pillai']:.3f} | {m['F_pillai']:.2f} | {m['gl_pillai'][0]:.0f}, {m['gl_pillai'][1]:.0f} | {pv(m['p_pillai'])} |

**Por que MANOVA y no siete ANOVA:** las variables estan correlacionadas entre si (ver la matriz). Hacer siete ANOVA por separado
infla la probabilidad de un falso positivo (con 7 pruebas al 5 % es de casi 30 %) e ignora esas correlaciones; el MANOVA prueba
todas las variables a la vez. Las ANOVA de abajo son solo de seguimiento, con correccion de Bonferroni.

Supuestos: M de Box = {bm['M']:.1f}, chi2 = {bm['chi2']:.1f} ({bm['gl']:.0f} gl), p {pv(bm['p'])} (igualdad de covarianzas entre zonas).
La normalidad multivariada se reviso en la seccion 2. Si estos supuestos no se cumplen, se reporta la **traza de Pillai**,
que es la mas robusta. Limitacion: las observaciones de un mismo municipio en meses seguidos no son del todo independientes.

| Variable | Media costa | Media valle | Media sierra | F | p (Bonferroni) |
|---|---|---|---|---|---|
{filas_univ}
"""
    (SALIDA / "multivariado.md").write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
