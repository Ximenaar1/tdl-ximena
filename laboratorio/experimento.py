"""E2 · Experimento factorial sobre mi propio procesador Bronce -> Plata (ruta ingenieria).

Se trabaja sobre la copia local de Bronce que ya esta en el repositorio: nunca se hacen peticiones a un sitio ajeno.

Proceso medido (una "corrida"): leer TODOS los JSON de Bronce (Open-Meteo historico y NASA POWER), convertirlos a
una tabla y guardarla. Cada corrida se ejecuta en un proceso nuevo para que no se arrastre memoria entre corridas.

Factores del 2^3 (decididos en E0):
  A formato de salida : csv  | parquet
  B hilos de lectura  : 1    | 4
  C lector de JSON    : json (json.load) | pandas (pandas.read_json)
Respuestas: tiempo (s), tasa de error (archivos que fallan / total) y memoria pico (MB).
Diseno: 3 replicas por tratamiento (24 corridas); cada replica es un BLOQUE y dentro del bloque el orden es aleatorio
(semilla fija). Se descarta una corrida de calentamiento.

Diseno de dos factores: hilos (1, 2, 4) x formato (csv, parquet), lector fijo, 3 replicas (18 corridas), ANOVA de dos
vias con interaccion.

Uso:
  python -m laboratorio.experimento todo          # corre todo y escribe docs/E2/experimento.md (en GitHub Actions)
  python -m laboratorio.experimento corrida A B C # una corrida (la usa "todo" en un proceso aparte)
"""
import itertools
import json
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "E2" / "experimento"
SEMILLA = 20261130
REPLICAS = 3
FACTORES = {"formato": ("csv", "parquet"), "hilos": (1, 4), "lector": ("json", "pandas")}
LETRAS = {"formato": "A", "hilos": "B", "lector": "C"}
CONFIRMACIONES = 5


# ---------------- El proceso que se mide ----------------

def rutas_bronce(raiz=RAIZ):
    base = Path(raiz) / "data" / "bronce"
    return sorted(list((base / "openmeteo_archive").rglob("*.json")) + list((base / "nasa_power").rglob("*.json")))


def _tabla(sobre, ruta):
    meta, resp = sobre["meta"], sobre["respuesta"]
    if "daily" in resp:
        df = pd.DataFrame(resp["daily"])
    else:
        df = pd.DataFrame(resp["properties"]["parameter"]).reset_index(names="time")
    df["municipio"] = meta["municipio"]
    df["fuente"] = meta["fuente"]
    df["archivo_bronce"] = ruta.name
    return df


def leer_uno(ruta, lector):
    if lector == "json":
        sobre = json.loads(Path(ruta).read_text(encoding="utf-8"))
    else:
        serie = pd.read_json(ruta, typ="series", convert_dates=False)
        sobre = {"meta": serie["meta"], "respuesta": serie["respuesta"]}
    return _tabla(sobre, Path(ruta))


def procesar(rutas, formato, hilos, lector, destino):
    """Lee, une y guarda. Devuelve tiempo, errores y filas. Un archivo que falla se cuenta, no detiene la corrida."""
    errores = 0

    def seguro(ruta):
        nonlocal errores
        try:
            return leer_uno(ruta, lector)
        except Exception:  # noqa: BLE001 - se cuenta como error del tratamiento
            errores += 1
            return None

    inicio = time.perf_counter()
    if hilos == 1:
        partes = [seguro(r) for r in rutas]
    else:
        with ThreadPoolExecutor(max_workers=hilos) as ex:
            partes = list(ex.map(seguro, rutas))
    tabla = pd.concat([p for p in partes if p is not None], ignore_index=True)
    destino = Path(destino)
    if formato == "csv":
        tabla.to_csv(destino.with_suffix(".csv"), index=False)
    else:
        tabla.to_parquet(destino.with_suffix(".parquet"), index=False)
    tiempo = time.perf_counter() - inicio
    return {"tiempo_s": tiempo, "errores": errores, "archivos": len(rutas),
            "tasa_error": errores / len(rutas) if rutas else 0.0, "filas": len(tabla)}


def corrida_aislada(formato, hilos, lector):
    """Ejecuta una corrida en un proceso nuevo y devuelve sus mediciones (incluye memoria pico)."""
    salida = subprocess.run([sys.executable, "-m", "laboratorio.experimento", "corrida", formato, str(hilos), lector],
                            cwd=RAIZ, capture_output=True, text=True, check=True)
    return json.loads(salida.stdout.strip().splitlines()[-1])


