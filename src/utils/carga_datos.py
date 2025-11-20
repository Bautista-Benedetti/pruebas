# src/utils/carga_datos.py
from pathlib import Path
import re
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------
# Lectura preferente Parquet (genérica, para todas las páginas)
# ---------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def leer_parquet_o_csv(
    ruta_csv: Path,
    columns=None,
    dtype=None,
    sep: str = ";",
    categorizar=None
) -> pd.DataFrame:
    """
    Lee preferentemente Parquet (si existe) y, si no, cae a CSV.
    - columns: lista de columnas a cargar (Parquet y/o CSV).
    - dtype: dtypes a aplicar si se lee CSV.
    - categorizar: lista de columnas a convertir a 'category' si existen.
    """
    ruta_csv = Path(ruta_csv)
    ruta_parquet = ruta_csv.with_suffix(".parquet")

    if ruta_parquet.exists():
        try:
            df = pd.read_parquet(ruta_parquet, columns=columns if columns else None)
        except Exception:
            df = pd.read_parquet(ruta_parquet)
            if columns:
                df = df[[c for c in columns if c in df.columns]]
    elif ruta_csv.exists():
        try:
            df = pd.read_csv(
                ruta_csv,
                sep=sep,
                usecols=(lambda c: (c in columns)) if columns else None,
                dtype=dtype,
                engine="pyarrow",
            )
        except Exception:
            df = pd.read_csv(
                ruta_csv,
                sep=sep,
                usecols=(lambda c: (c in columns)) if columns else None,
                dtype=dtype,
            )
    else:
        return pd.DataFrame()

    if categorizar:
        for c in categorizar:
            if c in df.columns:
                df[c] = df[c].astype("category")
    return df

# Compatibilidad con páginas que esperan este nombre
@st.cache_data(show_spinner=False)
def cargar_csv_si_existe(ruta_csv: Path, sep: str = ";") -> pd.DataFrame:
    """
    Wrapper de compatibilidad: usa leer_parquet_o_csv con defaults.
    """
    return leer_parquet_o_csv(ruta_csv, sep=sep)

# ---------------------------------------------------------------------
# Inventario y consistencia de archivos RAW
# ---------------------------------------------------------------------
def _parsear_periodo(nombre: str):
    """
    Extrae (anio, trimestre) desde sufijos del tipo 'tQYY' en el nombre (insensible a mayúsculas).
    Ejemplos:
      - 'usu_individual_T124.txt' -> (2024, 1)
      - 'EPH_usu_hog_tic_t422.txt' -> (2022, 4)
    Devuelve (anio:int, trimestre:int) o (None, None) si no matchea.
    """
    m = re.search(r"[tT](\d)(\d{2})", nombre)
    if not m:
        return None, None
    trimestre = int(m.group(1))
    anio = 2000 + int(m.group(2))
    return anio, trimestre

def _detectar_tipo(nombre: str):
    """
    Devuelve 'individuos' o 'hogares' según el nombre del archivo.
    """
    n = nombre.lower()
    if ("individual" in n) or ("indiv" in n):
        return "individuos"
    if "hogar" in n:
        return "hogares"
    return None

def inventariar_raw(ml_dir: Path, tic_dir: Path) -> pd.DataFrame:
    """
    Genera un inventario de archivos crudos (ML y TIC) con:
      modulo (ML/TIC), tipo (individuos/hogares), ANO4, TRIMESTRE, filename, path
    """
    filas = []
    for modulo, base in [("ML", ml_dir), ("TIC", tic_dir)]:
        if not base.exists():
            continue
        for p in base.glob("*.txt"):
            anio, trim = _parsear_periodo(p.name)
            tipo = _detectar_tipo(p.name)
            filas.append({
                "MODULO": modulo,
                "TIPO": tipo,
                "ANO4": anio,
                "TRIMESTRE": trim,
                "FILENAME": p.name,
                "PATH": str(p),
            })
    df = pd.DataFrame(filas)
    if not df.empty:
        # Orden lógico
        cols = ["MODULO", "TIPO", "ANO4", "TRIMESTRE", "FILENAME", "PATH"]
        df = df[cols].sort_values(["MODULO", "ANO4", "TRIMESTRE", "TIPO", "FILENAME"]).reset_index(drop=True)
    return df

