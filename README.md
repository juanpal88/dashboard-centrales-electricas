# ⚡ ¿De dónde viene la electricidad del mundo?

**Dashboard interactivo sobre las centrales eléctricas del mundo** · Tarea 4 — Comunicación de resultados mediante dashboard interactivo

🔗 **Dashboard publicado:** https://dashboard-centrales-electricas-5a3w392w2aarrcqknzav2q.streamlit.app/ 

## Descripción del proyecto

Este proyecto convierte en un dashboard interactivo el análisis exploratorio de datos (EDA) que hice en la Tarea 3. La idea es que cualquier persona, sin saber de estadística, pueda entender de dónde viene la electricidad del mundo y qué tanto han avanzado las energías renovables.

Los datos vienen del *Global Power Plant Database* (versión 1.3.0) del World Resources Institute (WRI). Es una base abierta con 34.936 centrales eléctricas de 167 países. Para cada central incluye el combustible que usa, su capacidad, su ubicación, su año de entrada en operación y, en algunos casos, la energía que generó. La elegí porque permite contar con datos una historia muy actual: la transición energética.

El dashboard tiene filtros por tipo de energía, país y tamaño de la central. Además, tiene cuatro secciones: exploración de datos con métricas y tabla, visualizaciones, validación estadística (prueba t de Welch) y hallazgos explicados en lenguaje sencillo.

## Captura de pantalla

![Dashboard funcionando](captura_dashboard.png)

![Sección de hallazgos](captura_hallazgos.png)

## Hallazgos principales

- **Muchas renovables, pero pequeñas:** las renovables son el 71 % de las centrales, pero solo el 27 % de la capacidad instalada.
- **La energía sigue siendo fósil:** carbón, gas y petróleo concentran el 65 % de la capacidad y cerca del 68 % de la energía generada (estimación 2017).
- **La diferencia de tamaño es real:** una central fósil tiene en promedio 430 MW y una renovable 63 MW. La prueba estadística confirma que no es casualidad.
- **La transición se ve en lo nuevo:** desde 2010 la solar es la tecnología con más centrales nuevas por año, y las nuevas de carbón casi desaparecen.
- **Ojo con los datos:** la mitad de las centrales no tiene año de operación (sobre todo fuera de Estados Unidos) y algunos países, como Colombia, tienen pocos registros.

## Cómo ejecutarlo en tu computador

1. Instala Python 3.10 o superior.
2. Descarga o clona este repositorio:
   ```bash
   git clone (https://github.com/juanpal88/dashboard-centrales-electricas.git)
   cd dashboard-centrales-electricas
   ```
3. Instala las librerías:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecuta el dashboard:
   ```bash
   streamlit run app.py
   ```
5. Se abre en el navegador en `http://localhost:8501`.

El archivo de datos `global_power_plant_database.csv` (12 MB) está incluido en el repositorio. Si faltara, la aplicación lo descarga automáticamente desde el [repositorio oficial del WRI](https://github.com/wri/global-power-plant-database).

## Archivos

| Archivo | Contenido |
|---|---|
| `app.py` | Código del dashboard en Streamlit |
| `global_power_plant_database.csv` | Dataset del WRI (versión 1.3.0) |
| `requirements.txt` | Librerías necesarias |
| `captura_dashboard.png`, `captura_hallazgos.png` | Capturas del dashboard |

## Autor

**Juan Pablo Saavedra** · Programación para el análisis de datos (203008069) · Grupo 203008069_25
Universidad Nacional Abierta y a Distancia (UNAD) · Diciembre de 2026

**Fuente de datos:** Global Energy Observatory, Google, KTH Royal Institute of Technology in Stockholm, Enipedia y World Resources Institute (2021). *Global Power Plant Database* v1.3.0.