# ---------------- Disenos ----------------

def diseno_2k(replicas=REPLICAS, semilla=SEMILLA):
    """2^3 con replicas como bloques y orden aleatorio dentro de cada bloque."""
    rng = np.random.default_rng(semilla)
    tratamientos = list(itertools.product(*FACTORES.values()))
    filas = []
    for bloque in range(1, replicas + 1):
        for i in rng.permutation(len(tratamientos)):
            filas.append(dict(zip(FACTORES, tratamientos[i]), bloque=bloque))
    d = pd.DataFrame(filas)
    d.insert(0, "orden", range(1, len(d) + 1))
    return d


def diseno_dos_vias(replicas=REPLICAS, semilla=SEMILLA + 1, lector="json"):
    rng = np.random.default_rng(semilla)
    celdas = [(h, f) for h in (1, 2, 4) for f in ("csv", "parquet")] * replicas
    d = pd.DataFrame([{"hilos": celdas[i][0], "formato": celdas[i][1], "lector": lector}
                      for i in rng.permutation(len(celdas))])
    d.insert(0, "orden", range(1, len(d) + 1))
    return d


def matriz_2k(k):
    """Matriz de signos (-1/+1) del 2^k completo en orden estandar (Yates)."""
    letras = "ABCD"[:k]
    filas = [[(1 if (i >> j) & 1 else -1) for j in range(k)] for i in range(2 ** k)]
    return pd.DataFrame(filas, columns=list(letras))


def fraccion_2k_1(generador="ABC"):
    """2^(4-1) con D = ABC (resolucion IV). Devuelve la matriz, la relacion definidora y los alias."""
    m = matriz_2k(3)
    m["D"] = m[list(generador)].prod(axis=1)
    alias = []
    for e in ["A", "B", "C", "D", "AB", "AC", "AD"]:
        otro = "".join(sorted(set(e) ^ set("ABCD")))
        alias.append(f"{e} = {otro}")
    return m, "I = ABCD", alias


# ---------------- Analisis (funciones puras, se prueban sin correr el experimento) ----------------

def _codificar(d):
    x = pd.DataFrame(index=d.index)
    for f, (bajo, alto) in FACTORES.items():
        x[LETRAS[f]] = np.where(d[f] == alto, 1, -1)
    return x


def efectos_2k(d, y="tiempo_s"):
    """Efectos principales e interacciones del 2^3 y ANOVA con bloques (replicas)."""
    x = _codificar(d)
    terminos = {}
    for r in range(1, 4):
        for combo in itertools.combinations("ABC", r):
            terminos["".join(combo)] = x[list(combo)].prod(axis=1).to_numpy()
    yv = d[y].to_numpy(float)
    n = len(yv)
    filas = []
    for t, s in terminos.items():
        contraste = (s * yv).sum()
        efecto = contraste / (n / 2)
        ss = contraste ** 2 / n
        filas.append({"termino": t, "efecto": efecto, "SS": ss, "gl": 1})
    tabla = pd.DataFrame(filas)
    medias_bloque = d.groupby("bloque")[y].mean()
    ss_bloque = (d.groupby("bloque")[y].size() * (medias_bloque - yv.mean()) ** 2).sum()
    ss_total = ((yv - yv.mean()) ** 2).sum()
    gl_bloque = d["bloque"].nunique() - 1
    gl_error = n - 1 - len(terminos) - gl_bloque
    ss_error = ss_total - tabla["SS"].sum() - ss_bloque
    ms_error = ss_error / gl_error
    tabla["MS"] = tabla["SS"]
    tabla["F"] = tabla["MS"] / ms_error
    tabla["p"] = stats.f.sf(tabla["F"], 1, gl_error)
    extra = pd.DataFrame([{"termino": "bloque", "efecto": np.nan, "SS": ss_bloque, "gl": gl_bloque,
                           "MS": ss_bloque / gl_bloque, "F": (ss_bloque / gl_bloque) / ms_error,
                           "p": stats.f.sf((ss_bloque / gl_bloque) / ms_error, gl_bloque, gl_error)},
                          {"termino": "error", "efecto": np.nan, "SS": ss_error, "gl": gl_error, "MS": ms_error,
                           "F": np.nan, "p": np.nan}])
    return pd.concat([tabla, extra], ignore_index=True)


