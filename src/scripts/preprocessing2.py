# src/scripts/preprocessing2.py
from pathlib import Path
from typing import Optional, List, Dict
import pandas as pd

from config.constants import (
    ML_DIR, TIC_DIR,
    ML_PROCESSED_DIR, TIC_PROCESSED_DIR,
    COLUMNAS_INDIVIDUOS, COLUMNAS_HOGARES,
    COLUMNAS_TIC_INDIVIDUOS, COLUMNAS_TIC_HOGARES,
    ensure_dirs,
)
from src.utils.common import agregar_grupos_edad

# ---------------------------------------------------------------------
# Utilitarios internos
# ---------------------------------------------------------------------
def _detectar_tipo(nombre_archivo: str) -> Optional[str]:
    """
    Devuelve 'individuos' o 'hogares' según el nombre del archivo (ML y TIC).
    """
    n = nombre_archivo.lower()
    if ("individual" in n) or ("indiv" in n):
        return "individuos"
    if ("hogar" in n) or ("_hog_" in n) or n.endswith("_hog.txt"):
        return "hogares"
    return None

def _leer_txt_columnas(ruta: Path, columnas_necesarias: List[str]) -> pd.DataFrame:
    """
    Lee .txt con separador ';' trayendo SOLO columnas necesarias si existen.
    Usa pyarrow si está disponible (acelera), y cae a motor por defecto si falla.
    """
    try:
        cols_arch = pd.read_csv(ruta, sep=";", nrows=0).columns.tolist()
        usecols = [c for c in columnas_necesarias if c in cols_arch]
        if not usecols:
            return pd.DataFrame()
        try:
            return pd.read_csv(ruta, sep=";", usecols=usecols, engine="pyarrow")
        except Exception:
            return pd.read_csv(ruta, sep=";", usecols=usecols)
    except Exception:
        return pd.DataFrame()

def _forzar_trimestre_tic(df: pd.DataFrame) -> pd.DataFrame:
    """
    El módulo TIC es anual (suele venir en TRIMESTRE=4). Si TRIMESTRE no está, fijamos 4.
    """
    if "TRIMESTRE" not in df.columns:
        df = df.copy()
        df["TRIMESTRE"] = 4
    return df

def _escribir_csv_atomico(df: pd.DataFrame, destino_csv: Path) -> None:
    """
    Escritura atómica: escribe a .tmp y reemplaza el destino.
    """
    destino_csv.parent.mkdir(parents=True, exist_ok=True)
    tmp = destino_csv.with_suffix(".tmp.csv")
    df.to_csv(tmp, index=False, sep=";")
    tmp.replace(destino_csv)

def _anexar_idempotente(maestro: Optional[pd.DataFrame],
                        nuevo: pd.DataFrame,
                        claves: List[str]) -> pd.DataFrame:
    """
    Concat + drop_duplicates por claves (idempotente).
    """
    if maestro is None or maestro.empty:
        return nuevo.reset_index(drop=True)
    combinado = pd.concat([maestro, nuevo], ignore_index=True)
    return combinado.drop_duplicates(subset=claves).reset_index(drop=True)

def _cargar_maestro(ruta_csv: Path) -> Optional[pd.DataFrame]:
    """
    Carga CSV existente si está; si no, None.
    """
    if ruta_csv.exists():
        try:
            return pd.read_csv(ruta_csv, sep=";")
        except Exception:
            return None
    return None

def _particionar_por_anio(df: pd.DataFrame, base_dir: Path, prefijo: str) -> None:
    """
    Escribe un parquet por cada año: {base_dir}/{prefijo}_{ANO4}.parquet
    Reescribe por año (idempotente).
    """
    base_dir.mkdir(parents=True, exist_ok=True)
    if df.empty or "ANO4" not in df.columns:
        return
    for anio, bloque in df.groupby("ANO4", sort=True):
        p = base_dir / f"{prefijo}_{int(anio)}.parquet"
        bloque.to_parquet(p, index=False)

def _escribir_salida_completa(df: pd.DataFrame, salida_csv: Path,
                              base_particiones: Path, prefijo: str) -> None:
    """
    Escribe CSV consolidado, Parquet consolidado y particiones por año (Parquet).
    """
    _escribir_csv_atomico(df, salida_csv)
    parquet_path = salida_csv.with_suffix(".parquet")
    parquet_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(parquet_path, index=False)
    _particionar_por_anio(df, base_particiones, prefijo)

# Claves de idempotencia (por dataset)
_CLAVES: Dict[str, List[str]] = {
    "ml_individuos": ["ANO4", "TRIMESTRE", "CODUSU", "NRO_HOGAR", "COMPONENTE"],
    "ml_hogares":    ["ANO4", "TRIMESTRE", "CODUSU", "NRO_HOGAR"],
    "tic_individuos":["ANO4", "TRIMESTRE", "CODUSU", "NRO_HOGAR", "COMPONENTE"],
    "tic_hogares":   ["ANO4", "TRIMESTRE", "CODUSU", "NRO_HOGAR"],
}

