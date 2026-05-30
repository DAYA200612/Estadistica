import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from PIL import Image
import re
import datetime
 
#@st.cache_data es un decorador que permite almacenar en caché los resultados de una función para mejorar el rendimiento
@st.cache_data
def load_csv(uploaded_file):
    """Lee un archivo CSV subido por Streamlit y devuelve un DataFrame o None si falla."""
    try:
        return pd.read_csv(uploaded_file)
    except Exception:
        return None

#devuelve una tabla de frecuencia para datos simples (valores únicos)
def freq_table_simple(series):
    #reset_index() convierte el resultado de value_counts() 
    # en un DataFrame con índices numéricos
    frec = series.value_counts().reset_index()
    # series.name es el nombre de la columna original, 
    # se asigna a la primera columna de la tabla de frecuencias
    frec.columns = [series.name, 'frecuencia']
    frec['porcentaje'] = frec['frecuencia'] / frec['frecuencia'].sum() * 100
    # La función cumsum() calcula la frecuencia acumulada sumando 
    # sucesivamente las frecuencias
    frec['frecuencia_acumulada'] = frec['frecuencia'].cumsum()
    # La frecuencia relativa acumulada se calcula sumando 
    # sucesivamente los porcentajes
    frec['porcentaje_acumulado'] = frec['porcentaje'].cumsum()

    # ordenamos la tabla de frecuencias de mayor a menor frecuencia 
    return frec.sort_values(by='frecuencia', ascending=False)

#devuelve una tabla de frecuencia para datos agrupados 
# bins significa el número de intervalos o los bordes de los intervalos
# Usando pd.cut para agrupar los datos en intervalos
# Esta versión usa el mismo método directo que en tu practicaPuro.py.
def freq_table_agrupada(series, bins=None):
    datos = series.dropna()
    n = len(datos)
    if bins is None:
        # La regla de Sturges: k = 1 + 3.322 * log₁₀(n)
        # Donde: k = número de intervalos, n = número de observaciones
        # Ejemplo: Si n=100, entonces k = 1 + 3.322*log₁₀(100) = 1 + 3.322*2 = 7.644 → redondeado a 8 intervalos
        if n > 0:
            bins = int(np.ceil(1 + 3.322 * np.log10(n)))
        else:
            bins = 1

    # Creamos los intervalos con pd.cut, usando right=False para que el intervalo sea [a,b).
    cut_data = pd.cut(datos, bins=bins, include_lowest=True, right=False)

    # Contamos cuántos datos caen en cada intervalo y ordenamos.
    df = cut_data.value_counts().sort_index().reset_index()
    df.columns = ['intervalo', 'frecuencia']

    # Guardamos el intervalo original para calcular la marca de clase.
    intervalos_original = df['intervalo']

    # Formateamos los intervalos como texto con números y corchetes en formato [li,ls).
    def formato_intervalo(intervalo):
        li = intervalo.left
        ls = intervalo.right
        #float.is_integer() verifica si el número es un entero, 
        # si es así lo convierte a int para evitar decimales innecesarios
        if float(li).is_integer():
            li = int(li)
        else:
            li = round(li, 2)
        if float(ls).is_integer():
            ls = int(ls)
        else:
            ls = round(ls, 2)
        return f"[{li},{ls})"
    #con apply se aplica la función formato_intervalo 
    # a cada elemento de la columna 'intervalo'
    df['intervalo'] = df['intervalo'].apply(formato_intervalo)

    # Calculamos la marca de clase como el punto medio del intervalo original
    # lambda se usa para aplicar una función a cada elemento de la columna 'intervalo'
    df['marca_de_clase'] = intervalos_original.apply(lambda x: x.mid)

    # Frecuencia relativa y porcentaje.
    df['hi'] = df['frecuencia'] / len(datos)
    df['porcentaje'] = df['hi'] * 100
    df['Fi'] = df['frecuencia'].cumsum()
    df['Hi'] = df['hi'].cumsum()

    # Retornamos las columnas académicas para la tabla agrupada.
    return df[['intervalo', 'marca_de_clase', 'frecuencia', 'hi', 'porcentaje', 'Fi', 'Hi']]

