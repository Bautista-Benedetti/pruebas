# src/utils/common.py
import csv
import pandas as pd
from src.utils.catalogs import (
    name_sex, name_estado, name_cat_ocup, name_ch10, name_ch11,
    name_agglomerate, name_region, name_nivel_ed
)

def agregar_grupos_edad(df, col_edad="CH06"):
    """
    Agrega una columna 'grupo_edad' con rangos:
      <20, 20-30, 30-40, 40-50, 50-60, 60+

    Intervalos con right=False (incluye el límite inferior, excluye el superior),
    por lo que 20 entra en 20-30; 60 entra en 60+.
    """
    # Incluimos menores de 20 con un límite inferior -1 para abarcar edad 0
    bins = [-1, 20, 30, 40, 50, 60, 200]
    labels = ["<20", "20-30", "30-40", "40-50", "50-60", "60+"]

    df["grupo_edad"] = pd.cut(df[col_edad], bins=bins, labels=labels, right=False)
    return df


def calcular_porcentajes(df, categoria, grupo, peso="PONDERA"):
    """
    Calcula el porcentaje de una categoría dentro de cada grupo usando ponderación.
    
    df: DataFrame con los datos
    categoria: columna de la categoría (ej. 'NIVEL_ED')
    grupo: columna o lista de columnas para agrupar
    peso: columna de ponderación (por defecto 'PONDERA')
    
    Devuelve un DataFrame con columnas:
        - las columnas del grupo
        - la categoría
        - cantidad ponderada
        - porcentaje ponderado
    """
    # Asegurarse que 'grupo' sea lista
    if isinstance(grupo, str):
        grupo = [grupo]
        
    # Sumar PONDERA por grupo y categoría
    conteo = df.groupby(grupo + [categoria], observed=True)[peso].sum().reset_index(name="cantidad")
    
    # Total por grupo
    total = conteo.groupby(grupo, observed=True)["cantidad"].transform("sum")
    
    # Calcular porcentaje ponderado
    conteo["porcentaje"] = (conteo["cantidad"] / total) * 100
    
    # Redondear
    conteo["porcentaje"] = conteo["porcentaje"].round(1)

    return conteo



def filtrar_datos(df, aglomerado=None, anio=None, grupo_edad=None, nivel_ed=None):
    """
    Filtra el DataFrame por aglomerado, año, grupo de edad y nivel educativo si se especifican.
    Si un parámetro no se pasa, no se filtra por él.
    """
    df_filtrado = df.copy()

    if aglomerado is not None:
        df_filtrado = df_filtrado[df_filtrado["AGLOMERADO"] == aglomerado]

    if anio is not None:
        df_filtrado = df_filtrado[df_filtrado["ANO4"] == anio]

    if grupo_edad is not None:
        df_filtrado = df_filtrado[df_filtrado["grupo_edad"] == grupo_edad]

    if nivel_ed is not None:
        df_filtrado = df_filtrado[df_filtrado["NIVEL_ED"] == nivel_ed]

    return df_filtrado


def normalizar_individuos(df):
    df["ANO4"] = df["ANO4"].astype(int)
    df["TRIMESTRE"] = df["TRIMESTRE"].astype(int)
    df["CH06"] = pd.to_numeric(df["CH06"], errors="coerce")  # edad
    
    df["CH04"] = df["CH04"].apply(name_sex)
    df["REGION"] = df["REGION"].apply(name_region)
    df["AGLOMERADO"] = df["AGLOMERADO"].apply(name_agglomerate)
    df["NIVEL_ED"] = df["NIVEL_ED"].apply(name_nivel_ed)
    df["ESTADO"] = df["ESTADO"].apply(name_estado)
    df["CAT_OCUP"] = df["CAT_OCUP"].apply(name_cat_ocup)
    df["CH10"] = df["CH10"].apply(name_ch10)
    df["CH11"] = df["CH11"].apply(name_ch11)
    
    return df

