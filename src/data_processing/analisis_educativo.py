import pandas as pd
from src.utils.common import agregar_grupos_edad, calcular_porcentajes, filtrar_datos
from src.utils.catalogs import name_agglomerate, name_nivel_ed
import matplotlib.pyplot as plt
import seaborn as sns
import altair as alt

# ==========================================================
# PUNTO 1 – Distribución por grupo de edad y nivel educativo
# ==========================================================

def analizar_educacion_por_edad(df, aglomerado=None, anio=None, grupo_edad=None):
    """
    Calcula la distribución de niveles educativos por grupo de edad y aglomerado.
    Retorna un DataFrame con columnas:
        - AGLOMERADO
        - grupo_edad
        - NIVEL_ED
        - cantidad
        - porcentaje
    """
    if "CH06" not in df.columns or "NIVEL_ED" not in df.columns:
        raise ValueError("El DataFrame no contiene las columnas necesarias ('CH06' o 'NIVEL_ED').")

    # Crear grupos de edad
    df = agregar_grupos_edad(df, col_edad="CH06")

    # Filtrar por aglomerado y año
    df = filtrar_datos(df, aglomerado=aglomerado, anio=anio)

    # Filtrar por grupo de edad si corresponde
    if grupo_edad is not None:
        df = df[df["grupo_edad"] == grupo_edad]

    if df.empty:
        return pd.DataFrame()

    # Calcular porcentajes de cada nivel educativo dentro del grupo
    df_resultado = calcular_porcentajes(
        df,
        categoria="NIVEL_ED",
        grupo=["AGLOMERADO", "grupo_edad"],
        peso="PONDERA"
    )
    return df_resultado




def generar_grafico_educativo(df, aglomerado, grupo_edad, nivel_ed, anio):
    """
    Genera un gráfico de barras con todos los niveles educativos de un grupo.
    Resalta el nivel seleccionado con una línea roja.
    """
    if df.empty:
        return None

    fig, ax = plt.subplots(figsize=(6,4))
    sns.barplot(
        data=df,
        x="NIVEL_ED",
        y="porcentaje",
        ax=ax,
        palette="Blues_d"
    )

    # Resaltar el nivel seleccionado
    if nivel_ed in df["NIVEL_ED"].values:
        valor = df.loc[df["NIVEL_ED"] == nivel_ed, "porcentaje"].values[0]
        ax.bar_label(ax.containers[0], fmt="%.1f%%")
        ax.axhline(valor, color="red", linestyle="--", label=f"{nivel_ed} seleccionado")
        ax.legend()

    ax.set_title(f"{aglomerado} - {grupo_edad} - {anio}")
    ax.set_ylabel("Porcentaje (%)")
    ax.set_xlabel("Nivel Educativo")
    ax.set_ylim(0, 100)
    return fig


def obtener_datos_para_ejemplo(df, aglomerado, anio, grupo_edad, nivel_ed):
    """
    Devuelve:
      - df_filtrado: DataFrame con la distribución de niveles educativos
      - fig: gráfico con todos los niveles del grupo
      - porcentaje: valor puntual del nivel educativo elegido
    """
    df_filtrado = analizar_educacion_por_edad(
        df,
        aglomerado=aglomerado,
        anio=anio,
        grupo_edad=grupo_edad
    )
    if df_filtrado.empty:
        return None, None, None

    fila = df_filtrado[df_filtrado["NIVEL_ED"] == nivel_ed]
    porcentaje = fila["porcentaje"].iloc[0] if not fila.empty else None
    fig = generar_grafico_educativo(df_filtrado, aglomerado, grupo_edad, nivel_ed, anio)
    return df_filtrado, fig, porcentaje


