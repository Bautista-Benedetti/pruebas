
import os
import sys
from pathlib import Path
import pandas as pd
import streamlit as st

# -----------------------------------------------------------------------------
# 0) Bootstrap de imports del proyecto (relativo a esta página)
# -----------------------------------------------------------------------------
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# -----------------------------------------------------------------------------
# 1) Imports del proyecto
# -----------------------------------------------------------------------------
from config.constants import (
    ML_DIR, TIC_DIR,
    ML_PROCESSED_DIR, TIC_PROCESSED_DIR,
    ensure_dirs,
)
from src.utils.carga_datos import (
    leer_parquet_o_csv,
    inventariar_raw,
    reporte_consistencia,
    guardar_archivos_subidos,
    resumen_periodos,
)
from src.scripts.preprocessing2 import (
    consolidar_ml_individuos, consolidar_ml_hogares,
    consolidar_tic_individuos, consolidar_tic_hogares,
)

# -----------------------------------------------------------------------------
# 2) UI — Página
# -----------------------------------------------------------------------------
st.title("P2 · Datos utilizados")

st.markdown(
    """
Esta página muestra:
- **Inventario** de archivos RAW (Mercado Laboral y TIC).
- **Estado de consistencia** por año/trimestre (¿están *hogares* e *individuos*?).
- **Carga de nuevos archivos** y **proceso** para actualizar consolidados y **particiones por año**.
- **Resumen y vista previa** de consolidados disponibles.
"""
)

ensure_dirs()

tab1, tab2, tab3 = st.tabs(["Resumen de consolidados", "Consistencia RAW", "Cargar y procesar"])

# -----------------------------------------------------------------------------
# Tab 1 — Resumen de consolidados (lee preferentemente Parquet)
# -----------------------------------------------------------------------------
with tab1:
    st.subheader("Consolidados disponibles (lectura preferente Parquet)")
    colA, colB = st.columns(2)

    with colA:
        st.caption("ML · Individuos")
        ruta_ml_ind = ML_PROCESSED_DIR / "ml_individuos_consolidado.csv"
        df_ml_ind = leer_parquet_o_csv(ruta_ml_ind, categorizar=["REGION","AGLOMERADO","grupo_edad"])
        resumen_periodos(df_ml_ind, "ML · Individuos", mostrar_preview=True, max_preview=50)

    with colB:
        st.caption("ML · Hogares")
        ruta_ml_hog = ML_PROCESSED_DIR / "ml_hogares_consolidado.csv"
        df_ml_hog = leer_parquet_o_csv(ruta_ml_hog, categorizar=["REGION","AGLOMERADO"])
        resumen_periodos(df_ml_hog, "ML · Hogares", mostrar_preview=True, max_preview=50)

    colC, colD = st.columns(2)
    with colC:
        st.caption("TIC · Individuos (anual, suele ser T4)")
        ruta_tic_ind = TIC_PROCESSED_DIR / "tic_individuos_consolidado.csv"
        df_tic_ind = leer_parquet_o_csv(ruta_tic_ind, categorizar=["REGION","AGLOMERADO","grupo_edad"])
        resumen_periodos(df_tic_ind, "TIC · Individuos", mostrar_preview=True, max_preview=50)

    with colD:
        st.caption("TIC · Hogares (anual, suele ser T4)")
        ruta_tic_hog = TIC_PROCESSED_DIR / "tic_hogares_consolidado.csv"
        df_tic_hog = leer_parquet_o_csv(ruta_tic_hog, categorizar=["REGION","AGLOMERADO"])
        resumen_periodos(df_tic_hog, "TIC · Hogares", mostrar_preview=True, max_preview=50)

# -----------------------------------------------------------------------------
# Tab 2 — Consistencia de RAW (detectar años y trimestres disponibles)
# -----------------------------------------------------------------------------
with tab2:
    st.subheader("Inventario de archivos RAW y consistencia")

    inv = inventariar_raw(ML_DIR, TIC_DIR)
    if inv.empty:
        st.info("No se encontraron archivos RAW en las carpetas configuradas.")
    else:
        st.caption("Inventario de archivos encontrados")
        st.dataframe(inv, hide_index=True, use_container_width=True)

        st.caption("Consistencia por módulo / año / trimestre")
        rep = reporte_consistencia(inv)
        st.dataframe(rep, hide_index=True, use_container_width=True)

        # Mensajes guía (ML espera ambos tipos por trimestre; TIC espera ambos tipos por año, típicamente T4)
        if not rep.empty:
            no_ok = rep[~rep["CONSISTENTE"]]
            if not no_ok.empty:
                st.warning(
                    "Hay **períodos con faltantes**. Para considerarse consistentes, deben estar "
                    "**hogares** e **individuos** para el mismo período."
                )
            else:
                st.success("Todos los períodos listados están consistentes (hogares + individuos).")

# -----------------------------------------------------------------------------
# Tab 3 — Cargar nuevos archivos y procesar
# -----------------------------------------------------------------------------
with tab3:
    st.subheader("Subir nuevos archivos RAW y actualizar consolidados")
    st.write("Arrastrá aquí los **.txt** oficiales (EPH). Podés subir múltiples archivos a la vez.")

    archivos_subidos = st.file_uploader(
        "Seleccionar archivos .txt",
        type=["txt"],
        accept_multiple_files=True,
        key="uploader_raw"
    )

    if archivos_subidos:
        rutas_guardadas = guardar_archivos_subidos(archivos_subidos, ML_DIR, TIC_DIR)
        st.success(f"Se guardaron {len(rutas_guardadas)} archivo(s) en RAW.")
        with st.expander("Ver rutas guardadas"):
            for p in rutas_guardadas:
                st.write(str(p))

        # Mostrar inventario/consistencia actualizados tras el guardado
        inv2 = inventariar_raw(ML_DIR, TIC_DIR)
        st.caption("Inventario actualizado")
        st.dataframe(inv2, hide_index=True, use_container_width=True)
        rep2 = reporte_consistencia(inv2)
        st.caption("Consistencia actualizada")
        st.dataframe(rep2, hide_index=True, use_container_width=True)

    st.divider()
    st.write("**Procesamiento:** Actualiza CSV + Parquet consolidados y **particiones por año** en un solo paso.")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Procesar ML · Individuos", use_container_width=True):
            with st.spinner("Procesando Mercado Laboral · Individuos…"):
                consolidar_ml_individuos()
            st.success("ML · Individuos actualizado (consolidado + particiones).")

        if st.button("Procesar ML · Hogares", use_container_width=True):
            with st.spinner("Procesando Mercado Laboral · Hogares…"):
                consolidar_ml_hogares()
            st.success("ML · Hogares actualizado (consolidado + particiones).")

    with col2:
        if st.button("Procesar TIC · Individuos", use_container_width=True):
            with st.spinner("Procesando TIC · Individuos…"):
                consolidar_tic_individuos()
            st.success("TIC · Individuos actualizado (consolidado + particiones).")

        if st.button("Procesar TIC · Hogares", use_container_width=True):
            with st.spinner("Procesando TIC · Hogares…"):
                consolidar_tic_hogares()
            st.success("TIC · Hogares actualizado (consolidado + particiones).")

    st.divider()
    st.caption("Tip: Si subiste archivos y ves períodos inconsistente, verificá que estén los pares de **hogares** e **individuos** para cada período (en TIC suele ser T4).")
