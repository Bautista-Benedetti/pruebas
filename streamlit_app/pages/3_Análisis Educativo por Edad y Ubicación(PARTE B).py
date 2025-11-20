from pathlib import Path
import sys
import streamlit as st
import pandas as pd
import altair as alt

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT_DIR))

from config.constants import ML_PROCESSED_DIR
from src.utils.carga_datos import leer_parquet_o_csv
import src.data_processing.analisis_educativo as ae
from src.utils.common import normalizar_individuos
from src.utils.catalogs import AGGLOMERATE_NAMES, name_agglomerate, COLUMN_NAMES_MAP

# ----------------------------------------------------------
# Estilos
# ----------------------------------------------------------
st.markdown("""
    <style>
        .titulo-principal {
            font-size: 32px;
            font-weight: bold;
            color: #2E86C1;
            text-align: center;
        }
        .destacado {
            font-size: 18px;
            color: #1F618D;
        }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="titulo-principal">📊 Análisis Educativo por Edad y Ubicación</p>', unsafe_allow_html=True)

# ----------------------------------------------------------
# Configuración inicial
# ----------------------------------------------------------
ML_INDIV_POR_ANIO = ML_PROCESSED_DIR / "ml_individuos_por_anio"
ANIO_ANALISIS = 2024
ruta_parquet = ML_INDIV_POR_ANIO / f"ml_individuos_{ANIO_ANALISIS}.parquet"

df = leer_parquet_o_csv(
    ruta_csv=ruta_parquet,
    categorizar=["REGION", "AGLOMERADO", "NIVEL_ED"]
)

# Normalizar columnas y valores
df = normalizar_individuos(df)

if df.empty:
    st.error(f"❌ No hay registros disponibles para el año {ANIO_ANALISIS}.")
    st.stop()

st.divider()

# ==========================================================
# PUNTO 1 – Distribución por grupo de edad y nivel educativo
# ==========================================================
st.markdown("### 📈 Distribución por grupo de edad y nivel educativo")

df_general = ae.analizar_educacion_por_edad(df, anio=ANIO_ANALISIS)

if df_general.empty:
    st.warning("⚠ No se encontraron resultados para este análisis.")
else:
    df_mostrar = df_general.rename(columns=COLUMN_NAMES_MAP)
    df_mostrar["Porcentaje"] = df_mostrar["Porcentaje"].apply(lambda x: f"{x:.1f}%")
    st.dataframe(df_mostrar, use_container_width=True)

    # Resumen global
    st.success("📝 Resumen de tendencias:")
    st.markdown(ae.resumen_tendencias(df_general, ANIO_ANALISIS))

st.divider()

# ----------------------------------------------------------
# Ejemplo  (aglomerado + grupo edad + nivel educativo)
# ----------------------------------------------------------
st.markdown("### 🧪 Seleccionar aglomerado, grupo y nivel educativo")

aglomerados_nombres = sorted({name_agglomerate(code) for code in df["AGLOMERADO"].unique()})

col1, col2, col3 = st.columns(3)
with col1:
    aglomerado_nombre = st.selectbox("🏙️ Aglomerado", aglomerados_nombres)
with col2:
    grupo_edad = st.selectbox("👥 Grupo de edad", sorted(df_general["grupo_edad"].unique()))
with col3:
    nivel_ed = st.selectbox("🎓 Nivel educativo", sorted(df_general["NIVEL_ED"].unique()))

mostrar_tabla = st.checkbox("📁 Mostrar datos fuente")

aglomerado_codigo = next((code for code, nombre in AGGLOMERATE_NAMES.items() if nombre == aglomerado_nombre), None)

df_ejemplo, fig, porcentaje = ae.obtener_datos_para_ejemplo(
    df,
    aglomerado_codigo,
    ANIO_ANALISIS,
    grupo_edad,
    nivel_ed
)

if df_ejemplo is None:
    st.warning("⚠ No hay datos disponibles para esa combinación.")
else:
    chart = alt.Chart(df_ejemplo).mark_bar().encode(
        x="NIVEL_ED:N",
        y="porcentaje:Q",
        tooltip=["NIVEL_ED", "porcentaje"]
    ).properties(
        title=f"{aglomerado_nombre} - {grupo_edad} - {ANIO_ANALISIS}"
    )
    st.altair_chart(chart, use_container_width=True)

    if mostrar_tabla:
        st.markdown("#### 📂 Datos fuente")
        st.dataframe(df_ejemplo, use_container_width=True)

    fila = df_ejemplo[df_ejemplo["NIVEL_ED"] == nivel_ed]
    if not fila.empty:
        porcentaje = fila["porcentaje"].iloc[0]
        st.success(
            f"📍 En el aglomerado **{aglomerado_nombre}**, para personas de **{grupo_edad}**, "
            f"el **{porcentaje:.2f}%** tiene **{nivel_ed}** completo en {ANIO_ANALISIS}."
        )
    else:
        st.warning(f"⚠ No se encontró porcentaje para el nivel {nivel_ed}.")

st.divider()
st.caption("🔍 Fuente: Datos educativos procesados para análisis estadístico.")



# ==========================================================
# PUNTO 2 – Comparación educativa entre dos años
# ==========================================================
st.markdown("### 📊 Comparación educativa entre dos años")

col1, col2, col3 = st.columns(3)
with col1:
    region = st.selectbox("🌍 Región", sorted(df["REGION"].unique()))
with col2:
    anio1 = st.selectbox("📅 Año 1", sorted(df["ANO4"].unique()))
with col3:
    anio2 = st.selectbox("📅 Año 2", sorted(df["ANO4"].unique()))

grupo_edad = st.selectbox("👥 Grupo de edad (comparación)", sorted(df_general["grupo_edad"].unique()))

# Tipos de visualización
show_vertical = st.checkbox("📊 Gráfico de barra vertical")
show_horizontal = st.checkbox("📊 Gráfico de barra horizontal")
show_table = st.checkbox("📁 Tabla con los datos")

df_comp = ae.comparar_dos_anios(df, region, anio1, anio2, grupo_edad)

if df_comp.empty:
    st.warning("⚠ No hay datos disponibles para esa combinación.")
else:
    if show_vertical:
        st.altair_chart(ae.grafico_vertical(df_comp, region, grupo_edad), use_container_width=True)
    if show_horizontal:
        st.altair_chart(ae.grafico_horizontal(df_comp, region, grupo_edad), use_container_width=True)
    if show_table:
        st.dataframe(df_comp, use_container_width=True)


# ==========================================================
# PUNTO 3 – Mapas de Calor Temporales
# ==========================================================
st.markdown("### 🗺️ Mapas de calor temporales (5 años)")

nivel_ed_heat = st.selectbox("🎓 Nivel educativo (heatmap)", sorted(df["NIVEL_ED"].unique()))
anios_disp = sorted(df["ANO4"].unique())
anios_sel = st.multiselect("📅 Años a analizar (mínimo 5)", anios_disp, default=anios_disp[-5:])

if len(anios_sel) < 5:
    st.warning("⚠ Seleccioná al menos 5 años.")
else:
    df_heat = df[df["ANO4"].isin(anios_sel)].copy()
    pivot = ae.heatmap_por_region_y_anios(df_heat, nivel_ed_heat)

    import seaborn as sns
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(10,6))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="Blues", vmin=0, vmax=100, ax=ax)
    ax.set_title(f"Evolución porcentual de {nivel_ed_heat} por región")
    ax.set_xlabel("Año")
    ax.set_ylabel("Región")
    st.pyplot(fig)

    st.info("El mapa de calor muestra la evolución porcentual por región. Colores más intensos indican mayor proporción.")

st.divider()

# ==========================================================
# PUNTO 4 – Distribución de establecimientos educativos (CH11)
# ==========================================================
st.markdown("### 🏫 Distribución de establecimientos educativos (niños 4–13 años)")

region_est = st.selectbox("🌍 Región (establecimientos)", sorted(df["REGION"].unique()))
df_dist = ae.distribucion_establecimientos_ninios(df, region_est)

if df_dist.empty:
    st.warning("⚠ No hay datos para esa región.")
else:
    st.altair_chart(ae.grafico_establecimientos_por_aglomerado(df_dist, region_est), use_container_width=True)
    st.markdown("#### 📂 Datos fuente")
    st.dataframe(df_dist, use_container_width=True)

    st.info("Se muestra la distribución porcentual de tipos de establecimiento (CH11) para niños de 4 a 13 años en los aglomerados de la región seleccionada.")