def resumen_tendencias(df_porcentajes, anio):
    """
    Resume tendencias educativas a nivel global (todos los aglomerados),
    mostrando en qué grupo de edad predomina cada nivel educativo.
    """
    if df_porcentajes.empty:
        return "No se encontraron datos para describir."

    descripcion = [f"📍 Tendencias educativas en el año {anio}:"]
    
    # Agrupar por nivel educativo y grupo de edad (promediando todos los aglomerados)
    for nivel, grupo in df_porcentajes.groupby("NIVEL_ED"):
        promedios = grupo.groupby("grupo_edad")["porcentaje"].mean()
        edad_max = promedios.idxmax()
        valor_max = promedios.max()
        nivel_nombre = name_nivel_ed(nivel)
        descripcion.append(
            f"- {nivel_nombre}: predomina en el grupo {edad_max} ({valor_max:.1f}%)."
        )

    return "\n".join(descripcion)



# ==========================================================
# PUNTO 2 – Comparación educativa entre dos años
# ==========================================================

def comparar_dos_anios(df, region, anio1, anio2, grupo_edad):
    """
    Compara la composición educativa de un grupo de edad en una región
    entre dos años distintos.
    """
    df1 = analizar_educacion_por_edad(df, aglomerado=region, anio=anio1, grupo_edad=grupo_edad)
    df1["anio"] = anio1

    df2 = analizar_educacion_por_edad(df, aglomerado=region, anio=anio2, grupo_edad=grupo_edad)
    df2["anio"] = anio2

    return pd.concat([df1, df2])


def grafico_vertical(df, region, grupo_edad):
    """
    Gráfico de barras vertical comparando porcentajes por nivel educativo
    entre dos años en una región y grupo de edad.
    """
    return alt.Chart(df).mark_bar().encode(
        x="NIVEL_ED:N",
        y="porcentaje:Q",
        color="anio:N",
        column="anio:N",
        tooltip=["NIVEL_ED", "porcentaje", "anio"]
    ).properties(title=f"Comparación educativa en {region} - {grupo_edad}")


def grafico_horizontal(df, region, grupo_edad):
    """
    Gráfico de barras horizontal comparando porcentajes por nivel educativo
    entre dos años en una región y grupo de edad.
    """
    return alt.Chart(df).mark_bar().encode(
        y="NIVEL_ED:N",
        x="porcentaje:Q",
        color="anio:N",
        column="anio:N",
        tooltip=["NIVEL_ED", "porcentaje", "anio"]
    ).properties(title=f"Comparación educativa en {region} - {grupo_edad}")


# ==========================================================
# PUNTO 3 – Mapas de Calor Temporales
# ==========================================================

def heatmap_por_region_y_anios(df, nivel_ed):
    """
    Genera una tabla pivot con porcentajes de un nivel educativo
    por región y año (ANO4), lista para graficar en un mapa de calor.
    """
    df_nivel = df[df["NIVEL_ED"] == nivel_ed].copy()
    res = calcular_porcentajes(
        df_nivel,
        categoria="NIVEL_ED",
        grupo=["REGION", "ANO4"],
        peso="PONDERA"
    )
    pivot = res.pivot(index="REGION", columns="ANO4", values="porcentaje").fillna(0)
    return pivot


# ==========================================================
# PUNTO 4 – Distribución de establecimientos educativos (CH11)
# ==========================================================

def distribucion_establecimientos_ninios(df, region):
    """
    Calcula la distribución porcentual de tipos de establecimiento (CH11)
    para niños de 4 a 13 años (CH10) en los aglomerados de una región.
    """
    df_r = df[(df["REGION"] == region) & (df["CH10"].between(4,13))].copy()
    res = calcular_porcentajes(
        df_r,
        categoria="CH11",
        grupo=["AGLOMERADO"],
        peso="PONDERA"
    )
    return res


def grafico_establecimientos_por_aglomerado(df_dist, region):
    """
    Genera un gráfico de barras apiladas con Altair mostrando
    la distribución de CH11 por aglomerado.
    """
    return alt.Chart(df_dist).mark_bar().encode(
        x="AGLOMERADO:N",
        y="porcentaje:Q",
        color="CH11:N",
        tooltip=["AGLOMERADO","CH11","porcentaje"]
    ).properties(title=f"Distribución CH11 en aglomerados de {region} (niños 4–13)")




