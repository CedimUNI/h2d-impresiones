import streamlit as st
import pandas as pd
import requests
from io import BytesIO

# 1. Configuración de la interfaz estilo GitHub Dark Mode
st.set_page_config(
    page_title="H2D 3D Printing Status",
    page_icon="🖨️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Estilos CSS personalizados para clonar la estética visual de GitHub
st.markdown("""
    <style>
        /* Fondo oscuro general */
        .stApp { background-color: #0d1117; color: #c9d1d9; }
        
        /* Títulos y fuentes tipográficas */
        h1 { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; font-weight: 600; color: #f0f6fc; }
        .stCaption { color: #8b949e !important; }
        
        /* Input de búsqueda estilo GitHub Issues */
        .stTextInput input {
            background-color: #161b22 !important;
            color: #c9d1d9 !important;
            border: 1px solid #30363d !important;
            border-radius: 6px !important;
        }
        .stTextInput input:focus { border-color: #58a6ff !important; box-shadow: none !important; }
        
        /* Contenedor de la tabla de datos */
        .stDataFrame { border: 1px solid #30363d; border-radius: 6px; background-color: #161b22; }
    </style>
""", unsafe_allow_html=True)

st.title("📋 Cola de Impresiones - H2D")
st.caption("Sistema de control de impresión 3D en tiempo real para el taller. Desarrollado en modo ingeniería.")

# 2. Enlace directo de descarga de datos de tu OneDrive institucional de la UNI
SHAREPOINT_URL = "https://uniedupe93141-my.sharepoint.com/:x:/g/personal/cedim_uni_uni_edu_pe/IQAiBAaa2YyyQZw7ukcTAwy7AY_Dmq5E8nvT8vy2IxphLB4?download=1"

@st.cache_data(ttl=5) # Sincroniza y limpia caché cada 5 segundos al refrescar la web
def cargar_datos():
    # Añadimos cabeceras de navegador (User-Agent) para evitar que SharePoint bloquee la petición local
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(SHAREPOINT_URL, headers=headers)
    # Leemos el Excel crudo para buscar los encabezados dinámicamente
    return pd.read_excel(BytesIO(response.content), sheet_name=0, header=None)

try:
    df_crudo = cargar_datos()
    
    # 3. Escaneo inteligente de la matriz para ubicar los nombres de las columnas
    fila_cabecera = None
    for idx, valor in enumerate(df_crudo[0]):
        if str(valor).strip().upper() == "COTIZADOR":
            fila_cabecera = idx
            break

    if fila_cabecera is not None:
        # Reestructuramos la tabla tomando la fila encontrada como las cabeceras reales
        df = df_crudo.iloc[fila_cabecera + 1:].copy()
        df.columns = df_crudo.iloc[fila_cabecera].str.strip()
        
        # Limpieza profunda: quitamos celdas vacías y eliminamos las filas de relleno con ceros
        df = df.dropna(subset=["COTIZADOR"])
        df = df[df["COTIZADOR"].astype(str).str.strip() != "0"]
        df = df[df["COTIZADOR"].astype(str).str.strip() != "0.0"]
        
        # Seleccionamos las columnas clave de cara al público del laboratorio
        columnas_visibles = ["COTIZADOR", "PAGADO"]
        columnas_validas = [col for col in columnas_visibles if col in df.columns]
        df_mostrar = df[columnas_validas].copy()
        
        # 4. Buscador en tiempo real interactivo
        buscador = st.text_input("", placeholder="🔍 Buscar por tu nombre (Ej. JOHAN, ARTURO, BRNR)...").strip().upper()
        
        if buscador:
            df_mostrar = df_mostrar[df_mostrar["COTIZADOR"].astype(str).str.upper().str.contains(buscador)]
            
        # 5. Desplegar la tabla adaptada y limpia en pantalla
        st.dataframe(
            df_mostrar, 
            use_container_width=True,
            hide_index=True
        )
    else:
        st.warning("Estructura base mapeada. Esperando actualización de datos en la celda 'COTIZADOR' de la columna A.")

except Exception as e:
    st.error("🔄 Sincronizando con los servidores de Microsoft... Si el problema persiste, verifica tu conexión a internet.")