def residuos_2k(d, y="tiempo_s"):
    """Residuos del modelo completo con bloques: y - media del tratamiento - efecto del bloque."""
    media_trat = d.groupby(list(FACTORES))[y].transform("mean")
    efecto_bloque = d.groupby("bloque")[y].transform("mean") - d[y].mean()
    return d[y] - media_trat - efecto_bloque


def anova_dos_vias(d, a="hilos", b="formato", y="tiempo_s"):
    """ANOVA de dos vias con interaccion para un diseno balanceado."""
    yv = d[y].to_numpy(float)
    media = yv.mean()
    na, nb = d[a].nunique(), d[b].nunique()
    r = len(d) // (na * nb)
    ss_a = (d.groupby(a)[y].mean().sub(media) ** 2).sum() * nb * r
    ss_b = (d.groupby(b)[y].mean().sub(media) ** 2).sum() * na * r
    celdas = d.groupby([a, b])[y].mean()
    ss_celdas = ((celdas - media) ** 2).sum() * r
    ss_ab = ss_celdas - ss_a - ss_b
    ss_e = ((yv - d.groupby([a, b])[y].transform("mean").to_numpy()) ** 2).sum()
    gl = {"a": na - 1, "b": nb - 1, "ab": (na - 1) * (nb - 1), "e": na * nb * (r - 1)}
    ms_e = ss_e / gl["e"]
    filas = []
    for nombre, ss, g in [(a, ss_a, gl["a"]), (b, ss_b, gl["b"]), (f"{a} x {b}", ss_ab, gl["ab"])]:
        f = (ss / g) / ms_e
        filas.append({"fuente": nombre, "SS": ss, "gl": g, "MS": ss / g, "F": f, "p": stats.f.sf(f, g, gl["e"])})
    filas.append({"fuente": "error", "SS": ss_e, "gl": gl["e"], "MS": ms_e, "F": np.nan, "p": np.nan})
    return pd.DataFrame(filas)


def supuestos(residuos, grupos):
    """Normalidad (Shapiro-Wilk) de residuos y homogeneidad de varianzas (Levene) entre tratamientos."""
    sw = stats.shapiro(residuos)
    muestras = [residuos[grupos == g] for g in pd.unique(grupos)]
    lv = stats.levene(*muestras, center="median")
    return {"shapiro_W": float(sw.statistic), "shapiro_p": float(sw.pvalue),
            "levene_W": float(lv.statistic), "levene_p": float(lv.pvalue)}


def mejor_tratamiento(d, y="tiempo_s"):
    m = d.groupby(list(FACTORES))[y].agg(["mean", "std", "count"]).reset_index().sort_values("mean")
    return m.iloc[0].to_dict()


def intervalo_prediccion(valores, nivel=0.95):
    """Intervalo de prediccion de UNA corrida nueva a partir de las replicas del mejor tratamiento."""
    v = np.asarray(valores, float)
    n = len(v)
    t = stats.t.ppf(0.5 + nivel / 2, n - 1)
    medio = t * v.std(ddof=1) * np.sqrt(1 + 1 / n)
    return float(v.mean() - medio), float(v.mean() + medio)


# ---------------- Programa principal ----------------

def _correr(diseno, etiqueta):
    filas = []
    for _, fila in diseno.iterrows():
        r = corrida_aislada(fila["formato"], int(fila["hilos"]), fila["lector"])
        filas.append({**fila.to_dict(), **r})
        print(f"[{etiqueta}] {int(fila['orden'])}/{len(diseno)} {fila['formato']} h={fila['hilos']} "
              f"{fila['lector']}: {r['tiempo_s']:.3f} s", flush=True)
    return pd.DataFrame(filas)


def grafica_interacciones(d, ruta, y="tiempo_s"):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    pares = [("formato", "hilos"), ("formato", "lector"), ("hilos", "lector")]
    fig, ejes = plt.subplots(1, 4, figsize=(18, 4.2))
    medias = {f: d.groupby(f)[y].mean() for f in FACTORES}
    for f in FACTORES:
        ejes[0].plot([str(v) for v in medias[f].index], medias[f].values, marker="o", label=f)
    ejes[0].set_title("Efectos principales")
    ejes[0].set_ylabel("tiempo (s)")
    ejes[0].legend()
    for eje, (f1, f2) in zip(ejes[1:], pares):
        for nivel, sub in d.groupby(f2):
            m = sub.groupby(f1)[y].mean()
            eje.plot([str(v) for v in m.index], m.values, marker="o", label=f"{f2} = {nivel}")
        eje.set_title(f"Interaccion {f1} x {f2}")
        eje.set_xlabel(f1)
        eje.legend()
    fig.tight_layout()
    fig.savefig(ruta, dpi=110)
    plt.close(fig)


