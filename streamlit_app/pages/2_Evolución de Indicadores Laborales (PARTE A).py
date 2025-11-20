import sys
from pathlib import Path
import streamlit as st
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.constants import ML_PROCESSED_DIR

st.set_page_config(page_title="P3 · Parte A", layout="wide")
st.title("P3 · Evolución de Indicadores Laborales (Parte A)")

ruta_ind = ML_PROCESSED_DIR / "ml_individuos_consolidado.csv"
df = pd.read_csv(ruta_ind, sep=";") if ruta_ind.exists() else pd.DataFrame()

# Sidebar: filtros mínimos
st.sidebar.header("Filtros")
anios = sorted(df["ANO4"].unique().tolist()) if "ANO4" in df.columns else []
trims = sorted(df["TRIMESTRE"].unique().tolist()) if "TRIMESTRE" in df.columns else []
anio_sel = st.sidebar.multiselect("Años", anios, default=anios[-3:] if anios else [])
trim_sel = st.sidebar.multiselect("Trimestres", trims, default=trims if trims else [])

# Placeholder de contenido
if df.empty:
    st.warning("No hay datos en **ml_individuos_consolidado.csv**. Procesá datos en P2.")
else:
    mask = (df["ANO4"].isin(anio_sel) if anio_sel else True) & (df["TRIMESTRE"].isin(trim_sel) if trim_sel else True)
    dff = df[mask].copy()

    st.subheader("Resumen (TODO)")
    st.info("Acá van TA, TE y TD por período y su evolución. (Cálculos a implementar)")

    st.subheader("Gráficos de tendencia (TODO)")
    st.caption("Líneas por trimestre/año. (Implementar con Altair o Plotly)")

    st.subheader("Vista previa de datos filtrados")
    st.dataframe(dff.head(20), use_container_width=True, hide_index=True)