# A continuación, se definen funciones para graficar los datos según el tipo de variable.
def plot_baston(series):
    fig, ax = plt.subplots(figsize=(6,4))
    values = series.value_counts().sort_index()
    #range(len(values)) genera una secuencia de números 
    # desde 0 hasta el número de valores únicos - 1,
    x = range(len(values))
    ax.stem(x, values.values, basefmt=" ", use_line_collection=True)
    ax.set_xticks(x)
    ax.set_xticklabels(values.index, rotation=45)
    ax.set_xlabel(series.name)
    ax.set_ylabel('Frecuencia')
    ax.set_title(f'Gráfico de Bastón - {series.name}')
    plt.tight_layout()
    return fig


def plot_histogram_polygon(series, bins=None):
    datos = series.dropna()
    n = len(datos)
    if bins is None:
        bins = int(np.ceil(1 + 3.322 * np.log10(n))) if n > 0 else 1
    fig, ax = plt.subplots(figsize=(6,4))
    counts, edges, patches = ax.hist(datos, bins=bins, color='skyblue', edgecolor='black')
    mid = (edges[:-1] + edges[1:]) / 2
    ax.plot(mid, counts, marker='o', color='red', linestyle='-')
    ax.set_xlabel(series.name)
    ax.set_ylabel('Frecuencia')
    ax.set_title(f'Histograma y Polígono de Frecuencia - {series.name}')
    plt.tight_layout()
    return fig
# `st.number_input` es una función de Streamlit para crear un campo de entrada numérica.
# Úsala directamente donde necesites un input numérico, por ejemplo:
# `valor = st.number_input('Valor', min_value=0, max_value=100, value=1)`
def main():
    # initial_sidebar_state es una funcion que permite ocultar la barra lateral
    # collapsed es una funcion que permite ocultar la barra lateral
    # expanded es una funcion que permite mostrar la barra lateral
    st.set_page_config(page_title="Ejemplo de estadistica II",page_icon="👓", layout="wide",initial_sidebar_state="collapsed")    
    # =========================================================================