def reporte_consistencia(inv: pd.DataFrame) -> pd.DataFrame:
    """
    Reporte simple de consistencia:
      - ML: espera ambos tipos ('individuos' y 'hogares') por (ANO4, TRIMESTRE).
      - TIC: típicamente T4, espera ambos tipos por año.
    """
    if inv.empty:
        return pd.DataFrame()

    inv2 = inv.dropna(subset=["ANO4", "TRIMESTRE", "TIPO"]).copy()
    inv2["OK_TIPO"] = 1

    # Conteo por MODULO/ANO4/TRIMESTRE/TIPO
    base = (inv2
            .groupby(["MODULO", "ANO4", "TRIMESTRE", "TIPO"], dropna=False)["OK_TIPO"]
            .sum()
            .reset_index())

    # Pivot para ver si están ambos tipos
    pivot = (base
             .pivot_table(index=["MODULO", "ANO4", "TRIMESTRE"],
                          columns="TIPO",
                          values="OK_TIPO",
                          fill_value=0)
             .reset_index())

    # Columnas esperadas (puede faltar alguna si no hubo archivos)
    for c in ["hogares", "individuos"]:
        if c not in pivot.columns:
            pivot[c] = 0

    # Regla de consistencia: ambos presentes
    pivot["CONSISTENTE"] = (pivot["hogares"] > 0) & (pivot["individuos"] > 0)

    # Orden y tipos
    cols_out = ["MODULO", "ANO4", "TRIMESTRE", "hogares", "individuos", "CONSISTENTE"]
    pivot = pivot[cols_out].sort_values(["MODULO", "ANO4", "TRIMESTRE"]).reset_index(drop=True)
    return pivot

# ---------------------------------------------------------------------
# Guardado de archivos subidos (RAW)
# ---------------------------------------------------------------------
def guardar_archivos_subidos(archivos, ml_dir: Path, tic_dir: Path):
    """
    Guarda archivos subidos por el usuario en la carpeta RAW correspondiente.
    Heurística: si el nombre contiene 'tic' → TIC; en caso contrario → ML.
    Devuelve lista de rutas guardadas.
    """
    guardados = []
    for up in archivos:
        nombre = up.name
        destino_base = tic_dir if "tic" in nombre.lower() else ml_dir
        destino_base.mkdir(parents=True, exist_ok=True)
        destino = destino_base / nombre
        # Escritura binaria directa
        with open(destino, "wb") as f:
            f.write(up.getbuffer())
        guardados.append(destino)
    return guardados

# ---------------------------------------------------------------------
# Resumen para Streamlit
# ---------------------------------------------------------------------
def resumen_periodos(df: pd.DataFrame, titulo: str, mostrar_preview: bool = True, max_preview: int = 200):
    """
    Muestra un resumen básico en Streamlit de años y trimestres disponibles.
    """
    st.subheader(titulo)
    if df is None or df.empty:
        st.info("Sin datos disponibles.")
        return

    cols = [c for c in ["ANO4", "TRIMESTRE"] if c in df.columns]
    if len(cols) == 2:
        anios = sorted(df["ANO4"].dropna().unique().tolist())
        trms = sorted(df["TRIMESTRE"].dropna().unique().tolist())
        st.write(f"**Años presentes:** {', '.join(str(int(a)) for a in anios)}")
        st.write(f"**Trimestres presentes:** {', '.join(str(int(t)) for t in trms)}")
        conteo = (df.groupby(["ANO4", "TRIMESTRE"]).size()
                    .reset_index(name="filas")
                    .sort_values(["ANO4", "TRIMESTRE"]))
        st.dataframe(conteo, hide_index=True, use_container_width=True)
    else:
        st.write("Columnas de período no disponibles en este dataset.")

    if mostrar_preview:
        st.caption("Vista previa")
        st.dataframe(df.head(max_preview), hide_index=True, use_container_width=True)
