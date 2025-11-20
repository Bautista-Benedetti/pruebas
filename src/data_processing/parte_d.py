# src/data_processing/parte_d.py
from pathlib import Path
import pandas as pd

# ----------------------------
# Mapeos y clasificaciones
# ----------------------------
def map_condicion_propiedad(ii7: pd.Series) -> pd.Series:
    """
    Integra II7 en 5 categorías:
      1 propietario: 1,2
      2 inquilino: 3
      3 ocupante con pago: 4,5
      4 ocupante sin pago: 6,7
      5 en sucesión: 8
    """
    return pd.Series(ii7).map({
        1: 1, 2: 1,
        3: 2,
        4: 3, 5: 3,
        6: 4, 7: 4,
        8: 5
    })

def map_servicios(iv7: pd.Series, ii8: pd.Series) -> pd.Series:
    """
    Acceso a servicios (IV7 agua, II8 gas):
      1 (buena):   IV7=1 y II8=1
      2 (regular): IV7=2 y II8=2
      3 (mala):    IV7=2 y II8=3
    Cualquier otra combinación -> NaN
    """
    s = pd.Series(0, index=iv7.index, dtype="float64")
    s[:] = pd.NA
    mask1 = (iv7 == 1) & (ii8 == 1)
    mask2 = (iv7 == 2) & (ii8 == 2)
    mask3 = (iv7 == 2) & (ii8 == 3)
    s[mask1] = 1
    s[mask2] = 2
    s[mask3] = 3
    return s

def _hogar_key(df: pd.DataFrame) -> pd.DataFrame:
    """Asegura claves básicas presentes; no crea nuevas si faltan en columnas."""
    # Solo devuelve el DF tal cual; las funciones de análisis validan columnas necesarias.
    return df

# ----------------------------
# Uniones y bases
# ----------------------------
def unir_individuos_hogares(df_ind: pd.DataFrame, df_hog: pd.DataFrame) -> pd.DataFrame:
    """
    Une individuos con hogares por claves (ANO4, TRIMESTRE, CODUSU, NRO_HOGAR).
    Mantiene solo columnas necesarias para Parte D.
    """
    req_ind = {"ANO4","TRIMESTRE","CODUSU","NRO_HOGAR","COMPONENTE","CH06","ESTADO","NIVEL_ED","REGION","AGLOMERADO"}
    req_hog = {"ANO4","TRIMESTRE","CODUSU","NRO_HOGAR","IV1","IV3","IV7","II7","II8","REGION","AGLOMERADO"}

    faltan_ind = req_ind - set(df_ind.columns)
    faltan_hog = req_hog - set(df_hog.columns)
    if faltan_ind:
        raise ValueError(f"Faltan columnas en individuos: {sorted(faltan_ind)}")
    if faltan_hog:
        raise ValueError(f"Faltan columnas en hogares: {sorted(faltan_hog)}")

    claves = ["ANO4","TRIMESTRE","CODUSU","NRO_HOGAR"]
    cols_hog_keep = ["IV1","IV3","IV7","II7","II8","REGION","AGLOMERADO"]  # claves se suman al merge
    base = pd.merge(
        df_ind.copy(), 
        df_hog[claves + cols_hog_keep].copy(),
        on=claves,
        how="inner",
        validate="m:1"
    )

    # Derivadas necesarias para los análisis
    base["COND_PROP"] = map_condicion_propiedad(base["II7"])
    base["ACC_SERV"]  = map_servicios(base["IV7"], base["II8"])
    return base

# ----------------------------
# (1) Pisos vs situación laboral y densidad
# ----------------------------
def analisis_d1(base_ind_hog: pd.DataFrame, anios: list, nivel_geo: str = "REGION") -> pd.DataFrame:
    """
    Entrada: base unida (individuos+hogares).
    Filtro: años en `anios`, IV3 ∈ {1,2,3}.
    Cálculos por (nivel_geo, IV3):
      - porcentaje_hogares_con_empleo: hogares con >=1 ocupado (ESTADO==1) entre los hogares con >=1 persona >=14.
      - densidad_ocupacional: (personas por hogar) promedio del grupo.
    Nota: 'personas por hogar' se calcula como cantidad de componentes por hogar (todas las edades).
    """
    if nivel_geo not in ("REGION","AGLOMERADO"):
        raise ValueError("nivel_geo debe ser 'REGION' o 'AGLOMERADO'.")

    df = base_ind_hog.copy()
    df = df[df["ANO4"].isin(anios)]
    df = df[df["IV3"].isin([1,2,3])]

    # Tamaño del hogar (conteo de componentes por hogar)
    claves_hogar = ["ANO4","TRIMESTRE","CODUSU","NRO_HOGAR"]
    tam_hogar = (
        df.groupby(claves_hogar)["COMPONENTE"]
          .nunique().reset_index(name="tam_hogar")
    )

    # Hogares con al menos una persona >=14
    hay_14 = (
        df.assign(es_14=(df["CH06"] >= 14))
          .groupby(claves_hogar)["es_14"].max()
          .reset_index(name="hogar_con_14o_mas")
    )

    # Hogares con al menos un ocupado (entre >=14)
    ocupado = (
        df.assign(es_14=(df["CH06"] >= 14),
                  es_ocup=(df["ESTADO"] == 1))
          .groupby(claves_hogar)
          .apply(lambda x: bool(((x["es_14"]) & (x["es_ocup"])).any()))
          .reset_index(name="hogar_con_ocupado")
    )

    # Atributos del hogar (únicos): IV3 y geo
    attrs = (
        df.groupby(claves_hogar, as_index=False)
          [[nivel_geo,"IV3"]].first()
    )

    hog = attrs.merge(tam_hogar, on=claves_hogar, how="left") \
               .merge(hay_14,   on=claves_hogar, how="left") \
               .merge(ocupado,  on=claves_hogar, how="left")

    # Quedarse con hogares que tienen al menos una persona >=14
    hog = hog[hog["hogar_con_14o_mas"] == True]

    # Agregados por nivel_geo + IV3
    grp = hog.groupby([nivel_geo, "IV3"], dropna=False)
    res = grp.agg(
        hogares=("IV3","size"),
        hogares_con_ocupado=("hogar_con_ocupado","sum"),
        densidad_ocupacional=("tam_hogar","mean"),
    ).reset_index()

    res["porcentaje_hogares_con_empleo"] = 100 * res["hogares_con_ocupado"] / res["hogares"]
    # Ordenar columnas
    res = res[[nivel_geo,"IV3","hogares","hogares_con_ocupado","porcentaje_hogares_con_empleo","densidad_ocupacional"]]
    return res.sort_values([nivel_geo,"IV3"]).reset_index(drop=True)

