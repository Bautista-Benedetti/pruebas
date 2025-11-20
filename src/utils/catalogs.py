COLUMN_NAMES_MAP = {
    "CODUSU": "Código de vivienda",
    "NRO_HOGAR": "Número de hogar",
    "COMPONENTE": "Número de componente",
    "ANO4": "Año",
    "TRIMESTRE": "Trimestre",
    "REGION": "Región",
    "AGLOMERADO": "Aglomerado",
    "PONDERA": "Ponderación",
    "CH04": "Sexo",
    "CH06": "Edad",
    "ESTADO": "Condición de actividad",
    "CAT_OCUP": "Categoría ocupacional",
    "NIVEL_ED": "Nivel educativo",
    "CH10": "Asistencia educativa",
    "CH11": "Tipo de establecimiento",
    "cantidad": "Cantidad",
    "porcentaje": "Porcentaje",
    "grupo_edad": "Grupo Edad"
}

AGGLOMERATE_NAMES = {
    2: "Gran La Plata",
    3: "Bahía Blanca-Cerri",
    4: "Gran Rosario",
    5: "Gran Santa Fe",
    6: "Gran Paraná",
    7: "Posadas",
    8: "Gran Resistencia",
    9: "Comodoro Rivadavia-Rada Tilly",
    10: "Gran Mendoza",
    12: "Corrientes",
    13: "Gran Córdoba",
    14: "Concordia",
    15: "Formosa",
    17: "Neuquén-Plottier",
    18: "Santiago del Estero-La Banda",
    19: "Jujuy-Palpalá",
    20: "Río Gallegos",
    22: "Gran Catamarca",
    23: "Gran Salta",
    25: "La Rioja",
    26: "Gran San Luis",
    27: "Gran San Juan",
    29: "Gran Tucumán-Tafí Viejo",
    30: "Santa Rosa-Toay",
    31: "Ushuaia-Río Grande",
    32: "Ciudad Autónoma de Buenos Aires",
    33: "Partidos del Gran Buenos Aires",
    34: "Mar del Plata",
    36: "Río Cuarto",
    38: "San Nicolás-Villa Constitución",
    91: "Rawson-Trelew",
    93: "Viedma-Carmen de Patagones",
}

REGION_NAMES = {
    1: "Gran Buenos Aires",
    40: "Noroeste",
    41: "Noreste",
    42: "Cuyo",
    43: "Pampeana",
    44: "Patagonia",
}

AGGLOMERATE_x_REGION = {
    1:[32,33],
    40:[18,19,22,23,25,29],
    41:[7,8,12,15],
    42:[10,26,27],
    43:[2,3,4,5,6,13,14,30,34,36,38],
    44:[9,17,20,31,91,93],
}

NIVEL_ED_NAMES = {
    1: "Primario incompleto",
    2: "Primario completo",
    3: "Secundario incompleto",
    4: "Secundario completo",
    5: "Superior y universitario incompleto",
    6: "Superior y universitario completo",
    7: "Sin instrucción",
    9: "Ns/Nr"
}

# Sexo
SEX_MAP = {1: "Varón", 2: "Mujer"}

# Estado laboral
ESTADO_MAP = {
    0: "No respuesta",
    1: "Ocupado",
    2: "Desocupado",
    3: "Inactivo",
    4: "Menor de 10 años"
}

# Categoría ocupacional
CAT_OCUP_MAP = {
    1: "Patrón",
    2: "Cuenta propia",
    3: "Obrero/empleado",
    4: "Trabajador familiar sin remuneración",
    9: "Ns/Nr"
}

# Asistencia educativa
CH10_MAP = {
    1: "Sí, asiste",
    2: "No asiste, pero asistió",
    3: "Nunca asistió"
}

# Tipo de establecimiento
CH11_MAP = {
    1: "Público",
    2: "Privado",
    9: "Ns/Nr"
}



def name_agglomerate(code):
    """Devuelve el nombre del aglomerado a partir del código.

    Parámetros:
        code (int | str): Código numérico del aglomerado.

    Retorna:
        str: Nombre del aglomerado o 'Aglomerado {code}' si no existe en el catálogo.
    """
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Aglomerado {code}"
    return AGGLOMERATE_NAMES.get(c, f"Aglomerado {c}")


def name_region(code):
    """Devuelve el nombre de la región a partir del código.

    Parámetros:
        code (int | str): Código numérico de la región.

    Retorna:
        str: Nombre de la región o 'Región {code}' si no existe en el catálogo.
    """
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Región {code}"
    return REGION_NAMES.get(c, f"Región {c}")

def agglomerate_x_region(code):
    ''' Devuelve el nombre de la región a partir del código del aglomerado.
        Parms: code (str): Código numérico del aglomerado.
        Returns: region (str): Nombre de la región del dict catalogs.REGION_NAMES     
    '''
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Aglomerado {code}"     
    return REGION_NAMES.get(next((key for key, value in AGGLOMERATE_x_REGION.items() if c in value), None))


def name_nivel_ed(code):
    """Devuelve la descripción del nivel educativo a partir del código.

    Parámetros:
        code (int | str): Código numérico de NIVEL_ED.

    Retorna:
        str: Descripción del nivel educativo o 'Nivel {code}' si no existe en el catálogo.
    """
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Nivel {code}"
    return NIVEL_ED_NAMES.get(c, f"Nivel {c}")


def name_sex(code):
    """Devuelve el sexo a partir del código."""
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Sexo {code}"
    return SEX_MAP.get(c, f"Sexo {c}")


def name_estado(code):
    """Devuelve la condición de actividad a partir del código."""
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Estado {code}"
    return ESTADO_MAP.get(c, f"Estado {c}")


def name_cat_ocup(code):
    """Devuelve la categoría ocupacional a partir del código."""
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Categoría {code}"
    return CAT_OCUP_MAP.get(c, f"Categoría {c}")


def name_ch10(code):
    """Devuelve la asistencia educativa a partir del código."""
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Asistencia {code}"
    return CH10_MAP.get(c, f"Asistencia {c}")


def name_ch11(code):
    """Devuelve el tipo de establecimiento a partir del código."""
    try:
        c = int(str(code).strip())
    except Exception:
        return f"Establecimiento {code}"
    return CH11_MAP.get(c, f"Establecimiento {c}")
