import sys
from pathlib import Path
import streamlit as st
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.constants import TIC_PROCESSED_DIR, ML_PROCESSED_DIR

st.set_page_config(page_title="P7 · Parte E", layout="wide")
st.title("P7 · Tecnología, vivienda y mercado laboral (Parte E)")

ruta_tic_ind = TIC_PROCESSED_DIR / "tic_individuos_consolidado.csv"
ruta_tic_hog = TIC_PROCESSED_DIR / "tic_hogares_consolidado.csv"
ruta_ml_ind = ML_PROCESSED_DIR / "ml_individuos_consolidado.csv"
ruta_ml_hog = ML_PROCESSED_DIR / "ml_hogares_consolidado.csv"

df_tic_ind = pd.read_csv(ruta_tic_ind, sep=";") if ruta_tic_ind.exists() else pd.DataFrame()
df_tic_hog = pd.read_csv(ruta_tic_hog, sep=";") if ruta_tic_hog.exists() else pd.DataFrame()
df_ml_ind = pd.read_csv(ruta_ml_ind, sep=";") if ruta_ml_ind.exists() else pd.DataFrame()
df_ml_hog = pd.read_csv(ruta_ml_hog, sep=";") if ruta_ml_hog.exists() else pd.DataFrame()

st.sidebar.header("Filtros")
# TIC es anual T4: filtramos por ANO4
anios_tic = sorted(df_tic_ind["ANO4"].unique().tolist()) if "ANO4" in df_tic_ind.columns else []
anio_sel = st.sidebar.selectbox("Año (TIC, T4)", anios_tic[-1] if anios_tic else None, index=len(anios_tic)-1 if anios_tic else 0)

if df_tic_ind.empty or df_tic_hog.empty:
    st.warning("Faltan consolidados TIC (individuos/hogares). Procesá datos en P2.")
else:
    st.subheader("Cruces TIC × Hogar × Mercado laboral (TODO)")
    st.info("Ejemplos a implementar: acceso a Internet/computadora vs. condición de actividad/educación; "
            "cruces con condiciones de vivienda. (Definir merges, claves y visualizaciones)")

    st.subheader("Vistas previas")
    c1, c2 = st.columns(2)
    with c1:
        st.write("TIC · Individuos (head)")
        st.dataframe(df_tic_ind.head(10), use_container_width=True, hide_index=True)
        st.write("ML · Individuos (head)")
        st.dataframe(df_ml_ind.head(10), use_container_width=True, hide_index=True)
    with c2:
        st.write("TIC · Hogares (head)")
        st.dataframe(df_tic_hog.head(10), use_container_width=True, hide_index=True)
        st.write("ML · Hogares (head)")
        st.dataframe(df_ml_hog.head(10), use_container_width=True, hide_index=True)
