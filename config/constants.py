

# config/constants.py
from pathlib import Path

# Raíz del proyecto (este archivo vive en src/)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Directorios principales
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
ML_DIR = RAW_DIR / "mercado_laboral"
TIC_DIR = RAW_DIR / "ciencia_tecnologia"
REPORTS_DIR = PROJECT_ROOT / "reports"

# Directorios de salida / procesados
PROCESSED_DIR = DATA_DIR / "processed"
ML_PROCESSED_DIR = PROCESSED_DIR / "mercado_laboral_processed"
TIC_PROCESSED_DIR = PROCESSED_DIR / "ciencia_tecnologia_processed"

def ensure_dirs():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    ML_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    TIC_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Nombres de salida (consolidados)
ML_INDIV_CSV = ML_PROCESSED_DIR / "ml_individuos_consolidado.csv"
ML_HOG_CSV   = ML_PROCESSED_DIR / "ml_hogares_consolidado.csv"
TIC_INDIV_CSV = TIC_PROCESSED_DIR / "tic_individuos_consolidado.csv"
TIC_HOG_CSV   = TIC_PROCESSED_DIR / "tic_hogares_consolidado.csv"


COLUMNAS_INDIVIDUOS = [
    "CODUSU", "NRO_HOGAR", "COMPONENTE",
    "ANO4", "TRIMESTRE",
    "REGION", "AGLOMERADO",
    "PONDERA",
    "CH04", "CH06", "ESTADO", "CAT_OCUP",
    "NIVEL_ED", "CH10", "CH11"
]

COLUMNAS_HOGARES = [
    "CODUSU", "NRO_HOGAR",
    "ANO4", "TRIMESTRE",
    "REGION", "AGLOMERADO",
    "PONDIH",
    "IV1", "IV3", "IV7", "II8", "II7",
    "IX_TOT"
]

COLUMNAS_TIC_INDIVIDUOS = [
    "CODUSU", "NRO_HOGAR", "COMPONENTE",
    "ANO4", "TRIMESTRE",
    "REGION", "AGLOMERADO",
    "PONDERA",
    "USO_INTERNET", "USO_COMPUTADORA", "USO_CELULAR"
]

COLUMNAS_TIC_HOGARES = [
    "CODUSU", "NRO_HOGAR",
    "ANO4", "TRIMESTRE",
    "REGION", "AGLOMERADO",
    "PONDIH",
    "H15", "H16"
]