# ---------------------------------------------------------------------
# Consolidadores (CSV + Parquet + particiones por año)
# ---------------------------------------------------------------------
def consolidar_ml_individuos() -> None:
    """
    Consolida ML Individuos: lee RAW, agrega grupo_edad si hay CH06, une idempotente,
    escribe CSV + Parquet y particiona por año.
    """
    ensure_dirs()
    salida = ML_PROCESSED_DIR / "ml_individuos_consolidado.csv"
    base_part = ML_PROCESSED_DIR / "ml_individuos_por_anio"
    maestro = _cargar_maestro(salida)
    partes = []

    for archivo in sorted(Path(ML_DIR).glob("*.txt")):
        if _detectar_tipo(archivo.name) != "individuos":
            continue
        df = _leer_txt_columnas(archivo, COLUMNAS_INDIVIDUOS)
        if df.empty:
            continue
        if "CH06" in df.columns:
            df = agregar_grupos_edad(df, col_edad="CH06")
        partes.append(df)

    if not partes:
        print("[ML-IND] Sin novedades.")
        return

    nuevo = pd.concat(partes, ignore_index=True)
    actualizado = _anexar_idempotente(maestro, nuevo, _CLAVES["ml_individuos"])

    _escribir_salida_completa(actualizado, salida, base_part, "ml_individuos")
    print(f"[ML-IND] OK → {salida.name}, parquet y particiones por año actualizados.")

def consolidar_ml_hogares() -> None:
    """
    Consolida ML Hogares: lee RAW, une idempotente, escribe CSV + Parquet y particiona por año.
    """
    ensure_dirs()
    salida = ML_PROCESSED_DIR / "ml_hogares_consolidado.csv"
    base_part = ML_PROCESSED_DIR / "ml_hogares_por_anio"
    maestro = _cargar_maestro(salida)
    partes = []

    for archivo in sorted(Path(ML_DIR).glob("*.txt")):
        if _detectar_tipo(archivo.name) != "hogares":
            continue
        df = _leer_txt_columnas(archivo, COLUMNAS_HOGARES)
        if df.empty:
            continue
        partes.append(df)

    if not partes:
        print("[ML-HOG] Sin novedades.")
        return

    nuevo = pd.concat(partes, ignore_index=True)
    actualizado = _anexar_idempotente(maestro, nuevo, _CLAVES["ml_hogares"])

    _escribir_salida_completa(actualizado, salida, base_part, "ml_hogares")
    print(f"[ML-HOG] OK → {salida.name}, parquet y particiones por año actualizados.")

def consolidar_tic_individuos() -> None:
    """
    Consolida TIC Individuos (anual, T4): lee RAW, fuerza TRIMESTRE=4 si falta,
    agrega grupo_edad si hay CH06, une idempotente, escribe CSV + Parquet y particiona.
    """
    ensure_dirs()
    salida = TIC_PROCESSED_DIR / "tic_individuos_consolidado.csv"
    base_part = TIC_PROCESSED_DIR / "tic_individuos_por_anio"
    maestro = _cargar_maestro(salida)
    partes = []

    for archivo in sorted(Path(TIC_DIR).glob("*.txt")):
        if _detectar_tipo(archivo.name) != "individuos":
            continue
        df = _leer_txt_columnas(archivo, COLUMNAS_TIC_INDIVIDUOS)
        if df.empty:
            continue
        df = _forzar_trimestre_tic(df)
        if "CH06" in df.columns:
            df = agregar_grupos_edad(df, col_edad="CH06")
        partes.append(df)

    if not partes:
        print("[TIC-IND] Sin novedades (T4 anual).")
        return

    nuevo = pd.concat(partes, ignore_index=True)
    actualizado = _anexar_idempotente(maestro, nuevo, _CLAVES["tic_individuos"])

    _escribir_salida_completa(actualizado, salida, base_part, "tic_individuos")
    print(f"[TIC-IND] OK → {salida.name}, parquet y particiones por año actualizados.")

def consolidar_tic_hogares() -> None:
    """
    Consolida TIC Hogares (anual, T4): lee RAW, fuerza TRIMESTRE=4 si falta,
    une idempotente, escribe CSV + Parquet y particiona.
    """
    ensure_dirs()
    salida = TIC_PROCESSED_DIR / "tic_hogares_consolidado.csv"
    base_part = TIC_PROCESSED_DIR / "tic_hogares_por_anio"
    maestro = _cargar_maestro(salida)
    partes = []

    for archivo in sorted(Path(TIC_DIR).glob("*.txt")):
        if _detectar_tipo(archivo.name) != "hogares":
            continue
        df = _leer_txt_columnas(archivo, COLUMNAS_TIC_HOGARES)
        if df.empty:
            continue
        df = _forzar_trimestre_tic(df)
        partes.append(df)

    if not partes:
        print("[TIC-HOG] Sin novedades (T4 anual).")
        return

    nuevo = pd.concat(partes, ignore_index=True)
    actualizado = _anexar_idempotente(maestro, nuevo, _CLAVES["tic_hogares"])

    _escribir_salida_completa(actualizado, salida, base_part, "tic_hogares")
    print(f"[TIC-HOG] OK → {salida.name}, parquet y particiones por año actualizados.")
