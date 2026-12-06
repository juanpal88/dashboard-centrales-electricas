"""
Dashboard: ¿De dónde viene la electricidad del mundo?
Tarea 4 - Programación para el análisis de datos (UNAD)
Autor: Juan Pablo Saavedra
Datos: Global Power Plant Database v1.3.0 (World Resources Institute)
"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import seaborn as sns
import streamlit as st
from scipy import stats

st.set_page_config(page_title='Centrales eléctricas del mundo', page_icon='⚡', layout='wide')

# ---------------------------------------------------------------------------
# Configuración general
# ---------------------------------------------------------------------------
ARCHIVO = 'global_power_plant_database.csv'
URL_RESPALDO = ('https://raw.githubusercontent.com/wri/global-power-plant-database/'
                'master/output_database/global_power_plant_database.csv')

COLORES_TIPO = {'Renovable': '#1baf7a', 'Fósil': '#eb6834', 'Nuclear': '#2a78d6', 'Otros': '#a3a3a3'}
COLORES_COMBUSTIBLE = {'Solar': '#eda100', 'Eólica': '#1baf7a', 'Hidráulica': '#2a78d6',
                       'Gas': '#eb6834', 'Carbón': '#6250d6'}
ORDEN_TIPO = ['Fósil', 'Renovable', 'Nuclear', 'Otros']
TIPO_POR_COMBUSTIBLE = {
    'Solar': 'Renovable', 'Wind': 'Renovable', 'Hydro': 'Renovable', 'Biomass': 'Renovable',
    'Geothermal': 'Renovable', 'Wave and Tidal': 'Renovable',
    'Coal': 'Fósil', 'Gas': 'Fósil', 'Oil': 'Fósil', 'Petcoke': 'Fósil', 'Nuclear': 'Nuclear',
}
NOMBRES_COMBUSTIBLE = {
    'Solar': 'Solar', 'Hydro': 'Hidráulica', 'Wind': 'Eólica', 'Gas': 'Gas', 'Coal': 'Carbón',
    'Oil': 'Petróleo', 'Biomass': 'Biomasa', 'Waste': 'Residuos', 'Nuclear': 'Nuclear',
    'Geothermal': 'Geotérmica', 'Storage': 'Almacenamiento', 'Other': 'Otro',
    'Cogeneration': 'Cogeneración', 'Petcoke': 'Coque de petróleo', 'Wave and Tidal': 'Mareomotriz',
}
NOMBRES_PAIS = {'United States of America': 'Estados Unidos', 'Russia': 'Rusia', 'Japan': 'Japón',
                'Brazil': 'Brasil', 'Canada': 'Canadá', 'Germany': 'Alemania', 'France': 'Francia',
                'South Korea': 'Corea del Sur', 'United Kingdom': 'Reino Unido', 'Spain': 'España',
                'Italy': 'Italia', 'Mexico': 'México', 'Turkey': 'Turquía', 'Iran': 'Irán'}
sns.set_theme(style='whitegrid', rc={'axes.spines.top': False, 'axes.spines.right': False})


def num(valor, decimales=0):
    """Formatea un número como se escribe en español: punto de miles y coma decimal."""
    texto = f'{valor:,.{decimales}f}'
    return texto.replace(',', '#').replace('.', ',').replace('#', '.')


@st.cache_data
def cargar_datos():
    """Carga el dataset (una sola vez gracias a la caché) y crea las columnas de la Tarea 3."""
    try:
        df = pd.read_csv(ARCHIVO, low_memory=False)
    except FileNotFoundError:
        df = pd.read_csv(URL_RESPALDO, low_memory=False)
    df['tipo_energia'] = df['primary_fuel'].map(TIPO_POR_COMBUSTIBLE).fillna('Otros')
    df['combustible'] = df['primary_fuel'].map(NOMBRES_COMBUSTIBLE)
    df['anio_operacion'] = np.floor(df['commissioning_year'])
    return df


@st.cache_data
def resumen_global(df):
    """Cálculos fijos para la sección de hallazgos (no dependen de los filtros)."""
    participacion = pd.DataFrame({
        'Centrales': df['tipo_energia'].value_counts(normalize=True) * 100,
        'Capacidad instalada': df.groupby('tipo_energia')['capacity_mw'].sum() / df['capacity_mw'].sum() * 100,
        'Energía generada (estimada 2017)': (df.groupby('tipo_energia')['estimated_generation_gwh_2017'].sum()
                                             / df['estimated_generation_gwh_2017'].sum() * 100),
    }).loc[['Fósil', 'Renovable', 'Nuclear']]
    nuevas = (df[(df['anio_operacion'] >= 1990) & (df['anio_operacion'] <= 2019)
                 & df['combustible'].isin(COLORES_COMBUSTIBLE)]
              .groupby(['anio_operacion', 'combustible']).size().unstack(fill_value=0))
    return participacion, nuevas


df = cargar_datos()
participacion, nuevas = resumen_global(df)

# ---------------------------------------------------------------------------
# Barra lateral: filtros
# ---------------------------------------------------------------------------
with st.sidebar:
    st.header('Filtros')
    tipos = st.multiselect('Tipo de energía', ORDEN_TIPO, default=ORDEN_TIPO,
                           help='Fósil: carbón, gas y petróleo. Renovable: sol, viento, agua, biomasa '
                                'y geotermia. Otros: residuos, almacenamiento y cogeneración.')
    paises = ['Todos los países'] + sorted(df['country_long'].unique())
    pais = st.selectbox('País', paises, help='Escribe para buscar un país. Ejemplo: Colombia.')
    cap_min, cap_max = st.slider('Tamaño de la central (MW)', 1, 22500, (1, 22500), step=1,
                                 help='MW (megavatios) mide cuánta electricidad puede producir una central '
                                      'a la vez. La mitad de las centrales tiene menos de 17 MW.')
    st.caption('Tip: para ver solo centrales grandes, mueve el extremo izquierdo del tamaño a 1.000 MW.')
    st.divider()
    st.caption('Fuente: Global Power Plant Database v1.3.0 — World Resources Institute (2021).')

filtro = df['tipo_energia'].isin(tipos) & df['capacity_mw'].between(cap_min, cap_max)
if pais != 'Todos los países':
    filtro &= df['country_long'] == pais
df_f = df[filtro]

# ---------------------------------------------------------------------------
# Encabezado
# ---------------------------------------------------------------------------
st.title('⚡ ¿De dónde viene la electricidad del mundo?')
st.markdown('Exploración de **34.936 centrales eléctricas de 167 países** a partir del *Global Power Plant '
            'Database* del World Resources Institute (WRI). Usa los filtros de la izquierda: todas las '
            'cifras y gráficos se actualizan según lo que elijas.')

if df_f.empty:
    st.warning('No hay centrales con esos filtros. Prueba con otra combinación.')
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(['📊 Exploración de datos', '📈 Visualizaciones',
                                  '🔬 Validación estadística', '💡 Hallazgos'])

# ---------------------------------------------------------------------------
# 1. Exploración de datos
# ---------------------------------------------------------------------------
with tab1:
    st.subheader('Exploración de datos')
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric('Centrales', num(len(df_f)))
    c2.metric('Tamaño promedio', f'{num(df_f["capacity_mw"].mean(), 1)} MW')
    c3.metric('Tamaño típico (mediana)', f'{num(df_f["capacity_mw"].median(), 1)} MW')
    c4.metric('Desviación estándar', f'{num(df_f["capacity_mw"].std(), 1)} MW',
              help='Mide qué tan distintas son las centrales entre sí. Si es mucho mayor que el promedio, '
                   'conviven centrales muy pequeñas con otras gigantes.')
    c5.metric('Capacidad total', f'{num(df_f["capacity_mw"].sum() / 1000, 1)} GW',
              help='1 GW = 1.000 MW.')

    tabla = df_f[['name', 'country_long', 'combustible', 'tipo_energia', 'capacity_mw', 'anio_operacion']].rename(
        columns={'name': 'Central', 'country_long': 'País', 'combustible': 'Combustible',
                 'tipo_energia': 'Tipo de energía', 'capacity_mw': 'Capacidad (MW)',
                 'anio_operacion': 'Año de operación'})
    st.dataframe(tabla, width='stretch', hide_index=True,
                 column_config={'Año de operación': st.column_config.NumberColumn(format='%d')})
    st.download_button('Descargar la tabla filtrada (CSV)', tabla.to_csv(index=False).encode('utf-8'),
                       file_name='centrales_filtradas.csv', mime='text/csv')

# ---------------------------------------------------------------------------
# 2. Visualizaciones (gráficos de la Tarea 3, Parte 3, con filtros)
# ---------------------------------------------------------------------------
with tab2:
    st.subheader('Visualizaciones')
    col_a, col_b = st.columns(2)

    with col_a:
        frecuencia = df_f['combustible'].value_counts().sort_values().tail(12)
        tipo_de = df_f.drop_duplicates('combustible').set_index('combustible')['tipo_energia']
        fig, ax = plt.subplots(figsize=(7, 5))
        barras = ax.barh(frecuencia.index, frecuencia.values,
                         color=[COLORES_TIPO[tipo_de[c]] for c in frecuencia.index])
        ax.bar_label(barras, labels=[num(v) for v in frecuencia.values], padding=3, fontsize=8)
        ax.legend(handles=[Patch(color=COLORES_TIPO[t], label=t) for t in ORDEN_TIPO if t in tipos],
                  title='Tipo de energía', loc='lower right', fontsize=8)
        ax.set_title('¿Cuántas centrales hay de cada tipo?')
        ax.set_xlabel('Número de centrales')
        ax.set_ylabel('Combustible principal')
        ax.set_xlim(0, frecuencia.max() * 1.15)
        st.pyplot(fig, clear_figure=True)
        st.caption('Cuenta centrales, no su tamaño. Muchas centrales pequeñas pueden sumar poca energía.')

    with col_b:
        orden = [t for t in ORDEN_TIPO if t in df_f['tipo_energia'].unique()]
        fig, ax = plt.subplots(figsize=(7, 5))
        sns.boxplot(data=df_f, x='tipo_energia', y='capacity_mw', order=orden, hue='tipo_energia',
                    palette=COLORES_TIPO, legend=False, width=0.55,
                    flierprops={'marker': 'o', 'markersize': 2, 'alpha': 0.3}, ax=ax)
        ax.set_yscale('log')
        ax.set_title('¿Qué tan grandes son las centrales de cada tipo?')
        ax.set_xlabel('Tipo de energía')
        ax.set_ylabel('Tamaño de la central (MW, escala logarítmica)')
        st.pyplot(fig, clear_figure=True)
        st.caption('La línea dentro de cada caja es el tamaño típico. Los puntos sueltos son centrales '
                   'gigantes, como las grandes represas.')

    col_c, col_d = st.columns(2)
    with col_c:
        part = df_f.groupby('tipo_energia')['capacity_mw'].sum().reindex(ORDEN_TIPO).dropna()
        part = part[part > 0]
        fig, ax = plt.subplots(figsize=(7, 5))
        porcentajes = part / part.sum() * 100
        etiquetas = [f'{t}\n{num(v, 1)}%' if v >= 3 else '' for t, v in porcentajes.items()]
        ax.pie(part.values, labels=etiquetas, colors=[COLORES_TIPO[t] for t in part.index],
               startangle=90, counterclock=False, labeldistance=0.62, textprops={'fontsize': 9},
               wedgeprops={'edgecolor': 'white', 'linewidth': 2})
        ax.legend([f'{t} ({num(v, 1)}%)' for t, v in porcentajes.items()], title='Tipo de energía',
                  loc='center left', bbox_to_anchor=(1, 0.5), fontsize=8)
        ax.set_title('¿Qué parte de la capacidad aporta cada tipo?')
        st.pyplot(fig, clear_figure=True)
        st.caption('Aquí sí cuenta el tamaño: es el porcentaje de la capacidad total instalada.')

    with col_d:
        anual = (df_f[(df_f['anio_operacion'] >= 1950) & (df_f['anio_operacion'] <= 2019)]
                 .groupby(['anio_operacion', 'tipo_energia'])['capacity_mw'].sum().unstack(fill_value=0) / 1000)
        fig, ax = plt.subplots(figsize=(7, 5))
        for tipo in [t for t in ['Fósil', 'Renovable', 'Nuclear'] if t in anual.columns]:
            ax.plot(anual.index, anual[tipo], color=COLORES_TIPO[tipo], linewidth=2, label=tipo)
        ax.set_title('¿Cuánta capacidad nueva se construyó cada año?')
        ax.set_xlabel('Año en que la central empezó a funcionar')
        ax.set_ylabel('Capacidad nueva (GW)')
        if len(anual.columns):
            ax.legend(title='Tipo de energía', loc='upper left', fontsize=8)
        st.pyplot(fig, clear_figure=True)
        st.caption('Ojo: la mitad de las centrales no tiene año registrado (sobre todo fuera de Estados Unidos), '
                   'y los últimos años pueden estar incompletos.')

    if pais == 'Todos los países':
        top = df_f.groupby('country_long')['capacity_mw'].sum().nlargest(8).index
        paises_df = (df_f[df_f['country_long'].isin(top)]
                     .groupby(['country_long', 'tipo_energia'])['capacity_mw'].sum().div(1000)
                     .rename('GW').reset_index())
        paises_df['País'] = paises_df['country_long'].replace(NOMBRES_PAIS)
        fig, ax = plt.subplots(figsize=(14, 5))
        sns.barplot(data=paises_df, x='País', y='GW', hue='tipo_energia',
                    order=[NOMBRES_PAIS.get(p, p) for p in top],
                    hue_order=[t for t in ORDEN_TIPO if t in paises_df['tipo_energia'].unique()],
                    palette=COLORES_TIPO, ax=ax)
        ax.set_title('Los 8 países con más capacidad y su mezcla de energía')
        ax.set_xlabel('País')
        ax.set_ylabel('Capacidad instalada (GW)')
        ax.legend(title='Tipo de energía')
        st.pyplot(fig, clear_figure=True)

# ---------------------------------------------------------------------------
# 3. Validación estadística (prueba t de la Tarea 3, Parte 1)
# ---------------------------------------------------------------------------
with tab3:
    st.subheader('Validación estadística')
    st.markdown('**La pregunta:** ¿las centrales fósiles son realmente más grandes que las renovables, '
                'o la diferencia que vemos podría ser pura casualidad?')
    fosil = df_f.loc[df_f['tipo_energia'] == 'Fósil', 'capacity_mw']
    renovable = df_f.loc[df_f['tipo_energia'] == 'Renovable', 'capacity_mw']

    if len(fosil) > 1 and len(renovable) > 1:
        t, p = stats.ttest_ind(fosil, renovable, equal_var=False)
        u, p_u = stats.mannwhitneyu(fosil, renovable, alternative='two-sided')
        k1, k2 = st.columns(2)
        k1.metric('Tamaño promedio de una central fósil', f'{num(fosil.mean(), 1)} MW')
        k2.metric('Tamaño promedio de una central renovable', f'{num(renovable.mean(), 1)} MW')

        if p < 0.05:
            veces = fosil.mean() / renovable.mean()
            mayor = 'fósiles' if veces > 1 else 'renovables'
            st.success(f'**La diferencia es real.** Con los filtros elegidos, las centrales **{mayor}** son '
                       f'más grandes en promedio, y la prueba indica que es muy poco probable que esa '
                       f'diferencia sea producto del azar.')
        else:
            st.info('**No hay evidencia suficiente de una diferencia.** Con los filtros elegidos, el tamaño '
                    'de las centrales fósiles y renovables podría ser parecido; la diferencia que se ve puede '
                    'deberse al azar.')

        with st.expander('Ver el detalle técnico de la prueba'):
            st.markdown(
                f'- **Prueba:** t de Welch para muestras independientes (como en la Tarea 3, Parte 1).\n'
                f'- **Hipótesis nula (H0):** no hay diferencia entre la capacidad media de los dos grupos.\n'
                f'- **Resultado:** t = {num(t, 2)}, p-value = {p:.2e}, con un nivel de significancia de 0,05.\n'
                f'- **Confirmación sin suponer normalidad (Mann-Whitney U):** p-value = {p_u:.2e}.\n'
                f'- **Muestras:** {num(len(fosil))} centrales fósiles y {num(len(renovable))} renovables.\n'
                f'- **Referencia de la Tarea 3 (todos los datos):** t = 48,05 y p < 0,001: se rechaza H0.')
    else:
        st.info('Para hacer la comparación, los filtros deben incluir centrales fósiles y renovables.')

# ---------------------------------------------------------------------------
# 4. Hallazgos: narrativa para audiencia no técnica (todos los datos)
# ---------------------------------------------------------------------------
with tab4:
    st.subheader('Hallazgos: lo que cuentan los datos')
    st.caption('Esta sección resume el análisis completo, así que no cambia con los filtros.')

    st.markdown('''
### ¿Qué analicé?
Revisé una base de datos pública con casi 35.000 centrales eléctricas de 167 países. Para cada una se sabe
qué la mueve (sol, viento, agua, carbón, gas, energía nuclear...), qué tan grande es, dónde está y desde
cuándo funciona. La pregunta era sencilla: **¿de dónde viene la electricidad del mundo y qué tanto han
avanzado las energías limpias?**

### ¿Qué encontré?
Las energías renovables ya son mayoría en número: **7 de cada 10 centrales** son solares, eólicas,
hidroeléctricas o similares. Pero la mayoría son pequeñas. Por eso, cuando se mira el tamaño, la historia
cambia: las centrales de carbón, gas y petróleo concentran **casi dos terceras partes** de la capacidad del
mundo, y producen cerca de **7 de cada 10 unidades de energía**. Además, desde 2010 la solar es la tecnología
que más centrales nuevas suma cada año, mientras que las nuevas de carbón casi desaparecen.
''')

    g1, g2 = st.columns(2)
    with g1:
        fig, ax = plt.subplots(figsize=(7, 4.8))
        datos_barras = participacion.T
        x = np.arange(len(datos_barras.index))
        for i, tipo in enumerate(['Fósil', 'Renovable', 'Nuclear']):
            barras = ax.bar(x + (i - 1) * 0.27, datos_barras[tipo], width=0.27,
                            color=COLORES_TIPO[tipo], label=tipo)
            ax.bar_label(barras, labels=[f'{v:.0f}%' for v in datos_barras[tipo]], fontsize=8, padding=2)
        ax.set_xticks(x, ['Número de\ncentrales', 'Tamaño\n(capacidad)', 'Energía que\nproducen'])
        ax.set_ylabel('Porcentaje del total mundial (%)')
        ax.set_title('Muchas renovables, pero la energía sigue siendo fósil')
        ax.set_ylim(0, 85)
        ax.legend(title='Tipo de energía', ncol=3, loc='upper center', fontsize=8)
        st.pyplot(fig, clear_figure=True)
    with g2:
        fig, ax = plt.subplots(figsize=(7, 4.8))
        for combustible, color in COLORES_COMBUSTIBLE.items():
            ax.plot(nuevas.index, nuevas[combustible], color=color, linewidth=2, label=combustible)
        ax.set_title('Centrales nuevas cada año: el sol toma la delantera')
        ax.set_xlabel('Año')
        ax.set_ylabel('Número de centrales nuevas')
        ax.legend(title='Fuente de energía', loc='upper left', fontsize=8)
        st.pyplot(fig, clear_figure=True)

    st.markdown('''
**Más grande no siempre significa más energía.** En general, las centrales más grandes también son las que
más electricidad entregan en el año: casi siempre van de la mano. Pero no es una regla fija. Hay centrales
de gas y petróleo muy grandes que casi no se usan, porque solo se encienden cuando la demanda sube. Y la
tecnología pesa: una nuclear trabaja casi todo el día, mientras que una solar solo produce cuando hay sol.
Por eso, para saber cuánto aporta una central, no basta con mirar su tamaño: también hay que ver cuántas
horas al año funciona.

### ¿Qué significa?
Que la transición energética está en marcha, pero va por la mitad del camino. Contar centrales da una imagen
demasiado optimista. Un titular como "ya hay más centrales renovables que fósiles" es cierto, pero no dice
que la mayor parte de la energía todavía sale de fuentes fósiles.

### ¿Qué se recomendaría?
- **Medir el avance por energía producida**, no por número de proyectos, al comunicar o planear metas.
- **Apostar por proyectos renovables de mayor escala** y por almacenamiento, para que las energías limpias
  pesen más en la energía total y no solo en la cantidad de plantas.
- **Mejorar los datos:** la mitad de las centrales no tiene año de operación y la información de muchos
  países, como Colombia (solo 25 centrales registradas), está incompleta. Con mejores datos, las decisiones
  serían más confiables.
''')

st.divider()
st.caption('Dashboard elaborado por **Juan Pablo Saavedra** · Programación para el análisis de datos · '
           'Universidad Nacional Abierta y a Distancia (UNAD) · 2026. '
           'Datos: Global Power Plant Database v1.3.0, World Resources Institute.')
