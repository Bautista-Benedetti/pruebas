import os
import csv
from .catalogs import AGGLOMERATE_NAMES, REGION_NAMES

PATRON_ARCHIVOS = "usu_individual"  # archivos que empiezan con esto
SEPARADOR = ";"  # los archivos .txt usan punto y coma
EDAD_MINIMA = 14

def analizar_tendencias(CARPETA_DATOS):
    print("== Análisis Tendencias por Aglomerado (Requerimiento B.1) ==")
    
    stats = {}

    # Recorrer archivos en la carpeta
    for archivo in os.listdir(CARPETA_DATOS):
        if archivo.startswith(PATRON_ARCHIVOS) and archivo.endswith((".txt")):
            ruta = os.path.join(CARPETA_DATOS, archivo)
            try:
                with open(ruta, newline="", encoding="latin1") as f:
                    reader = csv.reader(f, delimiter=SEPARADOR)
                    header = next(reader)
                    # Identificar índices de columnas
                    try:
                        idx_aglo = header.index("AGLOMERADO")
                        idx_ano = header.index("ANO4")
                        idx_trim = header.index("TRIMESTRE")
                        idx_estado = header.index("ESTADO")
                        idx_edad = header.index("CH06")
                        idx_pondera = header.index("PONDERA")

                    except ValueError as e:
                        print(f"Faltan columnas en {archivo}: {e}")
                        continue

                    for fila in reader:
                        try:
                            edad = int(fila[idx_edad])
                            if edad < EDAD_MINIMA:
                                continue
                            aglo = int(fila[idx_aglo])
                            ano = int(fila[idx_ano])
                            trim = int(fila[idx_trim])
                            estado = int(fila[idx_estado])
                            pondera = int(fila[idx_pondera])
                        except:
                            continue  # ignorar filas mal formateadas

                        clave = (aglo, ano, trim)
                        if clave not in stats:
                            stats[clave] = {"pet":0, "ocup":0, "desoc":0, "inact":0}
                        
                        stats[clave]["pet"] += pondera
                        if estado == 1:
                            stats[clave]["ocup"] += pondera
                        elif estado == 2:
                            stats[clave]["desoc"] += pondera
                        elif estado == 3:
                            stats[clave]["inact"] += pondera

            except Exception as e:
                print(f"Error leyendo {archivo}: {e}")

    # Pedir al usuario aglomerado y año
    try:
        aglo_input = int(input("Ingrese el número de AGLOMERADO: ").strip())
        ano_input = int(input("Ingrese el AÑO (columna ANO4): ").strip())
    except:
        print("Entrada inválida. Debe ingresar números enteros.")
        return

    # Procesar trimestres 1-4
    resultados = []
    for trim in range(1,5):
        clave = (aglo_input, ano_input, trim)
        if clave in stats:
            data = stats[clave]
            pet = data["pet"]
            ocup = data["ocup"]
            desoc = data["desoc"]
            inact = data["inact"]
            pea = ocup + desoc
            tasa_actividad = (pea / pet * 100) if pet > 0 else 0
            tasa_desempleo = (desoc / pea * 100) if pea > 0 else 0
            pct_ocup = (ocup / pet * 100) if pet > 0 else 0
            pct_desoc = (desoc / pet * 100) if pet > 0 else 0
            pct_inact = (inact / pet * 100) if pet > 0 else 0
            resultados.append({
                "Trimestre": trim,"Población≥14": pet,"PEA (o+d)": pea,"Ocupados": ocup,
                "Desocupados": desoc,"Inactivos": inact,"Tasa_actividad%": round(tasa_actividad,2),
                "Tasa_desempleo%": round(tasa_desempleo,2),"%Ocupados": round(pct_ocup,2),
                "%Desocupados": round(pct_desoc,2),"%Inactivos": round(pct_inact,2)})
        else:
            resultados.append({"Trimestre": trim,"Población≥14": 0,"PEA (o+d)": 0,
                "Ocupados": 0,"Desocupados": 0,"Inactivos": 0,"Tasa_actividad%": 0,
                "Tasa_desempleo%": 0,"%Ocupados": 0,"%Desocupados": 0, "%Inactivos": 0})
    
    nombre_aglomerado = AGGLOMERATE_NAMES.get(aglo_input, f"Código {aglo_input}")

    # Mostrar tabla en consola
    columnas = ["Trimestre","Población≥14","PEA (o+d)","Ocupados","Desocupados",
               "Inactivos","Tasa_actividad%","Tasa_desempleo%","%Ocupados","%Desocupados","%Inactivos"]
    print("\nResultados para {} y AÑO={}".format(nombre_aglomerado, ano_input))
    print("-"*175)
    print("\t".join(columnas))
    for fila in resultados:
        print("\t       ".join(str(fila[col]) for col in columnas))
    print("-"*175)