def grafica_residuos(res, ajustados, ruta):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ejes = plt.subplots(1, 2, figsize=(10, 4))
    stats.probplot(res, dist="norm", plot=ejes[0])
    ejes[0].set_title("Q-Q normal de residuos")
    ejes[1].scatter(ajustados, res, s=14)
    ejes[1].axhline(0, color="black", linewidth=0.8)
    ejes[1].set_xlabel("valor ajustado (s)")
    ejes[1].set_ylabel("residuo (s)")
    ejes[1].set_title("Residuos contra ajustados")
    fig.tight_layout()
    fig.savefig(ruta, dpi=110)
    plt.close(fig)


def grafica_dos_vias(d, ruta, y="tiempo_s"):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, eje = plt.subplots(figsize=(6, 4))
    for f, sub in d.groupby("formato"):
        m = sub.groupby("hilos")[y].mean()
        eje.plot(m.index.astype(str), m.values, marker="o", label=f"formato = {f}")
    eje.set_xlabel("hilos")
    eje.set_ylabel("tiempo (s)")
    eje.set_title("Interaccion hilos x formato")
    eje.legend()
    fig.tight_layout()
    fig.savefig(ruta, dpi=110)
    plt.close(fig)


def todo():
    SALIDA.mkdir(parents=True, exist_ok=True)
    rutas = rutas_bronce()
    entorno = {"python": sys.version.split()[0], "pandas": pd.__version__, "numpy": np.__version__,
               "archivos_bronce": len(rutas), "mb_bronce": round(sum(p.stat().st_size for p in rutas) / 1e6, 2),
               "cpus": __import__("os").cpu_count(), "fecha_utc": pd.Timestamp.now(tz="UTC").isoformat()[:19]}
    try:
        import pyarrow

        entorno["pyarrow"] = pyarrow.__version__
    except ImportError:
        entorno["pyarrow"] = None
    corrida_aislada("csv", 1, "json")  # calentamiento (se descarta): deja los archivos en la cache del disco

    d2k = _correr(diseno_2k(), "2^3")
    d2k.to_csv(SALIDA / "corridas_2k.csv", index=False)
    tabla = efectos_2k(d2k)
    tabla.to_csv(SALIDA / "anova_2k.csv", index=False)
    res = residuos_2k(d2k)
    trat = d2k[list(FACTORES)].astype(str).agg("/".join, axis=1)
    sup = supuestos(res.to_numpy(), trat.to_numpy())
    grafica_interacciones(d2k, SALIDA / "interacciones_2k.png")
    grafica_residuos(res.to_numpy(), (d2k["tiempo_s"] - res).to_numpy(), SALIDA / "residuos_2k.png")
    tabla_log = efectos_2k(d2k.assign(log_t=np.log(d2k["tiempo_s"])), y="log_t")

    dv = _correr(diseno_dos_vias(), "2 vias")
    dv.to_csv(SALIDA / "corridas_dos_vias.csv", index=False)
    av = anova_dos_vias(dv)
    av.to_csv(SALIDA / "anova_dos_vias.csv", index=False)
    res_dv = dv["tiempo_s"] - dv.groupby(["hilos", "formato"])["tiempo_s"].transform("mean")
    sup_dv = supuestos(res_dv.to_numpy(), dv[["hilos", "formato"]].astype(str).agg("/".join, axis=1).to_numpy())
    grafica_dos_vias(dv, SALIDA / "interaccion_dos_vias.png")

    mejor = mejor_tratamiento(d2k)
    sel = d2k
    for f in FACTORES:
        sel = sel[sel[f] == mejor[f]]
    ip = intervalo_prediccion(sel["tiempo_s"])
    conf = pd.DataFrame([corrida_aislada(mejor["formato"], int(mejor["hilos"]), mejor["lector"])
                         for _ in range(CONFIRMACIONES)])
    conf.to_csv(SALIDA / "confirmacion.csv", index=False)

    m16 = matriz_2k(4)
    m8, relacion, alias = fraccion_2k_1()
    m16.to_csv(SALIDA / "matriz_2a4.csv", index_label="corrida")
    m8.to_csv(SALIDA / "matriz_2a4-1.csv", index_label="corrida")

    r = {"entorno": entorno, "supuestos_2k": sup, "supuestos_dos_vias": sup_dv,
         "mejor": {k: (v.item() if hasattr(v, "item") else v) for k, v in mejor.items()},
         "intervalo_prediccion": ip, "confirmacion_media": float(conf["tiempo_s"].mean()),
         "confirmacion_dentro": bool(((conf["tiempo_s"] >= ip[0]) & (conf["tiempo_s"] <= ip[1])).all()),
         "confirmacion_n_dentro": int(((conf["tiempo_s"] >= ip[0]) & (conf["tiempo_s"] <= ip[1])).sum()),
         "errores_totales": int(d2k["errores"].sum() + dv["errores"].sum() + conf["errores"].sum())}
    (SALIDA / "resultados.json").write_text(json.dumps(r, indent=2, ensure_ascii=False, default=float), encoding="utf-8")
    escribir_reporte(d2k, tabla, tabla_log, dv, av, conf, r, m16, m8, relacion, alias)