# 🛠️ PANEL IZQUIERDO (SIDEBAR): CONTROL TOTAL DE INGESTACIÓN Y MENÚS
# =========================================================================
    with st.sidebar:
        try:
            logo = Image.open("images.jpg")
            st.image(logo, width=120, caption="Universidad Amazónica de Pando")
        except FileNotFoundError:
            st.image("https://cdn-icons-png.flaticon.com/512/3112/3112946.png", width=60)
        st.title("Control General")
        st.markdown("---")
    
         # Colocamos el cargador de archivos en el menú izquierdo
        archivo_cargado = st.file_uploader("📂 Cargar archivo de datos (.csv):", type=["csv"])
        st.markdown("---")
        #inicializamos variables para el menú de navegación
        modulo_principal = "🏠 Panel de Datos Base"
        variable_seleccionada = None
        opcion_grafico = None
        selected_simple = None
        selected_agrupada = None
        tipo_procesamiento = None
       
        # El menú de navegación solo se dibuja si el archivo ya fue cargado con éxito
    df_est = None
    if archivo_cargado is not None:
        df_est = load_csv(archivo_cargado)
        if df_est is None:
            st.error("No se pudo leer el archivo CSV. Verifica que el archivo esté en formato CSV válido.")
            return
        #define las columnas cuantitativas y cualitativas para el menú de navegación
        columnas_cuantitativas = list(df_est.select_dtypes(include=[np.number]).columns)
        columnas_cualitativas = list(df_est.select_dtypes(include=['object', 'category']).columns)
        #Filtra variables cuantitativas tabla de frecuencia simple o agruapa
        columnas_simples=[]
        columnas_agrupadas=[]
        for col in columnas_cuantitativas:
            #st.write(f"Variable: {col} - Unicos: {df_est[col].nunique()} - Tipo: {df_est[col].dtype}")
            if df_est[col].nunique() < 20 and not df_est[col].dtype == 'int64':
                
                columnas_simples.append(col)
            else:
                columnas_agrupadas.append(col)
        # =========================================================================
        # ⚙️ CONSTRUCCIÓN DEL MENÚ INTERACTIVO EN EL SIDEBAR
        # =========================================================================
        with st.sidebar:
            modulo_principal = st.radio(
            "Selecciona la fase de análisis:",
            ["🏠 Panel de Datos Base", "📊 Variables Cualitativas", "📈 Variables Cuantitativas"])
            st.markdown("---")
            # LÓGICA DEL SUB-MENÚ PARA CUALITATIVAS
            if "Cualitativas" in modulo_principal:
                if len(columnas_cualitativas) > 0:
                    variable_seleccionada = st.selectbox("🔤 Variable Cualitativa:", columnas_cualitativas)
                    opcion_grafico = st.selectbox("🎨 Formato de Gráfico:", ["Gráfico de Barras", "Gráfico de Torta"])
                    tipo_procesamiento = "cualitativa"
                else:
                    st.warning("No se detectaron variables cualitativas.")
                
            # LÓGICA DEL SUB-MENÚ PARA CUANTITATIVAS (Tu regla exacta)
            elif "Cuantitativas" in modulo_principal:
                if len(columnas_simples) > 0 and len(columnas_agrupadas) > 0:
                    menu_cuantitativas = st.radio(
                        "Elige la variable cuantitativa a analizar",
                        ["Datos Simples (Discretos < 20 únicos)", "Datos Agrupados (Continuos / Rango Amplio)"]
                    )
                    if menu_cuantitativas.startswith("Datos Simples"):
                        selected_simple = st.selectbox("🔢 Datos Simples (Discretos < 20 únicos):", columnas_simples)
                        tipo_procesamiento = "cuant_simple"
                    else:
                        selected_agrupada = st.selectbox("📐 Datos Agrupados (Continuos / Rango Amplio):", columnas_agrupadas)
                        tipo_procesamiento = "cuant_agrupada"
                elif len(columnas_simples) > 0:
                    selected_simple = st.selectbox("🔢 Datos Simples (Discretos < 20 únicos):", columnas_simples)
                    tipo_procesamiento = "cuant_simple"
                elif len(columnas_agrupadas) > 0:
                    selected_agrupada = st.selectbox("📐 Datos Agrupados (Continuos / Rango Amplio):", columnas_agrupadas)
                    tipo_procesamiento = "cuant_agrupada"
                else:
                    st.warning("No se detectaron variables cuantitativas.")              
            st.caption("Estudiante: JORGE CHURA FERNANDEZ | RU:43417 ")
