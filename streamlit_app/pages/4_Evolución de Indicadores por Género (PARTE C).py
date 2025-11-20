import sys
from pathlib import Path
import streamlit as st
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.constants import ML_PROCESSED_DIR

st.set_page_config(page_title="P5 · Parte C", layout="wide")
st.title("P5 · Evolución de Indicadores por Género (Parte C)")

ruta_ind = ML_PROCESSED_DIR / "ml_individuos_consolidado.csv"
df = pd.read_csv(ruta_ind, sep=";") if ruta_ind.exists() else pd.DataFrame()

st.sidebar.header("Filtros")
anios = sorted(df["ANO4"].unique().tolist()) if "ANO4" in df.columns else []
trims = sorted(df["TRIMESTRE"].unique().tolist()) if "TRIMESTRE" in df.columns else []
sexos = sorted(df["CH04"].dropna().unique().tolist()) if "CH04" in df.columns else []

anio_sel = st.sidebar.multiselect("Años", anios, default=anios[-3:] if anios else [])
trim_sel = st.sidebar.multiselect("Trimestres", trims, default=trims if trims else [])
sexo_sel = st.sidebar.multiselect("Sexo (CH04)", sexos, default=sexos if sexos else [])

if df.empty:
    st.warning("No hay datos en **ml_individuos_consolidado.csv**. Procesá datos en P2.")
else:
    dff = df.copy()
    if anio_sel: dff = dff[dff["ANO4"].isin(anio_sel)]
    if trim_sel: dff = dff[dff["TRIMESTRE"].isin(trim_sel)]
    if sexo_sel: dff = dff[dff["CH04"].isin(sexo_sel)]

    st.subheader("Indicadores por género (TODO)")
    st.info("Tasas por género y brechas a lo largo del tiempo. (Cálculos y gráficos a implementar)")

    st.subheader("Vista previa de datos filtrados")
    st.dataframe(dff.head(20), use_container_width=True, hide_index=True)
