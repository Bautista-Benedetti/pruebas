import sys
from pathlib import Path
import pandas as pd
import streamlit as st

# -------------------------------
# 0) Asegurar imports del proyecto
# -------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from config.constants import ML_PROCESSED_DIR
from src.data_processing.parte_d import (
    unir_individuos_hogares,
    analisis_d1, analisis_d2, datos_mapa_d3
)

st.set_page_config(page_title="P6 · Parte D", layout="wide")
st.title("P6 · Condiciones de habitabilidad de los hogares (Parte D)")

# -------------------------------
# Carga de consolidados
# -------------------------------
ruta_ind = ML_PROCESSED_DIR / "ml_individuos_consolidado.csv"
ruta_hog = ML_PROCESSED_DIR / "ml_hogares_consolidado.csv"

df_ind = pd.read_csv(ruta_ind, sep=";") if ruta_ind.exists() else pd.DataFrame()
df_hog = pd.read_csv(ruta_hog, sep=";") if ruta_hog.exists() else pd.DataFrame()

if df_ind.empty or df_hog.empty:
    st.warning("Faltan consolidados de Mercado Laboral (individuos/hogares). Procesá en P2.")
    st.stop()

# Unión base
try:
    base = unir_individuos_hogares(df_ind, df_hog)
except Exception as e:
    st.error(f"No se pudo unir individuos y hogares: {e}")
    st.stop()

# ===============================
# Sección 1 — Pisos vs empleo/densidad
# ===============================
st.header("1) Material del piso (IV3) vs. situación laboral y densidad")
col1, col2 = st.columns([1,2], gap="large")

with col1:
    anios_disponibles = sorted(base["ANO4"].dropna().unique().tolist())
    # sugerencia: tomar 4 años consecutivos (últimos 4 disponibles por defecto)
    default_4 = anios_disponibles[-4:] if len(anios_disponibles) >= 4 else anios_disponibles
    anios_sel = st.multiselect("Años (4 consecutivos)", anios_disponibles, default=default_4)
    nivel_geo = st.radio("Nivel geográfico", options=["REGION","AGLOMERADO"], index=0, horizontal=False)

with col2:
    if not anios_sel:
        st.info("Seleccioná al menos un año.")
    else:
        d1 = analisis_d1(base, anios_sel, nivel_geo=nivel_geo)
        st.subheader("Resultados")
        st.dataframe(d1, use_container_width=True, hide_index=True)

        # Exportar CSV
        st.download_button(
            label="⬇️ Exportar CSV (Pisos vs Empleo/Densidad)",
            data=d1.to_csv(index=False).encode("utf-8"),
            file_name="parteD_1_pisos_empleo_densidad.csv",
            mime="text/csv"
        )

st.divider()

# ===============================
# Sección 2 — Nivel educativo vs condiciones vivienda
# ===============================
st.header("2) Nivel educativo del hogar vs condiciones de vivienda/servicios")
c1, c2 = st.columns([1,2], gap="large")

with c1:
    nivel_geo2 = st.radio("Nivel geográfico (análisis 2)", options=["REGION","AGLOMERADO"], index=0, horizontal=False, key="niv2")
    anios_disponibles2 = sorted(base["ANO4"].dropna().unique().tolist())
    anio_sel2 = st.selectbox("Año (usa TRIMESTRE = 1)", options=anios_disponibles2, index=len(anios_disponibles2)-1 if anios_disponibles2 else 0)

with c2:
    if anio_sel2 is None:
        st.info("Elegí un año.")
    else:
        d2 = analisis_d2(base, nivel_geo=nivel_geo2, anio=int(anio_sel2))
        st.subheader("Resultados (conteos y % dentro de cada grupo)")
        st.dataframe(d2, use_container_width=True, hide_index=True)

        st.download_button(
            label="⬇️ Exportar CSV (Educación × Condiciones)",
            data=d2.to_csv(index=False).encode("utf-8"),
            file_name="parteD_2_educacion_condiciones.csv",
            mime="text/csv"
        )

st.divider()

# ===============================
# Sección 3 — Mapa por aglomerado
# ===============================
st.header("3) Mapa — Aglomerados (año, TRIM=1)")

anios_mapa = sorted(base["ANO4"].dropna().unique().tolist())
anio_mapa = st.selectbox("Año para mapa", options=anios_mapa, index=len(anios_mapa)-1 if anios_mapa else 0)

d3 = pd.DataFrame()
if anio_mapa is not None:
    d3 = datos_mapa_d3(base, int(anio_mapa))

# Intento de mapa simple: requiere un archivo de coordenadas de aglomerados en data/geo/aglomerados.csv
# con columnas: AGLOMERADO, lat, lon
geo_path = PROJECT_ROOT / "data" / "geo" / "aglomerados.csv"

if d3.empty:
    st.info("No hay datos para el mapa (verificá que existan hogares en TRIM=1 del año elegido).")
else:
    if not geo_path.exists():
        st.warning("Falta el archivo de coordenadas 'data/geo/aglomerados.csv' (AGLOMERADO, lat, lon). Se muestra tabla.")
        st.dataframe(d3, use_container_width=True, hide_index=True)
    else:
        coords = pd.read_csv(geo_path)
        if not {"AGLOMERADO","lat","lon"}.issubset(coords.columns):
            st.warning("El archivo de coordenadas no tiene columnas {AGLOMERADO, lat, lon}. Se muestra tabla.")
            st.dataframe(d3, use_container_width=True, hide_index=True)
        else:
            df_map = d3.merge(coords, on="AGLOMERADO", how="left")
            faltan = df_map["lat"].isna().sum()
            if faltan > 0:
                st.warning(f"Faltan coordenadas para {faltan} aglomerado(s). Se muestran igual en tabla.")
            st.subheader("Datos para mapa")
            st.dataframe(df_map, use_container_width=True, hide_index=True)
            st.caption("Sugerencia: podés mapear con Folium/pydeck más adelante (Clase 9).")