# =========================================================================
# 🖥️ CONTENIDO CENTRAL: REACCIÓN DINÁMICA A LOS DATOS
# =========================================================================
    st.title("📊 Plataforma Automatizada de Procesamiento Estadístico",text_alignment="center")
    st.markdown("### *Universidad Amazónica de Pando - Área de Tecnologías - Ingenieria de Sistemas*",text_alignment="center")
    if archivo_cargado is not None:
    #============================================================================
    # Conteo de columnas cuantitativas y cualitativas    
    # select_dtypes incluye np.number solo columnas numéricas (enteros y decimales)
        columnas_cuantitativas = df_est.select_dtypes(include=[np.number]).columns
        cant_cuantitativas = len(columnas_cuantitativas)
    
    # select_dtypes con 'object' o 'category' para identificar columnas de texto
        columnas_cualitativas = df_est.select_dtypes(include=['object', 'category']).columns
        cant_cualitativas = len(columnas_cualitativas)
    #============================================================================
        
        st.header("Vista Previa de los Datos Cargados")
        col1,col2,col3,col4=st.columns(4)
        col1.metric("Número de registros", len(df_est))
        col2.metric("Total de columnas detectadas", len(df_est.columns))
        col3.metric("Total Columnas cualitativas", cant_cualitativas)
        col4.metric("Total Columnas cuantitativas", cant_cuantitativas)
        st.dataframe(df_est, use_container_width=True)


    #carga el dataframe
    
    #st.dataframe(df_est,use_container_width=True)  
    #explicar sample para quesirve al programador
    #sample es una funcion que permite seleccionar una muestra aleatoria de un dataframe
    #n es el tamaño de la muestra
    #random_state es el estado de la semilla aleatoria
    #que significa semila aleatoria

        st.header("Análisis de la variable seleccionada")
        if df_est is None:
            st.warning("No hay datos cargados. Sube un archivo CSV para ver los análisis.")
            return

        # Mostrar resultado según tipo de procesamiento elegido en el sidebar
        #locals() devuelve un diccionario con las variables locales de la función main(),
        #esto permite verificar si las variables tipo_procesamiento, variable_seleccionada, 
        # opcion_grafico, selected_simple y selected_agrupada existen antes de usarlas
        if 'tipo_procesamiento' in locals() and tipo_procesamiento == 'cualitativa' and variable_seleccionada:
            #astype(str) convierte la serie a tipo string para evitar problemas con variables numéricas que se tratan como cualitativas
            serie = df_est[variable_seleccionada].astype(str)
            frec = freq_table_simple(serie)
            col1, col2 = st.columns([1,1])
            with col1:
                st.subheader(f'Tabla de frecuencias - {variable_seleccionada}')
                st.dataframe(frec, use_container_width=True)
            with col2:
                fig, ax = plt.subplots(figsize=(6,4))
                if opcion_grafico and "Barras" in opcion_grafico:
                    ax.bar(frec[variable_seleccionada], frec['frecuencia'], color=sns.color_palette("pastel"))
                    ax.set_xlabel(variable_seleccionada)
                    ax.set_ylabel('Frecuencia')
                    ax.set_title(f'Gráfico de Barras - {variable_seleccionada}')
                    for i,v in enumerate(frec['frecuencia']):
                        ax.text(i, v + 0.5, str(v), ha='center', fontweight='bold')
                else:
                    ax.pie(frec['porcentaje'], labels=frec[variable_seleccionada], autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel"))
                    ax.set_title(f'Gráfico de Pastel - {variable_seleccionada}')
                st.pyplot(fig)

        elif 'tipo_procesamiento' in locals() and tipo_procesamiento == 'cuant_simple' and selected_simple:
            #pd.to_numeric convierte la serie a tipo numérico, errors='coerce' 
            # errors='coerce' convierte los valores no convertibles en NaN
            serie = pd.to_numeric(df_est[selected_simple], errors='coerce')
            frec = freq_table_simple(serie)
            col1, col2 = st.columns([1,1])
            with col1:
                st.subheader(f'Tabla de frecuencias - {selected_simple}')
                st.dataframe(frec, use_container_width=True)
            with col2:
                fig = plot_baston(serie)
                st.pyplot(fig)

        elif 'tipo_procesamiento' in locals() and tipo_procesamiento == 'cuant_agrupada' and selected_agrupada:
            serie = pd.to_numeric(df_est[selected_agrupada], errors='coerce')
            df_freq = freq_table_agrupada(serie)
            col1, col2 = st.columns([1,1])
            with col1:
                st.subheader(f'Tabla de frecuencias agrupadas - {selected_agrupada}')
                st.dataframe(df_freq, use_container_width=True)
            with col2:
                fig = plot_histogram_polygon(serie)
                st.pyplot(fig)

        else:
            st.info("Selecciona una variable en el menú lateral para ver la tabla de frecuencias y el gráfico correspondiente.")
    else:
        st.warning("Por favor, carga un archivo CSV para visualizar los datos y gráficos.")
         
if  __name__ == "__main__":
    main()