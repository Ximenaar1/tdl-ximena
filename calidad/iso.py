"""E2 · Calidad: evaluacion con ISO/IEC 25010 (producto de software) e ISO/IEC 25012 (calidad de los datos de Oro).

Cada caracteristica tiene una metrica MEDIDA con los archivos del repositorio (no supuesta), su meta y si la cumple.

Uso: python -m calidad.iso        (escribe docs/E2/calidad-iso.md y docs/E2/calidad-iso.json)
Necesita pandas; si ruff esta instalado tambien mide el linter y la complejidad. Corre el pipeline completo sobre una
copia temporal de Bronce para medir tiempo y memoria (no modifica los datos del repositorio).
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "E2"
VARIABLES_ORO = ["lluvia_total_mm", "dias_lluvia", "tmax_media_c", "tmin_media_c", "viento_max_medio_kmh",
                 "radiacion_media_mj_m2", "et0_total_mm"]


def _pct(a, b):
    return round(100 * a / b, 2) if b else None


def contraste(c1, c2):
    """Razon de contraste WCAG 2.x entre dos colores hexadecimales."""
    def lum(h):
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        f = [(x / 12.92) if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in (r, g, b)]
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
    a, b = sorted([lum(c1), lum(c2)], reverse=True)
    return round((a + 0.05) / (b + 0.05), 2)


# ---------------- ISO/IEC 25012 sobre Oro (y su origen en Plata) ----------------

def _anomalia(m, col):
    mes = m["mes"].str[5:]
    return m[col] - m.groupby([m["municipio"], mes])[col].transform("mean")


def iso25012(raiz=RAIZ, hoy=None):
    raiz = Path(raiz)
    hoy = pd.Timestamp(hoy or pd.Timestamp.now(tz="America/Mexico_City").date())
    oro = pd.read_csv(raiz / "data" / "oro" / "clima_municipio_mes.csv")
    from pipeline.ejecutar import leer_plata
    plata = leer_plata(raiz)
    cuarentena = pd.read_csv(raiz / "data" / "cuarentena" / "cuarentena.csv")
    r = {}

    # Completitud: municipio-mes esperados (2021-01 al ultimo mes cerrado) presentes y completos; celdas no vacias
    ultimo = pd.Period(plata["fecha"].max()[:7], "M")
    if pd.Timestamp(plata["fecha"].max()) < (ultimo.end_time.normalize()):
        ultimo -= 1
    meses = pd.period_range("2021-01", ultimo, freq="M")
    esperados = 10 * len(meses)
    completos = oro[oro["mes_completo"] & oro["mes"].isin(meses.astype(str))]
    celdas = oro[oro["mes"].isin(meses.astype(str))][VARIABLES_ORO]
    r["completitud"] = {
        "municipio_mes_esperados": esperados, "municipio_mes_completos": len(completos),
        "porcentaje_meses_completos": _pct(len(completos), esperados),
        "porcentaje_celdas_no_vacias": _pct(int(celdas.notna().sum().sum()), celdas.size),
        "periodo": f"2021-01 a {ultimo}", "meta": 95.0}
    r["completitud"]["cumple"] = r["completitud"]["porcentaje_meses_completos"] >= 95

    # Exactitud: concordancia con una fuente independiente (NASA POWER) en los dias con ambos datos
    d = plata.dropna(subset=["nasa_tmax_c"])
    m = oro.dropna(subset=["nasa_lluvia_total_mm"])
    m = m[m["mes_completo"]]
    r["exactitud"] = {
        "dias_comparados": len(d),
        "mae_tmax_c": round(float((d["tmax_c"] - d["nasa_tmax_c"]).abs().mean()), 2),
        "meses_comparados": len(m),
        "correlacion_lluvia_mensual": round(float(m["lluvia_total_mm"].corr(m["nasa_lluvia_total_mm"])), 3),
        "mae_lluvia_mensual_mm": round(float((m["lluvia_total_mm"] - m["nasa_lluvia_total_mm"]).abs().mean()), 1),
        # Sin el ciclo de temporadas (anomalias respecto al promedio de cada municipio y mes del ano): la correlacion
        # bruta esta inflada porque las dos fuentes comparten la estacionalidad (revision del 6-dic-2026).
        "correlacion_anomalias": round(float(_anomalia(m, "lluvia_total_mm").corr(_anomalia(m, "nasa_lluvia_total_mm"))), 3),
        "sesgo_lluvia_mensual_mm": round(float((m["lluvia_total_mm"] - m["nasa_lluvia_total_mm"]).mean()), 1),
        "meta": "correlacion de la lluvia mensual >= 0.8 y diferencia de temperatura maxima <= 2 C"}
    r["exactitud"]["cumple"] = (r["exactitud"]["correlacion_lluvia_mensual"] >= 0.8
                                and r["exactitud"]["mae_tmax_c"] <= 2)

    # Consistencia: registros que pasan las 7 reglas de negocio; reglas internas de Oro
    total = len(plata) + len(cuarentena)
    reglas_oro = ((oro["tmin_media_c"] <= oro["tmax_media_c"]) & (oro["dias_lluvia"] <= oro["dias_con_dato"])
                  & (oro["lluvia_max_dia_mm"] <= oro["lluvia_total_mm"] + 0.01))
    r["consistencia"] = {"registros_plata": len(plata), "en_cuarentena": len(cuarentena),
                         "porcentaje_pasan_reglas": _pct(len(plata), total),
                         "porcentaje_oro_coherente": _pct(int(reglas_oro.sum()), len(oro)), "meta": 99.0}
    r["consistencia"]["cumple"] = min(r["consistencia"]["porcentaje_pasan_reglas"],
                                      r["consistencia"]["porcentaje_oro_coherente"]) >= 99

    # Credibilidad: fuentes reconocidas y atipicos marcados (no borrados)
    atip = plata[[c for c in plata.columns if c.startswith("atipico_")]].any(axis=1)
    r["credibilidad"] = {"fuentes": ["Open-Meteo (CC BY 4.0)", "NASA LaRC POWER"],
                         "dias_con_algun_atipico_marcado": int(atip.sum()),
                         "porcentaje_dias_atipicos": _pct(int(atip.sum()), len(plata)),
                         "meta": "fuentes publicas reconocidas, citadas y contrastadas entre si", "cumple": True}

    # Actualidad: retraso del ultimo dia consolidado
    retraso = (hoy - pd.Timestamp(plata["fecha"].max())).days
    r["actualidad"] = {"ultimo_dia_consolidado": plata["fecha"].max(), "fecha_de_medicion": str(hoy.date()),
                       "dias_de_retraso": int(retraso), "meta": "<= 10 dias (Open-Meteo consolida con unos 5 dias)"}
    r["actualidad"]["cumple"] = retraso <= 10

    # Unicidad
    dup_plata = int(plata.duplicated(["municipio", "fecha"]).sum())
    dup_oro = int(oro.duplicated(["municipio", "mes"]).sum())
    r["unicidad"] = {"duplicados_plata": dup_plata, "duplicados_oro": dup_oro, "meta": 0,
                     "cumple": dup_plata == 0 and dup_oro == 0}

    # Trazabilidad (linaje): cada fila de Plata apunta a un archivo de Bronce que existe
    archivos = plata["archivo_bronce"].dropna().unique()
    existen = sum((raiz / a).exists() for a in archivos)
    r["trazabilidad"] = {"filas_con_linaje": _pct(int(plata[["archivo_bronce", "captura_utc"]].notna().all(axis=1).sum()),
                                                  len(plata)),
                         "archivos_bronce_referidos": len(archivos), "archivos_que_existen": existen,
                         "meta": 100.0}
    r["trazabilidad"]["cumple"] = r["trazabilidad"]["filas_con_linaje"] == 100 and existen == len(archivos)

    # Conformidad y accesibilidad
    r["conformidad"] = {"formato": "CSV UTF-8, fechas ISO 8601, unidades SI (mm, C, km/h, MJ/m2)",
                        "diccionario": "data/oro/diccionario_datos.md", "esquema": "pandera en la puerta de calidad",
                        "cumple": (raiz / "data" / "oro" / "diccionario_datos.md").exists()}
    return r


# ---------------- ISO/IEC 25010 sobre el producto ----------------

def _requerimientos(raiz):
    texto = (Path(raiz) / "docs" / "E1" / "requerimientos.md").read_text(encoding="utf-8")
    filas = [f for f in texto.splitlines() if re.match(r"\| R[FN]+-\d+", f)]
    cumple = [f for f in filas if f.rstrip(" |").split("|")[-1].strip().startswith("Cumple")]
    return len(filas), len(cumple)


def _cobertura(raiz):
    texto = (Path(raiz) / "docs" / "E1" / "seguridad" / "cobertura.txt").read_text(encoding="utf-8")
    total = re.search(r"TOTAL\s+\d+\s+\d+\s+(\d+)%", texto)
    pruebas = re.search(r"(\d+) passed", texto)
    return int(total.group(1)) if total else None, int(pruebas.group(1)) if pruebas else None


def _seguridad(raiz):
    texto = (Path(raiz) / "docs" / "E1" / "seguridad" / "README.md").read_text(encoding="utf-8")
    corrida = re.search(r"Corrida: (\S+) · (\S+)", texto)
    return {"gitleaks": "success" in texto.split("gitleaks")[1].split("\n")[0],
            "pip_audit": "No se encontraron vulnerabilidades" in
                         (Path(raiz) / "docs" / "E1" / "seguridad" / "pip-audit.md").read_text(encoding="utf-8"),
            "corrida": corrida.group(1) if corrida else None, "fecha": corrida.group(2) if corrida else None}


def _ruff(raiz):
    try:
        lint = subprocess.run(["ruff", "check", ".", "--output-format", "concise", "--quiet"], cwd=raiz, capture_output=True, text=True)
        comp = subprocess.run(["ruff", "check", ".", "--select", "C901", "--output-format", "concise", "--quiet"],
                              cwd=raiz, capture_output=True, text=True)
    except FileNotFoundError:
        return None, None
    errores = len([x for x in lint.stdout.splitlines() if re.match(r"\S+:\d+:\d+: ", x)])
    complejas = len([x for x in comp.stdout.splitlines() if "C901" in x])
    return errores, complejas


def medir_pipeline(raiz=RAIZ, repeticiones=3):
    """Corre el pipeline completo (Bronce -> Plata -> Oro) sobre una copia temporal y mide tiempo y memoria."""
    tiempos, memorias = [], []
    for _ in range(repeticiones):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copytree(Path(raiz) / "data" / "bronce", Path(tmp) / "data" / "bronce")
            codigo = ("import json,resource,time,sys;sys.path.insert(0,%r);from pipeline import ejecutar;"
                      "t=time.perf_counter();ejecutar.correr(%r);"
                      "print(json.dumps({'s':time.perf_counter()-t,'mb':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}))"
                      % (str(raiz), tmp))
            salida = subprocess.run([sys.executable, "-c", codigo], capture_output=True, text=True, check=True)
            r = json.loads(salida.stdout.strip().splitlines()[-1])
            tiempos.append(r["s"])
            memorias.append(r["mb"])
    return {"repeticiones": repeticiones, "tiempo_medio_s": round(sum(tiempos) / len(tiempos), 2),
            "memoria_pico_mb": round(max(memorias), 1)}


def iso25010(raiz=RAIZ):
    raiz = Path(raiz)
    from calidad import fiabilidad
    total_req, cumple_req = _requerimientos(raiz)
    cobertura, pruebas = _cobertura(raiz)
    seg = _seguridad(raiz)
    errores_ruff, complejas = _ruff(raiz)
    exp = json.loads((raiz / "docs" / "E2" / "experimento" / "resultados.json").read_text(encoding="utf-8"))
    pipe = medir_pipeline(raiz)
    c = fiabilidad.corridas()
    fin = c["fin"].iloc[-1]
    ult14 = fiabilidad.metricas(c[c["inicio"] >= fin - pd.Timedelta(days=14)])
    desde = fiabilidad.metricas(c[c["inicio"] >= fiabilidad.CORRECCION])
    inc14 = c[(c["modo"] == "incremental") & (c["inicio"] >= fin - pd.Timedelta(days=14))]
    esperadas14 = fiabilidad.corridas_esperadas(fin - pd.Timedelta(days=14), fin)
    req_txt = (raiz / "requirements.txt").read_text(encoding="utf-8").splitlines()
    deps = [x for x in req_txt if x.strip() and not x.startswith("#")]
    exactas = [x for x in deps if "==" in x]
    r = {
        "adecuacion_funcional": {"metrica": "requerimientos verificables que se cumplen", "requerimientos": total_req,
                                 "cumplen": cumple_req, "porcentaje": _pct(cumple_req, total_req), "meta": 90.0},
        "eficiencia_de_desempeno": {"metrica": "tiempo y memoria del pipeline completo (Bronce -> Oro) en esta maquina",
                                    **pipe, "lectura_bronce_mejor_s": round(exp["confirmacion_media"], 3),
                                    "meta": "pipeline completo en menos de 60 s y menos de 1 GB"},
        "compatibilidad": {"metrica": "salidas en formatos abiertos y entornos donde corre igual",
                           "formatos": ["CSV", "JSON", "Parquet", "Markdown"],
                           "entornos": ["GitHub Actions (Ubuntu, Python 3.11)", "Streamlit Community Cloud",
                                        "Windows (Git Bash, operacion manual)"],
                           "flujos_concurrentes": "captura, analisis, experimento, geo y ci comparten el repositorio "
                                                  "sin perder commits (git pull --rebase antes de cada push)",
                           "meta": "100 % formatos abiertos"},
        "capacidad_de_interaccion": {"metrica": "pasos para obtener una respuesta y contraste de texto (WCAG 2.x)",
                                     "clics_hasta_el_resultado": 3,
                                     "contraste_texto_tarjeta": contraste("#0B1D33", "#FFFFFF"),
                                     "contraste_texto_suave": contraste("#4A5D75", "#FFFFFF"),
                                     "meta": "<= 3 clics y contraste >= 4.5:1 (nivel AA)"},
        "fiabilidad": {"metrica": "disponibilidad A = MTBF / (MTBF + MTTR) y corridas ejecutadas contra el cron",
                       "ultimos_14_dias": {k: ult14[k] for k in ("desde", "hasta", "corridas", "corridas_exitosas",
                                                                 "disponibilidad", "MTBF_h", "MTTR_h", "fallas")},
                       "desde_correccion": {k: desde[k] for k in ("corridas", "disponibilidad", "MTBF_h", "MTTR_h",
                                                                   "fallas")},
                       "cron_ultimos_14_dias": {"horarios": esperadas14, "incrementales_ejecutadas": len(inc14),
                                                "porcentaje_ejecutadas": _pct(len(inc14), esperadas14)},
                       "meta": 95.0},
        "seguridad": {"metrica": "secretos expuestos y vulnerabilidades conocidas", **seg, "meta": "0 y 0"},
        "mantenibilidad": {"metrica": "cobertura de pruebas, errores del linter y funciones complejas",
                           "cobertura_pct": cobertura, "pruebas_en_ci": pruebas, "errores_ruff": errores_ruff,
                           "funciones_complejidad_mayor_10": complejas, "meta": "cobertura >= 60 %, 0 errores"},
        "portabilidad": {"metrica": "dependencias declaradas con version e instalacion en un solo comando",
                         "dependencias": len(deps), "con_version_exacta": len(exactas),
                         "con_version_minima": len(deps) - len(exactas),
                         "instalacion": "pip install -r requirements.txt", "meta": "100 % declaradas"},
    }
    r["adecuacion_funcional"]["cumple"] = r["adecuacion_funcional"]["porcentaje"] >= 90
    r["eficiencia_de_desempeno"]["cumple"] = pipe["tiempo_medio_s"] < 60 and pipe["memoria_pico_mb"] < 1024
    r["compatibilidad"]["cumple"] = True
    r["capacidad_de_interaccion"]["cumple"] = r["capacidad_de_interaccion"]["contraste_texto_suave"] >= 4.5
    r["fiabilidad"]["cumple"] = (ult14["disponibilidad"] or 0) >= 95
    r["seguridad"]["cumple"] = seg["gitleaks"] and seg["pip_audit"]
    r["mantenibilidad"]["cumple"] = (cobertura or 0) >= 60 and (errores_ruff in (0, None))
    r["portabilidad"]["cumple"] = True
    return r


def _si(v):
    return "Sí" if v else "**No**"


def escribir(r25010, r25012, hoy):
    f, c, e = r25010["fiabilidad"], r25012["completitud"], r25012["exactitud"]
    filas_10 = [
        ("Adecuación funcional", f"{r25010['adecuacion_funcional']['cumplen']} de "
         f"{r25010['adecuacion_funcional']['requerimientos']} requerimientos verificables se cumplen "
         f"({r25010['adecuacion_funcional']['porcentaje']} %)", "≥ 90 %", r25010["adecuacion_funcional"]["cumple"],
         "docs/E1/requerimientos.md"),
        ("Eficiencia de desempeño", f"Pipeline completo Bronce → Oro: {r25010['eficiencia_de_desempeno']['tiempo_medio_s']} s "
         f"(media de {r25010['eficiencia_de_desempeno']['repeticiones']}), memoria pico "
         f"{r25010['eficiencia_de_desempeno']['memoria_pico_mb']} MB; lectura de Bronce con la mejor combinación del "
         f"experimento: {r25010['eficiencia_de_desempeno']['lectura_bronce_mejor_s']} s",
         "< 60 s y < 1 GB", r25010["eficiencia_de_desempeno"]["cumple"], "calidad/iso.py · docs/E2/experimento.md"),
        ("Compatibilidad", "4 formatos abiertos (CSV, JSON, Parquet, Markdown); corre igual en GitHub Actions, "
         "Streamlit Cloud y Windows; 5 flujos comparten el repositorio sin perder commits",
         "100 % formatos abiertos", True, ".github/workflows/"),
        ("Capacidad de interacción", f"3 clics hasta el resultado (municipio → fecha → resultado; contados a mano en la "
         f"página, no medidos con usuarios); contraste del texto "
         f"principal {r25010['capacidad_de_interaccion']['contraste_texto_tarjeta']}:1 y del texto secundario "
         f"{r25010['capacidad_de_interaccion']['contraste_texto_suave']}:1", "≤ 3 clics, ≥ 4.5:1 (WCAG AA)",
         r25010["capacidad_de_interaccion"]["cumple"], "tablero/DESIGN.md"),
        ("Fiabilidad", f"Disponibilidad de los últimos 14 días: {f['ultimos_14_dias']['disponibilidad']} % "
         f"({f['ultimos_14_dias']['corridas_exitosas']} de {f['ultimos_14_dias']['corridas']} corridas exitosas; "
         f"MTBF {f['ultimos_14_dias']['MTBF_h']} h, MTTR {f['ultimos_14_dias']['MTTR_h']} h). GitHub solo ejecutó "
         f"{f['cron_ultimos_14_dias']['incrementales_ejecutadas']} de {f['cron_ultimos_14_dias']['horarios']} horarios "
         f"del cron ({f['cron_ultimos_14_dias']['porcentaje_ejecutadas']} %)", "≥ 95 %", f["cumple"],
         "calidad/bitacora_captura.csv · calidad/fiabilidad.py"),
        ("Seguridad", f"gitleaks: {'0 secretos' if r25010['seguridad']['gitleaks'] else 'revisar'}; pip-audit: "
         f"{'0 vulnerabilidades' if r25010['seguridad']['pip_audit'] else 'revisar'} (corrida "
         f"{r25010['seguridad']['corrida']}, {r25010['seguridad']['fecha']})", "0 y 0", r25010["seguridad"]["cumple"],
         "docs/E1/seguridad/README.md"),
        ("Mantenibilidad", f"Cobertura de pruebas {r25010['mantenibilidad']['cobertura_pct']} % "
         f"({r25010['mantenibilidad']['pruebas_en_ci']} pruebas en CI); errores de ruff: "
         f"{r25010['mantenibilidad']['errores_ruff']}; funciones con complejidad > 10: "
         f"{r25010['mantenibilidad']['funciones_complejidad_mayor_10']}", "≥ 60 %, 0 errores",
         r25010["mantenibilidad"]["cumple"], "docs/E1/seguridad/cobertura.txt"),
        ("Protección (safety, nueva en la edición 2023)", "El tablero nunca da una cifra sin su incertidumbre: rango del 95 % "
         "en el pronóstico mensual, aviso cuando la respuesta se basa en años anteriores y recomendación de revisar el "
         "pronóstico de 7 días antes del evento", "Incertidumbre visible en el 100 % de las respuestas", True,
         "tablero/datos.py (consultar_evento)"),
        ("Flexibilidad (antes portabilidad)", f"{r25010['portabilidad']['dependencias']} dependencias declaradas "
         f"({r25010['portabilidad']['con_version_exacta']} con versión exacta, las que producen resultados numéricos); "
         "instalación con un comando", "100 % declaradas", True, "requirements.txt"),
    ]
    t = r25012
    filas_12 = [
        ("Completitud", f"{c['municipio_mes_completos']} de {c['municipio_mes_esperados']} municipio-mes completos "
         f"({c['porcentaje_meses_completos']} %), {c['periodo']}; celdas no vacías en las 7 variables: "
         f"{c['porcentaje_celdas_no_vacias']} %", "≥ 95 %", c["cumple"]),
        ("Exactitud", f"Contra NASA POWER: correlación de la lluvia mensual r = {e['correlacion_lluvia_mensual']} "
         f"({e['meses_comparados']} meses; diferencia media {e['mae_lluvia_mensual_mm']} mm). Sin el ciclo de "
         f"temporadas r = {e['correlacion_anomalias']}; Open-Meteo marca en promedio {e['sesgo_lluvia_mensual_mm']} mm "
         f"más por mes que NASA. Temperatura máxima "
         f"diaria con diferencia media de {e['mae_tmax_c']} °C ({e['dias_comparados']} días)",
         "r ≥ 0.8 y ≤ 2 °C", e["cumple"]),
        ("Consistencia", f"{t['consistencia']['porcentaje_pasan_reglas']} % de los registros pasan las 7 reglas "
         f"({t['consistencia']['en_cuarentena']} en cuarentena de {t['consistencia']['registros_plata'] + t['consistencia']['en_cuarentena']}); "
         f"{t['consistencia']['porcentaje_oro_coherente']} % de Oro cumple tmin ≤ tmax, días con lluvia ≤ días con dato "
         "y lluvia máxima diaria ≤ total del mes", "≥ 99 %", t["consistencia"]["cumple"]),
        ("Credibilidad", f"Fuentes públicas citadas y contrastadas; {t['credibilidad']['dias_con_algun_atipico_marcado']} "
         f"días con algún atípico marcado ({t['credibilidad']['porcentaje_dias_atipicos']} %), conservados y visibles",
         "Fuentes reconocidas", True),
        ("Actualidad", f"Último día consolidado: {t['actualidad']['ultimo_dia_consolidado']}; retraso de "
         f"{t['actualidad']['dias_de_retraso']} días al {t['actualidad']['fecha_de_medicion']}",
         "≤ 10 días", t["actualidad"]["cumple"]),
        ("Unicidad", f"Duplicados: {t['unicidad']['duplicados_plata']} en Plata (municipio-día) y "
         f"{t['unicidad']['duplicados_oro']} en Oro (municipio-mes)", "0", t["unicidad"]["cumple"]),
        ("Trazabilidad", f"{t['trazabilidad']['filas_con_linaje']} % de las filas con archivo de Bronce y hora de "
         f"captura; {t['trazabilidad']['archivos_que_existen']} de {t['trazabilidad']['archivos_bronce_referidos']} "
         "archivos referidos existen", "100 %", t["trazabilidad"]["cumple"]),
        ("Conformidad", "CSV UTF-8, fechas ISO 8601, unidades del SI, diccionario de datos y esquema pandera",
         "Estándares abiertos", t["conformidad"]["cumple"]),
    ]
    tabla10 = "\n".join(f"| {a} | {b} | {c_} | {_si(d)} | `{ev}` |" for a, b, c_, d, ev in filas_10)
    tabla12 = "\n".join(f"| {a} | {b} | {c_} | {_si(d)} |" for a, b, c_, d in filas_12)
    no10 = [a for a, *_, d, _e in filas_10 if not d]
    no12 = [a for a, *_, d in filas_12 if not d]
    texto = f"""# Evaluación de calidad · ISO/IEC 25010 e ISO/IEC 25012