#/////////////////////////////////////////////////////////////////////////////////
#/////////////////////////////////////////////////////////////////////////////////
#/////////////////////////////////////////////////////////////////////////////////
#/////////////////////////////////////////////////////////////////////////////////
#/////////////////////////////////////////////////////////////////////////////////




def calcular_indicadores(data):

    pet = data.get("pet", 0)
    ocup = data.get("ocup", 0)
    desoc = data.get("desoc", 0)
    
    pea = ocup + desoc
    
    tasa_actividad = (pea / pet * 100) if pet > 0 else 0
    tasa_desempleo = (desoc / pea * 100) if pea > 0 else 0
    pct_ocup = (ocup / pet * 100) if pet > 0 else 0
    
    return {
        "Tasa_actividad%": round(tasa_actividad, 2),
        "Tasa_desempleo%": round(tasa_desempleo, 2),
        "%Ocupados": round(pct_ocup, 2),
    }


def procesar_archivos_regionales(CARPETA_DATOS):

    stats_region = {} # (region_code, ano, trim)
    stats_aglo = {}   # (aglo_code, region_code, ano, trim)

    if not os.path.isdir(CARPETA_DATOS):
        print(f"Error: La carpeta especificada no existe: {CARPETA_DATOS}")
        return None, None

    for archivo in os.listdir(CARPETA_DATOS):
        if not (archivo.startswith(PATRON_ARCHIVOS) and archivo.endswith(".txt")):
            continue

        ruta = os.path.join(CARPETA_DATOS, archivo)
        try:
            with open(ruta, newline="", encoding="latin1") as f:
                reader = csv.reader(f, delimiter=SEPARADOR)
                header = next(reader)
                
                try:
                    # Mapeo de índices de columnas
                    idx = {
                        "region": header.index("REGION"),
                        "aglo": header.index("AGLOMERADO"),
                        "ano": header.index("ANO4"),
                        "trim": header.index("TRIMESTRE"),
                        "estado": header.index("ESTADO"),
                        "edad": header.index("CH06"),
                        "pondera": header.index("PONDERA") }
                except ValueError as e:
                    print(f"Advertencia: Faltan columnas en {archivo}: {e}. Se omite el archivo.")
                    continue

                # Procesar cada fila del archivo
                for fila in reader:
                    try:
                        # Filtro de edad
                        if int(fila[idx["edad"]]) < EDAD_MINIMA:
                            continue
                        # Extracción de datos
                        region_code = int(fila[idx["region"]])
                        aglo_code = int(fila[idx["aglo"]])
                        ano = int(fila[idx["ano"]])
                        trim = int(fila[idx["trim"]])
                        estado = int(fila[idx["estado"]])
                        pondera = int(fila[idx["pondera"]]) 

                        # Claves para los diccionarios
                        clave_region = (region_code, ano, trim)
                        clave_aglo = (aglo_code, region_code, ano, trim)

                        # Inicializar diccionarios si es necesario
                        if clave_region not in stats_region:
                            stats_region[clave_region] = {"pet": 0, "ocup": 0, "desoc": 0}
                        if clave_aglo not in stats_aglo:
                            stats_aglo[clave_aglo] = {"pet": 0, "ocup": 0, "desoc": 0}

                        stats_region[clave_region]["pet"] += pondera
                        stats_aglo[clave_aglo]["pet"] += pondera
                        
                        if estado == 1: # Ocupado
                            stats_region[clave_region]["ocup"] += pondera
                            stats_aglo[clave_aglo]["ocup"] += pondera
                        elif estado == 2: # Desocupado
                            stats_region[clave_region]["desoc"] += pondera
                            stats_aglo[clave_aglo]["desoc"] += pondera

                    except (IndexError):
                        continue # Ignorar filas mal formateadas
        
        except Exception as e:
            print(f"Error crítico leyendo {archivo}: {e}")

    return stats_region, stats_aglo


def obtener_año_usuario(stats_region):

    try:
        anos_disponibles = sorted(list(set(key[1] for key in stats_region.keys())))
        if not anos_disponibles:
            print("No se encontraron datos de ningún año.")
            return None
            
        print(f"\nAños disponibles en los datos: {anos_disponibles}")
        ano_input = int(input("Ingrese el AÑO a analizar: ").strip())
        
        if ano_input not in anos_disponibles:
            print(f"El año {ano_input} no se encuentra en los datos.")
            return None
        return ano_input
        
    except ValueError:
        print("Entrada inválida. Debe ingresar un número entero.")
        return None


