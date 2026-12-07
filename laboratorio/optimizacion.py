"""E3 · Optimizacion medida antes / despues: Plata en CSV comprimido (antes) contra Parquet (despues).

Por que este cambio: en el experimento factorial de E2 la combinacion mas rapida fue Parquet + 1 hilo + lector json.
El pipeline ya leia con 1 hilo y json; lo unico que faltaba era el formato de salida de Plata.

Que se mide (cada corrida en un proceso nuevo, sobre una copia temporal del repositorio; nunca toca data/ real):
  - tiempo total del pipeline Bronce -> Plata -> Oro (s)
  - tiempo de escritura de Plata (s) y tiempo de lectura de Plata como la hace el tablero (s)
  - memoria pico del proceso (MB) y tamano del archivo de Plata (MB)
  - errores: corridas que fallan y si Oro sale identico en los dos formatos (el cambio no debe alterar resultados)
Diseno: 5 corridas por formato, alternadas en orden aleatorio con semilla fija; se descarta un calentamiento.

Uso:  python -m laboratorio.optimizacion            # escribe docs/E3/optimizacion.md (requiere pyarrow)
      python -m laboratorio.optimizacion corrida csv|parquet <carpeta>   # una corrida (la usa el modo normal)
"""
import hashlib
import json
import random
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "E3"
SEMILLA = 20261206
REPETICIONES = 5
ORO = ["data/oro/clima_municipio_mes.csv", "data/oro/clima_zona_mes.csv"]


def _huella(ruta):
    return hashlib.sha256(Path(ruta).read_bytes()).hexdigest()[:16]


def corrida(formato, carpeta):
    """Una corrida en este proceso; imprime un JSON con las mediciones."""
    from pipeline import ejecutar
    carpeta = Path(carpeta)
    t0 = time.perf_counter()
    r = ejecutar.correr(carpeta, formato_plata=formato)
    total = time.perf_counter() - t0
    ruta = carpeta / r["archivo_plata"]
    t1 = time.perf_counter()
    plata = ejecutar.leer_plata(carpeta)
    lectura = time.perf_counter() - t1
    print(json.dumps({
        "formato": formato, "tiempo_total_s": round(total, 3),
        "escritura_plata_s": r["segundos_escritura_plata"], "lectura_plata_s": round(lectura, 3),
        "memoria_mb": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
        "tamano_mb": round(ruta.stat().st_size / 1e6, 3), "filas_plata": len(plata),
        "oro": {o: _huella(carpeta / o) for o in ORO},
    }))


def preparar(destino):
    """Copia temporal minima: Bronce y la configuracion; el pipeline escribe ahi su Plata y su Oro."""
    for sub in ["data/bronce", "config"]:
        if (RAIZ / sub).exists():
            shutil.copytree(RAIZ / sub, destino / sub)
    (destino / "docs" / "E1").mkdir(parents=True, exist_ok=True)


def aislada(formato):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        preparar(tmp)
        p = subprocess.run([sys.executable, "-m", "laboratorio.optimizacion", "corrida", formato, str(tmp)],
                           cwd=RAIZ, capture_output=True, text=True)
        if p.returncode != 0:
            return {"formato": formato, "error": p.stderr.strip().splitlines()[-1] if p.stderr else "falla"}
        return json.loads(p.stdout.strip().splitlines()[-1])


def todo():
    try:
        import pyarrow  # noqa: F401
    except ImportError:
        sys.exit("pyarrow no esta instalado: correr en GitHub Actions (flujo 'optimizacion').")
    orden = ["csv", "parquet"] * REPETICIONES
    random.Random(SEMILLA).shuffle(orden)
    aislada("csv")  # calentamiento (se descarta)
    filas = []
    for i, f in enumerate(orden, 1):
        filas.append({"orden": i, **aislada(f)})
        print(f"{i}/{len(orden)} {f}: {filas[-1].get('tiempo_total_s', filas[-1].get('error'))}", flush=True)
    d = pd.DataFrame(filas)
    SALIDA.mkdir(parents=True, exist_ok=True)
    d.drop(columns=["oro"], errors="ignore").to_csv(SALIDA / "optimizacion_corridas.csv", index=False)
    escribir(d)


