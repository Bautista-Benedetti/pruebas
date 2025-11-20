from pathlib import Path
import sys
import pandas as pd

# --------------------------
# Configuración rutas
# --------------------------
# Carpeta raíz del proyecto (la que contiene 'src' y 'config')
ROOT_DIR = Path(__file__).resolve().parents[2]  # dos niveles arriba desde src/scripts
sys.path.append(str(ROOT_DIR))

# --------------------------
# Importar módulos
# --------------------------
from config.constants import ML_DIR, ML_PROCESSED_DIR, ensure_dirs
from config.constants import COLUMNAS_INDIVIDUOS, COLUMNAS_HOGARES
from src.utils.common import agregar_grupos_edad

# asegura que existan las carpetas necesarias
ensure_dirs()

print("Carpeta raw:", ML_DIR)
print("Carpeta guardado:", ML_PROCESSED_DIR)


def parsear_nombre_archivo(nombre_archivo):
    nombre = nombre_archivo.lower()
    if "individual" in nombre:
        tipo = "individuos"
    elif "hogar" in nombre:
        tipo = "hogares"
    else:
        return None

    try:
        t_anio = nombre.split("_")[-1].replace(".txt", "")
        trimestre = int(t_anio[1])
        anio = int("20" + t_anio[2:])
        return tipo, trimestre, anio
    except Exception:
        return None


def leer_archivo_txt(ruta_archivo, columnas=None):
    try:
        df_temp = pd.read_csv(ruta_archivo, sep=";", nrows=0)
        columnas_existentes = [col for col in columnas if col in df_temp.columns] if columnas else None
        df = pd.read_csv(ruta_archivo, sep=";", usecols=columnas_existentes)
        return df
    except Exception as e:
        print(f"Error leyendo {ruta_archivo}: {e}")
        return pd.DataFrame()


def consolidar_archivos(tipo_archivo="individuos", columnas=None):
    todos_datos = []

    for archivo in sorted(ML_DIR.glob("usu_*.txt")):
        parsed = parsear_nombre_archivo(archivo.name)
        if not parsed:
            continue

        tipo, _, _ = parsed  # no necesitamos crear anio ni trimestre
        if tipo != tipo_archivo:
            continue

        print(f"Leyendo: {archivo.name}")
        df = leer_archivo_txt(archivo, columnas=columnas)
        if df.empty:
            continue

       #agrego columna grupo_edad
        df = agregar_grupos_edad(df, col_edad="CH06")
        todos_datos.append(df)

    if todos_datos:
        df_final = pd.concat(todos_datos, ignore_index=True)
        archivo_guardado = ML_PROCESSED_DIR / f"{tipo_archivo}_consolidado.csv"
        df_final.to_csv(archivo_guardado, index=False, sep=";")
        print(f"Archivo consolidado guardado en: {archivo_guardado}")
    else:
        print("No se encontraron archivos para consolidar.")



if __name__ == "__main__":
    # Usamos las columnas desde constants
    consolidar_archivos(tipo_archivo="individuos", columnas=COLUMNAS_INDIVIDUOS)
    consolidar_archivos(tipo_archivo="hogares", columnas=COLUMNAS_HOGARES)
