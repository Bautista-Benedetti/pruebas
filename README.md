<img src="https://readme-typing-svg.herokuapp.com?font=Architects+Daughter&color=%238A2BE2&size=50&center=true&vCenter=true&height=60&width=600&lines= TRIMESTRANDO.AR &duration=5000&pause=3000" alt="Title">


## Descripción y Estructura del Proyecto

Trimestrando.AR es una aplicación web desarrollada con Streamlit que permite explorar, visualizar y analizar los datos de la Encuesta Permanente de Hogares (EPH) en Argentina. Utiliza datos de las categorías "Mercado Laboral" y "Ciencia y Tecnología" provistos por el INDEC.

## Objetivos del proyecto

• Analizar y procesar datos de la EPH de las categorías "Mercado Laboral" y "Ciencia y
Tecnología".

• Desarrollar habilidades en programación Python, manejo de librerías (pandas, Matplotlib,
Streamlit) y trabajo colaborativo.

• Crear una interfaz intuitiva que permita visualizar y explorar indicadores socioeconómicos.

• Fomentar el trabajo en equipo mediante la distribución equitativa de tareas.


## Cómo abrir y ejecutar el proyecto

Sigue estos pasos para ejecutar el proyecto en tu máquina local:

### 1. **Clonar el repositorio**
Primero, clona este repositorio a tu máquina local usando Git. Abre tu terminal y ejecuta:

```bash
git clone https://gitlab.catedras.linti.unlp.edu.ar/taller-2025/grupo05/trimestrando.ar
```
Ingresá tus credenciales de GitLab

### 2. **Instalar las dependencias**
Accede al directorio del proyecto: 
```bash
cd code
```
Crear entorno virtual:
```bash
python3 -m venv venv
```

Activar entorno virtual:
Windows: 
```bash
source venv\Scripts\activate
pip install -r requirements.txt
```
Linux/Mac: 
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### 3. **Ejecutar la aplicación STREAMLIT**
```bash
streamlit run Inicio.py
```

Para cargar uno o más archivos que requieran procesarse, navegar por el menú de la web hasta la sección "Carga de Datos".

Luego, actualizar.


### 4. **Ejecutar notebooks**

Cargar los archivos que se quieran analizar dentro de la carpeta: Data/raw

Ejecutar los notebooks:     
```bash
jupyter notebook
```

Esto abrirá la interfaz en tu navegador, desde donde vas a poder explorar y ejecutar los notebooks que están en la carpeta notebooks/.



## Project status

Trimestrando.AR se encuentra actualmente en desarrollo. La primera etapa de análisis de datos y configuración de la aplicación Streamlit ya está implementada. Próximamente se completará la integración de la interfaz y las visualizaciones finales.


## Organización (estructura)

```
Trimestrando_AR/
│
├── config/
│   └── constants.py               # Configuración de rutas y directorios del proyecto
│
├── data/                          # Datos crudos del INDEC (EPH)
│   ├── mercado_laboral/           # Archivos crudos de mercado laboral (hogares e individuos)
│   └── ciencia_tecnologia/        # Archivos crudos de ciencia y tecnología (hogares e individuos)
│
├── notebooks/
│   ├── evolucion_indicadores_laborales.ipynb                       # Parte A: Evolución de los Indicadores Laborales
│   ├── analisis_educativo_edad_ubicacion.ipynb                     # Parte B: Análisis Educativo por Edad y Ubicación
│   ├── evolucion_indicadores_genero.ipynb                          # Parte C: Evolución de indicadores por Género
│   ├── condiciones_habilidades_hogares.ipynb                       # Parte D: Condiciones de habilidades de los hogares       
│   └── analisis_tecnologia_vivienda_ml.ipynb                       # Parte E: Análisis de tecnologia, vivienda y mercado laboral
│
├── src/
│   ├── __init__.py
│   ├── data_processing/
│   │   ├── __init__.py
│   │   ├── catalogs.py                 # Catálogos y funciones para códigos de aglomerado, región y nivel educativo
│   │   ├── data_profiling_hogares.py    # Parte A: Funciones de completitud de datos de hogares
│   │   ├── data_profiling_individuos.py # Parte A:Funciones de completitud de datos de individuos
│   │   ├── discovery.py                 # Organización de archivos por tipo, trimestre y año
│   │   ├── household_reports.py         # Parte C: Funciones de análisis a nivel de hogares
│   │   ├── individual_analysis.py       # Parte B: Funciones de análisis a nivel individual
│   │   └── science_and_technology.py    # Parte D: Funciones de análisis de brecha digital y penetración tecnológica
│   │
│   └── utils/
│       ├── __init__.py
│       └── common.py               # Funciones compartidas en el proyecto
│
├── streamlit_app/
│   ├── Home.py                     # Página principal de la app Streamlit
│   └── pages/
│       ├── 1_Carga_de_datos.py     # Interfaz para cargar y procesar los datos.
│       ├── 2_Requerimentos.py      # Página: selección de requerimientos de análisis
│       └── 3_Visualizacion.py      # Página: visualización de resultados y reportes
│
├── .gitignore                      # Archivos y carpetas que deben ser ignorados por Git.
├── LICENSE                         # Licencia de uso del código fuente del proyecto.
├── README.md                       # Descripción general del proyecto, cómo instalarlo y ejecutarlo.
└── requirements.txt                # Lista de dependencias del proyecto (librerías de Python necesarias).


```

## License

Este proyecto está bajo la licencia MIT.
Vea el archivo LICENSE para más detalles.

© 2025 Grupo 5 – Integrantes: Benedetti Bautista, De La Cruz Damiani Juan, Grau Mariana, Nogueira Laspiur Ana Julia, Zubiria Hilario