def reportar_resultados_regionales(stats_region, ano_input):

    resultados_finales = {}
    print(f"\n--- Comportamiento Trimestral por Región para el año {ano_input} ---")

    for region_code, region_name in REGION_NAMES.items():
        resultados_finales[region_name] = {}
        print(f"\n\n REGIÓN: {region_name}")
        
        columnas = ["Trim.", "Tasa Actividad%", "Tasa Desempleo%", "%Ocupados"]
        print(" | ".join(columnas))
        print("-" * 60)

        for trim in range(1, 5):
            data_trim = stats_region.get((region_code, ano_input, trim), {})
            indicadores = calcular_indicadores(data_trim)
            resultados_finales[region_name][trim] = indicadores
            print(
                f"   {trim}    | "
                f"{indicadores['Tasa_actividad%']:<15.2f} | "
                f"{indicadores['Tasa_desempleo%']:<16.2f} | "
                f"{indicadores['%Ocupados']:<8.2f}"
            )
    return resultados_finales


def analizar_patrones(resultados_finales, stats_aglo, ano_input):
    print("\n" + " ANÁLISIS DE PATRONES ".center(60, "-"))
    
    # Definimos los indicadores de B.1 que queremos analizar
    indicadores_a_analizar = ["%Ocupados", ]

    # Iteramos por cada indicador y realizamos el análisis completo
    for indicador in indicadores_a_analizar:
        
        print(f"--- ANÁLISIS DETALLADO PARA: [{indicador}] ---")

        # 3.1. Patrones comunes entre regiones
        print(f"\n1. Evolución de [{indicador}] (1er vs 4to trimestre):")
        for region_name, data in resultados_finales.items():
            try:
                tasa_q1 = data[1][indicador]
                tasa_q4 = data[4][indicador]

                
                if tasa_q1 > 0 and tasa_q4 > 0:
                    if tasa_q4 > tasa_q1: tendencia = "Subio "
                    elif tasa_q4 < tasa_q1: tendencia = "Bajo "
                    else: tendencia = "Estable "
                else: tendencia = "Sin datos suficientes"
            except (KeyError): 
                tendencia = "Sin datos (N/D)"
            print(f"   - {region_name:<20}: {tendencia}")

        # 3.2. Región con mayor diferencia
        print(f"\n2. Región con mayor variación en [{indicador}] (Absoluta, T1 vs T4):")
        diferencias = {}
        for region_name, data in resultados_finales.items():
            try:
                tasa_q1 = data[1][indicador]
                tasa_q4 = data[4][indicador]
                
                if tasa_q1 > 0 or tasa_q4 > 0:
                    diferencias[region_name] = abs(tasa_q4 - tasa_q1)
            except (TypeError): 
                continue
        
        if diferencias:
            region_max_dif = max(diferencias, key=diferencias.get)
            max_dif = diferencias[region_max_dif]
            print(f"   La región con la mayor variación fue '{region_max_dif}' ({max_dif:.2f} puntos).")
        else:
            print(f"   No se pudo calcular la diferencia para [{indicador}] por falta de datos.")

        # 3.3. Patrones comunes dentro de cada región (consistencia entre aglomerados)
        print(f"\n3. Desglose por Aglomerado para verificar consistencia interna de [{indicador}]:")
        
        for region_code, region_name in REGION_NAMES.items():
            print(f"\n   REGIÓN: {region_name}")
            print(f"   {'Aglomerado':<12} | {'T1':<8} | {'T2':<8} | {'T3':<8} | {'T4':<8} (%: {indicador})")
            print("   " + "-" * 55)
            
            aglomerados_en_region = set(
                key[0] for key in stats_aglo
                if key[1] == region_code and key[2] == ano_input)

            if not aglomerados_en_region:
                print("   No se encontraron datos para los aglomerados de esta región en el año seleccionado.")
                continue

            for aglo_code in sorted(list(aglomerados_en_region)):
                tasas_trim = []
                for trim in range(1, 5):
                    data_aglo_trim = stats_aglo.get((aglo_code, region_code, ano_input, trim), {})
                    tasa = calcular_indicadores(data_aglo_trim)[indicador]
                    tasas_trim.append(f"{tasa:.2f}" if data_aglo_trim else 'N/D')
            
                print(f"   {aglo_code:<8} | {tasas_trim[0]:<8} | {tasas_trim[1]:<8} | {tasas_trim[2]:<8} | {tasas_trim[3]:<8}")
    
    print("=" * 60)


def analizar_tendencias_regionales(CARPETA_DATOS):
    print("== Análisis de Tendencias por Región (Requerimiento B.2) ==")
    
    # 1. LECTURA Y PROCESAMIENTO
    stats_region, stats_aglo = procesar_archivos_regionales(CARPETA_DATOS)
    if not stats_region or not stats_aglo:
        print("No se pudieron procesar datos. Finalizando ejecución.")
        return

    # 2. OBTENER INPUT DEL USUARIO
    ano_input = obtener_año_usuario(stats_region)
    if ano_input is None:
        print("Año no válido. Finalizando ejecución.")
        return

    # 3. CÁLCULO Y REPORTE REGIONAL
    resultados_finales = reportar_resultados_regionales(stats_region, ano_input)

    # 4. ANÁLISIS DE PATRONES
    analizar_patrones(resultados_finales, stats_aglo, ano_input)