def mejoras(ok):
    """Frase automatica: que metricas bajaron y cuales subieron (menor es mejor en todas)."""
    nombres = {"tiempo_total_s": "tiempo total", "escritura_plata_s": "escritura", "lectura_plata_s": "lectura",
               "memoria_mb": "memoria", "tamano_mb": "tamano del archivo"}
    medias = ok.groupby("formato")[list(nombres)].mean()
    bajo = [n for c, n in nombres.items() if medias.loc["parquet", c] < medias.loc["csv", c]]
    subio = [n for c, n in nombres.items() if medias.loc["parquet", c] > medias.loc["csv", c]]
    return (f"Con Parquet bajaron: {', '.join(bajo) or 'ninguna'}. Subieron: {', '.join(subio) or 'ninguna'}. "
            "Un cambio con p >= 0.05 no se distingue del ruido de la maquina.")


def escribir(d):
    errores = int(d["error"].notna().sum()) if "error" in d else 0
    ok = d[d["error"].isna()] if "error" in d else d
    huellas = {json.dumps(h, sort_keys=True) for h in ok["oro"]}
    metricas = [("tiempo_total_s", "Tiempo total del pipeline (s)"), ("escritura_plata_s", "Escritura de Plata (s)"),
                ("lectura_plata_s", "Lectura de Plata, como el tablero (s)"), ("memoria_mb", "Memoria pico (MB)"),
                ("tamano_mb", "Tamano del archivo de Plata (MB)")]
    renglones = []
    for col, nombre in metricas:
        a, b = ok.loc[ok["formato"] == "csv", col], ok.loc[ok["formato"] == "parquet", col]
        cambio = (b.mean() - a.mean()) / a.mean() * 100
        p = stats.ttest_ind(a, b, equal_var=False).pvalue if a.std() > 0 or b.std() > 0 else float("nan")
        renglones.append(f"| {nombre} | {a.mean():.3f} ± {a.std():.3f} | {b.mean():.3f} ± {b.std():.3f} | "
                         f"{cambio:+.1f} % | {'—' if np.isnan(p) else f'{p:.4f}'} |")
    igual = "idéntico byte a byte en todas las corridas" if len(huellas) == 1 else "DISTINTO entre corridas: revisar"
    t_a = ok.loc[ok["formato"] == "csv", "tiempo_total_s"].mean()
    t_b = ok.loc[ok["formato"] == "parquet", "tiempo_total_s"].mean()
    texto = f"""# E3 · Optimización medida: Plata en Parquet

Generado por `python -m laboratorio.optimizacion` el {datetime.now(timezone.utc).isoformat(timespec="seconds")}
(GitHub Actions, Python {sys.version.split()[0]}).

## Qué se cambió y por qué
En el experimento factorial de E2 ([experimento.md](../E2/experimento.md)) la combinación más rápida fue
**Parquet + 1 hilo + lector `json`**. El pipeline ya leía Bronce con 1 hilo y `json`; faltaba el formato de salida.
Desde E3, `pipeline/ejecutar.py` guarda Plata como `data/plata/clima_diario.parquet` y el tablero la lee con
`leer_plata()`. Si `pyarrow` no está instalado, el pipeline vuelve a CSV comprimido sin fallar.

## Método
{REPETICIONES} corridas por formato en orden aleatorio (semilla {SEMILLA}), cada una en un proceso nuevo y sobre una
copia temporal de Bronce; se descartó una corrida de calentamiento. Prueba *t* de Welch para comparar medias.

## Resultados (media ± desviación estándar)
| Métrica | Antes: CSV comprimido | Después: Parquet | Cambio | p (Welch) |
|---|---|---|---|---|
{chr(10).join(renglones)}

- **Errores:** {errores} corridas fallidas de {len(d)}.
- **Resultados iguales:** Oro {igual}
  ({len(ok)} corridas comparadas; huella SHA-256 de `clima_municipio_mes.csv` y `clima_zona_mes.csv`).

## Conclusión
El pipeline completo pasó de {t_a:.3f} s a {t_b:.3f} s ({(t_b - t_a) / t_a * 100:+.1f} %).
{mejoras(ok)}
"""
    (SALIDA / "optimizacion.md").write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "corrida":
        corrida(sys.argv[2], sys.argv[3])
    else:
        todo()