# ----------------------------
# (2) Nivel educativo del hogar vs condiciones
# ----------------------------
def _nivel_educativo_hogar(base_ind_hog: pd.DataFrame) -> pd.DataFrame:
    """
    'Nivel educativo completo mayor alcanzado del hogar' = máximo NIVEL_ED entre miembros >=14.
    Devuelve DF por hogar con NIVEL_ED_HOG (numérico).
    """
    claves_hogar = ["ANO4","TRIMESTRE","CODUSU","NRO_HOGAR"]
    df14 = base_ind_hog[base_ind_hog["CH06"] >= 14]
    niv_max = (df14.groupby(claves_hogar)["NIVEL_ED"]
                    .max()
                    .reset_index(name="NIVEL_ED_HOG"))
    return niv_max

def analisis_d2(base_ind_hog: pd.DataFrame, nivel_geo: str, anio: int) -> pd.DataFrame:
    """
    Usuario elige 'REGION' o 'AGLOMERADO' y un año. Se toma TRIMESTRE=1.
    Cruces por hogar:
      - NIVEL_ED_HOG (max >=14)
      - IV1 (tipo vivienda), COND_PROP (II7 mapeado), ACC_SERV (map_servicios)
    Devuelve tabla agregada por (nivel_geo, NIVEL_ED_HOG, IV1, COND_PROP, ACC_SERV) con conteos y % fila.
    """
    if nivel_geo not in ("REGION","AGLOMERADO"):
        raise ValueError("nivel_geo debe ser 'REGION' o 'AGLOMERADO'.")

    df = base_ind_hog.copy()
    df = df[(df["ANO4"] == anio) & (df["TRIMESTRE"] == 1)]

    claves_hogar = ["ANO4","TRIMESTRE","CODUSU","NRO_HOGAR"]

    # Atributos únicos del hogar
    attrs = (df.groupby(claves_hogar, as_index=False)
               [[nivel_geo,"IV1","COND_PROP","ACC_SERV"]].first())

    # Nivel educativo del hogar
    niv = _nivel_educativo_hogar(df)

    base_hog = attrs.merge(niv, on=claves_hogar, how="left")

    # Agregado
    group_cols = [nivel_geo, "NIVEL_ED_HOG", "IV1", "COND_PROP", "ACC_SERV"]
    res = (base_hog.groupby(group_cols)
                    .size()
                    .reset_index(name="hogares"))
    # % por fila dentro de (nivel_geo, NIVEL_ED_HOG)
    res["pct_en_grupo"] = res.groupby([nivel_geo, "NIVEL_ED_HOG"])["hogares"].apply(lambda s: 100*s/s.sum())
    return res.sort_values(group_cols).reset_index(drop=True)

# ----------------------------
# (3) Datos para mapa por aglomerado (año elegido)
# ----------------------------
def datos_mapa_d3(base_ind_hog: pd.DataFrame, anio: int) -> pd.DataFrame:
    """
    Para cada AGLOMERADO en el año elegido (TRIMESTRE=1):
      - color_val: NIVEL_ED_HOG promedio (proxy para color)
      - size_val:  ACC_SERV promedio (proxy para tamaño)
    Devuelve: AGLOMERADO, color_val, size_val
    """
    df = base_ind_hog[(base_ind_hog["ANO4"] == anio) & (base_ind_hog["TRIMESTRE"] == 1)]
    claves_hogar = ["ANO4","TRIMESTRE","CODUSU","NRO_HOGAR"]

    attrs = (df.groupby(claves_hogar, as_index=False)[["AGLOMERADO","ACC_SERV"]].first())
    niv = _nivel_educativo_hogar(df)

    base_hog = attrs.merge(niv, on=claves_hogar, how="left")

    mapa = (base_hog.groupby("AGLOMERADO")
                    .agg(color_val=("NIVEL_ED_HOG","mean"),
                         size_val=("ACC_SERV","mean"),
                         hogares=("AGLOMERADO","size"))
                    .reset_index())
    return mapa