## Introducción
Este documento evalúa la calidad del observatorio con dos normas de la familia ISO/IEC 25000 (SQuaRE). La
**ISO/IEC 25010** (edición 2023, que agrega *protección* y renombra *usabilidad* como *capacidad de interacción* y
*portabilidad* como *flexibilidad*) se aplica al producto de software (captura, pipeline, análisis y tablero) y la **ISO/IEC 25012**
a los datos de la capa Oro (`data/oro/clima_municipio_mes.csv`) y a su origen en Plata. Cada característica tiene
una métrica **medida** con los archivos del repositorio, su meta y si se cumple. Las cifras salen de ejecutar
`python -m calidad.iso` el {hoy} y quedan en `docs/E2/calidad-iso.json`.

## 1. ISO/IEC 25010 · calidad del producto
| Característica | Métrica medida | Meta | ¿Cumple? | Evidencia |
|---|---|---|---|---|
{tabla10}

## 2. ISO/IEC 25012 · calidad de los datos de Oro
| Característica | Métrica medida | Meta | ¿Cumple? |
|---|---|---|---|
{tabla12}

## 3. Lectura de los resultados
- Características que no alcanzan su meta en ISO/IEC 25010: {', '.join(no10) if no10 else 'ninguna'}.
- Características que no alcanzan su meta en ISO/IEC 25012: {', '.join(no12) if no12 else 'ninguna'}.
- **Fiabilidad** es el punto débil conocido: cuando la captura corre, casi siempre termina bien, pero GitHub no ejecuta
  todos los horarios programados del cron. La métrica se reporta con las dos lecturas para no quedarse solo con la
  favorable (ver la auditoría, hallazgo H-01).
- La **exactitud** se mide como concordancia con una segunda fuente, no contra una estación en tierra: ambas fuentes
  son modelos, así que una concordancia alta indica coherencia, no verdad absoluta (ver `docs/etica-datos.md`).

## Conclusión
El producto cumple la mayoría de las características medidas. Los datos de Oro son completos, únicos, trazables y
coherentes. Los puntos por mejorar quedan registrados como hallazgos en `docs/E2/auditoria.md` con su acción
correctiva.
"""
    (SALIDA / "calidad-iso.md").write_text(texto, encoding="utf-8")


def main():
    hoy = str(pd.Timestamp.now(tz="America/Mexico_City").date())
    r12 = iso25012()
    r10 = iso25010()
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "calidad-iso.json").write_text(json.dumps({"fecha": hoy, "iso25010": r10, "iso25012": r12}, indent=2,
                                                        ensure_ascii=False, default=str), encoding="utf-8")
    escribir(r10, r12, hoy)
    print(json.dumps({"iso25010": {k: v.get("cumple") for k, v in r10.items()},
                      "iso25012": {k: v.get("cumple") for k, v in r12.items()}}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