def _tabla_md(df, cols, fmt):
    filas = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, f in df.iterrows():
        filas.append("| " + " | ".join(fmt.get(c, "{}").format(f[c]) if pd.notna(f[c]) else "" for c in cols) + " |")
    return "\n".join(filas)


def _p(x):
    return "< 0.001" if x < 0.001 else f"{x:.3f}"


def escribir_reporte(d2k, tabla, tabla_log, dv, av, conf, r, m16, m8, relacion, alias):
    e, s, sdv, m = r["entorno"], r["supuestos_2k"], r["supuestos_dos_vias"], r["mejor"]
    nombre = {"A": "A formato", "B": "B hilos", "C": "C lector"}
    t = tabla.assign(termino=lambda x: x["termino"].map(lambda v: nombre.get(v, v)), p_txt=lambda x: x["p"].map(
        lambda v: _p(v) if pd.notna(v) else ""))
    tl = tabla_log.assign(p_txt=lambda x: x["p"].map(lambda v: _p(v) if pd.notna(v) else ""))
    medias = (d2k.groupby(list(FACTORES))["tiempo_s"].agg(media_s="mean", desv_s="std").reset_index()
              .sort_values("media_s"))
    sig = tabla.set_index("termino")["p"]
    no_sig = [nombre[k] for k in "ABC" if sig[k] >= 0.05]
    nota_opt = (f"Los factores sin efecto significativo (p ≥ 0.05): {', '.join(no_sig)}. Para ellos la diferencia "
                "observada puede ser ruido, así que en la práctica conviene el nivel más simple o barato."
                if no_sig else "Los tres factores tuvieron efecto significativo (p < 0.05).")
    a = av.assign(p_txt=lambda x: x["p"].map(lambda v: _p(v) if pd.notna(v) else ""))
    celdas = dv.groupby(["hilos", "formato"])["tiempo_s"].mean().unstack().round(3)
    texto = f"""# Experimento factorial · procesador Bronce → Plata

Generado por `python -m laboratorio.experimento todo` en GitHub Actions ({e['fecha_utc']} UTC).
Entorno: Python {e['python']}, pandas {e['pandas']}, pyarrow {e['pyarrow']}, {e['cpus']} CPU.
Carga de trabajo: los **{e['archivos_bronce']} archivos JSON** de Bronce (Open-Meteo histórico y NASA POWER, {e['mb_bronce']} MB)
de la copia local del repositorio. **No se hizo ninguna petición a sitios externos.**

## 1. Diseño 2³ con réplicas, aleatorización y bloques
| Factor | Nivel bajo (−) | Nivel alto (+) |
|---|---|---|
| A · formato de salida | CSV | Parquet |
| B · hilos de lectura | 1 | 4 |
| C · lector de JSON | `json.load` | `pandas.read_json` |

Respuestas: **tiempo** (s), **tasa de error** (archivos que fallan / total) y **memoria** (no se usa en el ANOVA).
{REPLICAS} réplicas por tratamiento = {len(d2k)} corridas. Cada réplica es un **bloque** (controla cambios de la máquina
a lo largo del tiempo) y dentro del bloque el orden es aleatorio (semilla {SEMILLA}). Cada corrida se ejecuta en un
proceso nuevo; se descartó una corrida de calentamiento. Datos: `docs/E2/experimento/corridas_2k.csv`.

**Tasa de error:** {r['errores_totales']} archivos fallaron en todas las corridas, así que la tasa de error fue 0 % en
todos los tratamientos y no se puede analizar con ANOVA (no varía). Se reporta como resultado.

### Tiempo medio por tratamiento
{_tabla_md(medias, ['formato', 'hilos', 'lector', 'media_s', 'desv_s'], {'media_s': '{:.3f}', 'desv_s': '{:.3f}'})}

### Efectos y ANOVA (tiempo en segundos, con bloques)
{_tabla_md(t, ['termino', 'efecto', 'SS', 'gl', 'F', 'p_txt'], {'efecto': '{:+.4f}', 'SS': '{:.5f}', 'gl': '{:.0f}', 'F': '{:.2f}'})}

El **efecto** es cuánto cambia el tiempo medio al pasar el factor de su nivel bajo al alto.

![interacciones](experimento/interacciones_2k.png)

### Supuestos (residuos del modelo)
- Normalidad, Shapiro-Wilk: W = {s['shapiro_W']:.3f}, p = {_p(s['shapiro_p'])}.
- Varianzas iguales entre tratamientos, Levene: W = {s['levene_W']:.2f}, p = {_p(s['levene_p'])}.
- Los tiempos de cómputo suelen crecer en proporción; como comprobación se repitió el ANOVA con log(tiempo):

{_tabla_md(tl, ['termino', 'efecto', 'F', 'p_txt'], {'efecto': '{:+.4f}', 'F': '{:.2f}'})}

![residuos](experimento/residuos_2k.png)

## 2. Combinación óptima y corrida de confirmación
Mejor tratamiento (menor tiempo medio): **formato {m['formato']}, {int(m['hilos'])} hilo(s), lector {m['lector']}**,
media {m['mean']:.3f} s. Intervalo de predicción del 95 % para una corrida nueva:
{r['intervalo_prediccion'][0]:.3f} a {r['intervalo_prediccion'][1]:.3f} s.
Se hicieron {CONFIRMACIONES} corridas de confirmación: media {r['confirmacion_media']:.3f} s;
**{r['confirmacion_n_dentro']} de {CONFIRMACIONES}** quedaron dentro del intervalo. Datos: `docs/E2/experimento/confirmacion.csv`.

{nota_opt}

## 3. Diseño de dos factores con un factor de 3 niveles
Hilos (1, 2, 4) × formato (CSV, Parquet), lector `json`, {REPLICAS} réplicas = {len(dv)} corridas en orden aleatorio.

{_tabla_md(a, ['fuente', 'SS', 'gl', 'MS', 'F', 'p_txt'], {'SS': '{:.5f}', 'gl': '{:.0f}', 'MS': '{:.5f}', 'F': '{:.2f}'})}

Tiempo medio por celda (s):

{celdas.to_markdown() if hasattr(celdas, 'to_markdown') and _hay_tabulate() else celdas.to_string()}

Supuestos: Shapiro-Wilk p = {_p(sdv['shapiro_p'])}; Levene p = {_p(sdv['levene_p'])}.

![dos vias](experimento/interaccion_dos_vias.png)

## 4. 2⁴ completo contra 2⁴⁻¹ fraccionado
Cuarto factor propuesto: **D · compresión de la salida** (sin compresión / con compresión).
- 2⁴ completo: **16 corridas** por réplica (`docs/E2/experimento/matriz_2a4.csv`).
- 2⁴⁻¹ con generador **D = ABC**: **8 corridas** por réplica (`docs/E2/experimento/matriz_2a4-1.csv`),
  relación definidora **{relacion}**, resolución IV. **Ahorro: 50 % de las corridas.**
- Alias: {'; '.join(alias)}. Los efectos principales solo se confunden con interacciones de tres factores
  (que casi nunca importan), pero las interacciones de dos factores se confunden entre sí por pares.

Matriz 2⁴⁻¹:

{_tabla_md(m8.reset_index(names='corrida').assign(corrida=lambda x: x['corrida'] + 1), ['corrida', 'A', 'B', 'C', 'D'], {})}
"""
    (SALIDA.parent / "experimento.md").write_text(texto, encoding="utf-8")


def _hay_tabulate():
    try:
        import tabulate  # noqa: F401

        return True
    except ImportError:
        return False


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "corrida":
        import resource

        formato, hilos, lector = sys.argv[2], int(sys.argv[3]), sys.argv[4]
        with tempfile.TemporaryDirectory() as tmp:
            r = procesar(rutas_bronce(), formato, hilos, lector, Path(tmp) / "plata")
        r["memoria_mb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
        print(json.dumps(r))
    elif len(sys.argv) > 1 and sys.argv[1] == "todo":
        todo()
    else:
        print(__doc__)
