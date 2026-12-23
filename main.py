import streamlit as st
import pandas as pd
import glob
import base64
import re
import html
import unicodedata
from io import BytesIO
from datetime import datetime, date, timedelta
import pytz
import gspread
from google.oauth2.service_account import Credentials
import streamlit.components.v1 as components

# --- 1. CONFIGURACIÓN DE PÁGINA Y ESTILOS NEÓN + VIDEO LOCAL DE FONDO ---
st.set_page_config(
    page_title="CON - Recursos Humanos",
    layout="wide",
    initial_sidebar_state="expanded",
)

@st.cache_data
def cargar_video_fondo():
    archivos_video = (
        glob.glob("*VIDEO*.mp4") + glob.glob("*video*.mp4") + glob.glob("*.mp4")
    )
    if archivos_video:
        try:
            with open(archivos_video[0], "rb") as f:
                return base64.b64encode(f.read()).decode()
        except Exception as e:
            print(f"Error cargando video: {e}")
    return ""

video_base64 = cargar_video_fondo()

# Estilos CSS avanzados para el fondo de video local y efectos neón corporativos
st.markdown(
    f"""
    <style>
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}

    /* Header transparente (sin ocultarlo del todo para no perder el botón en móviles) */
    header[data-testid="stHeader"] {{
        background: transparent !important;
    }}
    [data-testid="stToolbar"], [data-testid="stDecoration"] {{
        visibility: hidden !important;
        display: none !important;
    }}

    /* BLOQUEO: Oculta el botón "<<" para que los usuarios no cierren el menú lateral */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stSidebar"] button[kind="header"],
    [data-testid="stSidebar"] [data-testid="baseButton-headerNoPadding"] {{
        display: none !important;
    }}

    /* Mantiene el panel lateral siempre visible y fijo en pantallas de escritorio */
    @media (min-width: 768px) {{
        [data-testid="stSidebar"] {{
            min-width: 280px !important;
            max-width: 280px !important;
            transform: none !important;
            visibility: visible !important;
        }}
    }}

    /* Si se abre desde celular, mantiene visible la flecha ">>" en neón */
    [data-testid="stExpandSidebarButton"],
    [data-testid="collapsedControl"] {{
        visibility: visible !important;
        color: #00d4ff !important;
        background-color: rgba(10, 15, 25, 0.9) !important;
        border: 1px solid #00d4ff !important;
        border-radius: 8px !important;
    }}

    /* Fondo de video fijo a pantalla completa */
    .video-background {{
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        z-index: -99999;
        overflow: hidden;
        pointer-events: none;
    }}
    .video-background video {{
        width: 100vw;
        height: 100vh;
        object-fit: cover;
    }}

    /* Transparencia total en contenedores principales de Streamlit */
    .stApp, .block-container, [data-testid="stVerticalBlock"] {{
        background: transparent !important;
    }}

    /* Paneles con efecto Neón */
    [data-testid="stSidebar"] {{
        background-color: rgba(10, 15, 25, 0.85) !important;
        border-right: 2px solid #00d4ff !important;
        box-shadow: 5px 0 20px rgba(0, 212, 255, 0.4);
    }}

    div[data-testid="stForm"], .neon-card {{
        background-color: rgba(10, 15, 25, 0.85) !important;
        border: 2px solid #00d4ff !important;
        border-radius: 15px;
        padding: 25px;
        box-shadow: 0 0 25px rgba(0, 212, 255, 0.5);
    }}

    /* Estilo para las Pestañas (Tabs) */
    div[data-testid="stTabs"] button {{
        color: #ffffff !important;
        font-weight: bold;
        font-size: 16px;
    }}
    div[data-testid="stTabs"] button[aria-selected="true"] {{
        border-bottom-color: #00d4ff !important;
        background-color: rgba(0, 212, 255, 0.15) !important;
        color: #00d4ff !important;
        text-shadow: 0 0 8px rgba(0, 212, 255, 0.8);
    }}

    /* Estilo para Tablas (sin afectar el tooltip flotante de los gráficos) */
    .stMarkdown table {{
        width: 100%;
        color: white !important;
        background-color: rgba(10, 15, 25, 0.7);
        border-collapse: collapse;
    }}
    .stMarkdown th, .stMarkdown td {{
        border: 1px solid #00d4ff !important;
        padding: 8px;
        text-align: center;
    }}
    .stMarkdown th {{
        background-color: rgba(0, 212, 255, 0.2);
        color: #00d4ff !important;
    }}

    /* Mantener el tooltip de los gráficos compacto y oculto cuando no está activo */
    #vg-tooltip-element {{
        background-color: rgba(10, 15, 25, 0.95) !important;
        border: 1px solid #00d4ff !important;
        color: #ffffff !important;
        width: auto !important;
    }}
    #vg-tooltip-element table {{
        width: auto !important;
        border: none !important;
        background: transparent !important;
    }}
    #vg-tooltip-element td {{
        border: none !important;
        padding: 2px 6px !important;
        text-align: left !important;
    }}

    /* Efecto Neón en Textos y Títulos */
    h1, h2, h3, label, p, .neon-text {{
        color: #ffffff !important;
        text-shadow: 0 0 8px rgba(0, 212, 255, 0.8), 0 0 20px rgba(0, 212, 255, 0.4);
    }}

    .author {{
        font-size: 12px;
        color: #00ffff !important;
        font-weight: bold;
        letter-spacing: 2px;
        text-shadow: 0 0 10px #00ffff;
    }}

    /* Estilo Neón para Botones */
    div.stButton > button, div.stFormSubmitButton > button, div.stDownloadButton > button {{
        background-color: rgba(10, 15, 25, 0.9) !important;
        color: white !important;
        border: 2px solid #00d4ff !important;
        border-radius: 8px;
        box-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
        transition: 0.3s ease;
    }}
    div.stButton > button:hover, div.stFormSubmitButton > button:hover, div.stDownloadButton > button:hover {{
        background-color: #00d4ff !important;
        color: #000000 !important;
        box-shadow: 0 0 20px #00d4ff;
    }}
    div.stButton > button p, div.stFormSubmitButton > button p, div.stDownloadButton > button p {{
        color: white !important;
        font-weight: bold;
    }}
    div.stButton > button:hover p, div.stFormSubmitButton > button:hover p, div.stDownloadButton > button:hover p {{
        color: black !important;
    }}
    </style>

    <div class="video-background">
        <video autoplay loop muted playsinline>
            <source src="data:video/mp4;base64,{video_base64}" type="video/mp4">
        </video>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- CONFIGURACIÓN DE ACCESOS Y ROLES (SOLO EDITABLE DESDE EL CÓDIGO) ---
USUARIOS_PERMITIDOS = {
    "TANISHKA CONEY": "12484",
    "FERNANDO GONZALEZ": "21895",
    "LORENZO BOWEN": "10924",
    "MIRNA RIVERA": "20146",
    "ALISJHON": "199432",
    "ALBERTO AYALA": "24561",
    "DANILO SMITH": "49431",
    "VICTOR MARTINEZ": "8-846-1381",
    "COMDA": "COMDA27",
    "CONC5": "CONC52026",
    "CORCOLON": "CORCOLONC3",
    "COMSAM": "COMSAM2706",
    "COMAR": "COMAR2705",
    "COMCHE": "COMCHE2703",
    "COMCHEP": "COMCHEP2701",
    "CEVIBO": "CEVIBO2700",
    "JOAQUIN CHI": "10821",
}

ROLES_USUARIOS = {
    "TANISHKA CONEY": "ADMINISTRADOR",
    "FERNANDO GONZALEZ": "INVITADO",
    "LORENZO BOWEN": "INVITADO",
    "MIRNA RIVERA": "ADMINISTRADOR",
    "ALISJHON": "ADMINISTRADOR",
    "ALBERTO AYALA": "ADMINISTRADOR",
    "DANILO SMITH": "ADMINISTRADOR",
    "VICTOR MARTINEZ": "INVITADO",
    "COMDA": "INVITADO",
    "CONC5": "INVITADO",
    "CORCOLON": "INVITADO",
    "COMSAM": "INVITADO",
    "COMAR": "INVITADO",
    "COMCHE": "INVITADO",
    "COMCHEP": "INVITADO",
    "CEVIBO": "INVITADO",
    "JOAQUIN CHI": "INVITADO",
}

CENTRO_POR_USUARIO = {
    "COMDA": "COMDA",
    "CONC5": "CON",
    "CORCOLON": "CORCOL",
    "COMSAM": "COMSAM",
    "COMAR": "COMAR",
    "COMCHE": "COMCH",
    "COMCHEP": "COMCHEP",
    "CEVIBO": "CEVIBO",
}

ACCESO_MODULOS_POR_ROL = {
    "INVITADO": {
        "📈 Dashboard Ejecutivo": "HABILITADO",
        "➕ Registro Individual": "DESHABILITADO",
        "🔄 Movimiento de Unidades": "DESHABILITADO",
        "🩺 Permisos, Incapacidades, Licencias y Vacaciones": "HABILITADO",
        "📋 Parte Diario de Personal": "HABILITADO",
        "📊 Consulta de Bases de Datos": "HABILITADO",
        "⚖️ Sanciones y Expediente": "HABILITADO",
        "🪪 Hoja Mecanizada": "DESHABILITADO",
        "💬 Chat Institucional": "HABILITADO",
        "🛠️ Módulo de Operación": "DESHABILITADO",
    },
    "ADMINISTRADOR": {
        "📈 Dashboard Ejecutivo": "HABILITADO",
        "➕ Registro Individual": "HABILITADO",
        "🔄 Movimiento de Unidades": "HABILITADO",
        "🩺 Permisos, Incapacidades, Licencias y Vacaciones": "HABILITADO",
        "📋 Parte Diario de Personal": "HABILITADO",
        "📊 Consulta de Bases de Datos": "HABILITADO",
        "⚖️ Sanciones y Expediente": "HABILITADO",
        "🪪 Hoja Mecanizada": "HABILITADO",
        "💬 Chat Institucional": "HABILITADO",
        "🛠️ Módulo de Operación": "HABILITADO",
    },
}

MODULOS_MENU = list(ACCESO_MODULOS_POR_ROL["ADMINISTRADOR"].keys())

def modulos_habilitados_para_rol(rol_usuario: str) -> list[str]:
    rol = (rol_usuario or "INVITADO").strip().upper()
    if rol == "ADMINISTRADOR":
        return MODULOS_MENU.copy()
    reglas = ACCESO_MODULOS_POR_ROL.get(rol, ACCESO_MODULOS_POR_ROL["INVITADO"])
    return [
        mod for mod in MODULOS_MENU
        if str(reglas.get(mod, "DESHABILITADO")).strip().upper() == "HABILITADO"
    ]

def obtener_usuarios_permitidos():
    try:
        if "usuarios_permitidos" in st.secrets:
            sec_users = dict(st.secrets["usuarios_permitidos"])
            if sec_users:
                return {str(k).strip().upper(): str(v).strip().upper() for k, v in sec_users.items()}
    except Exception:
        pass
    return USUARIOS_PERMITIDOS

# --- CONFIGURACIÓN DE GOOGLE SHEETS ---
ID_HOJA = "10RXYbyOVD8DVUvwCDwVa3Btpj9dd2mLv5cacJRCAKes"
PESTANA_PERSONAL = "Plan_de_Recojo"
PESTANA_AGREGADAS = "Unidades_Agregadas"
PESTANA_JUB_PRES_TRAS = "Vac.Jubilacion_U.Prestados_U.Trasladados"
PESTANA_NOVEDADES = "Permiso,incapacidad,licencia"
PESTANA_PARTE_DIARIO = "Parte_Diario_Personal"
PESTANA_CHAT = "Chat_Institucional"
PESTANA_SANCIONES = "Sanciones_y_Expediente"

PESTANAS_UNIDADES = [
    PESTANA_PERSONAL,
    PESTANA_AGREGADAS,
    PESTANA_JUB_PRES_TRAS,
]

PESTANAS_ORDENADAS_RANGO = {
    PESTANA_PERSONAL,
    PESTANA_AGREGADAS,
}

COLUMNAS_OFICIALES = [
    "TIMESTAMP", "USUARIO_REGISTRO", "RANGO", "POSIC", "PLACA_METALICA",
    "NOMBRE", "APELLIDO", "CEDULA", "FECHA_NACIMIENTO", "EDAD", "GENERO",
    "TELEFONO_PERSONAL", "ESTAMENTO", "NUM_PROMOCION", "DESCRIPCION_PROMOCION",
    "FECHA_INGRESO", "ANOS_SERVICIOS", "RES_OGD_ASIG", "ASIG_TRASLADO",
    "DIREC_DEPEN", "ASIGNADO_CENTRO", "U_CENTRO_ASIGNADO", "DEPARTAMENTO",
    "TURNO", "GRUPO", "FUNCION", "ESTADO_STATUS", "OPERAT_NO_OPERAT",
    "PERM_TEMP", "CONDICION", "APTO_NO_APTO", "NIVEL_SALUD", "OBSERVACION",
    "CERT_BUENA_SALUD", "FECHA_DIAGNOSTICO", "F_PROX_EVALUACION",
    "SALUD_OCUPACIONAL", "PENSIONADO", "PROVINCIA", "DISTRITO",
    "CORREGIMIENTO", "LUGAR", "TIPO_SANGRE", "NOMBRE_EMERGENCIA",
    "PARENTESCO", "TELEFONO_EMERGENCIA", "ESTADO_CIVIL", "DONANTE_SANGRE",
    "SECUNDARIA", "UNIVERSIDAD", "HIJOS_M", "HIJAS_F", "TOTAL_HIJOS",
    "TALLA_CAMISA", "TALLA_PANTALON", "TALLA_SUETER", "TALLA_BOTAS",
    "TALLA_ZAPATOS", "TALLA_QUEPI", "TALLA_CORREA",
]

COLUMNAS_NOVEDADES = [
    "ID_NOVEDAD", "TIMESTAMP", "USUARIO_REGISTRO", "RANGO", "POSIC",
    "NOMBRE", "APELLIDO", "CEDULA", "ESTAMENTO", "ASIGNADO_CENTRO",
    "DEPARTAMENTO", "TURNO", "GRUPO", "FUNCION", "IMPACTO_OPERATIVO",
    "TIPO_NOVEDAD", "SUBTIPO_MOTIVO", "FECHA_INICIO", "FECHA_FIN",
    "DIAS_TOTALES", "DIAS_RESTANTES", "ESTADO_TRAMITE", "ALERTA_REINTEGRO",
    "NUM_DOCUMENTO_RESPALDO", "ENTIDAD_EMISORA", "AUTORIZADO_POR",
    "OBSERVACION",
]

COLUMNAS_PARTE_DIARIO = [
    "ID_REGISTRO", "FECHA_PARTE", "HORA_REGISTRO", "USUARIO_REGISTRO",
    "CENTRO", "TURNO", "GRUPO_GUARDIA", "REGIMEN_TURNO", "DEPARTAMENTO",
    "RANGO", "POSIC", "NOMBRE", "APELLIDO", "CEDULA", "ESTAMENTO",
    "ORIGEN_BASE", "ASISTENCIA_TURNO", "MOTIVO_FALTA",
    "TIPO_NOVEDAD_CRUCE", "DOCUMENTO_RESPALDO", "OBSERVACION",
]

COLUMNAS_CHAT = ["TIMESTAMP", "USUARIO", "PRIORIDAD", "MENSAJE"]

COLUMNAS_SANCIONES = [
    "ID_EXPEDIENTE", "TIMESTAMP", "USUARIO_REGISTRO",
    "RANGO", "POSIC", "NOMBRE", "APELLIDO", "CEDULA", "ESTAMENTO",
    "ASIGNADO_CENTRO", "DEPARTAMENTO", "TURNO", "GRUPO",
    "CATEGORIA_DOC", "GRAVEDAD", "DIAS_SANCION_ARRESTO",
    "FECHA_HECHO_EMISION", "FECHA_INICIO_CUMPLIMIENTO", "FECHA_FIN_CUMPLIMIENTO",
    "NUM_RESOLUCION_EXP", "AUTORIDAD_QUE_IMPONE", "ESTADO_EXPEDIENTE",
    "RESUMEN_MOTIVO_ARTICULO", "ENLACE_DOCUMENTO_DRIVE",
]

JERARQUIA_RANGOS = {
    "COMISIONADO": 1, "COMISIONADO (A)": 1, "COMISIONADA": 1, "COM.": 1,
    "SUBCOMISIONADO": 2, "SUBCOMISIONADA": 2, "SUBCOM.": 2, "SUBCOM": 2,
    "MAYOR": 3, "CAPITÁN": 4, "CAPITAN": 4, "TENIENTE": 5, "SUBTENIENTE": 6,
    "SARGENTO 1º": 7, "SARGENTO 1°": 7, "SARGENTO 1RO": 7, "SARGENTO PRIMERO": 7,
    "SARGENTO 2º": 8, "SARGENTO 2°": 8, "SARGENTO 2DO": 8, "SARGENTO SEGUNDO": 8,
    "CABO 1º": 9, "CABO 1°": 9, "CABO 1RO": 9, "CABO PRIMERO": 9,
    "CABO 2º": 10, "CABO 2°": 10, "CABO 2DO": 10, "CABO SEGUNDO": 10,
    "AGENTE": 11, "MINSEG": 12, "M.N.J.": 13, "M.N.J": 13, "MNJ": 13,
}

DASH_CENTROS_OFICIALES = [
    "CON", "CORCOL", "COMCH", "COMDA", "COMAR", "COMSAM", "COMCHEP", "CEVIBO",
]
DASH_ESTAMENTOS_OFICIALES = ["PNP", "SENAN", "SENAFRONT", "MINSEG", "MNJ"]
DASH_ESTAMENTOS_JUBILACION = ["PNP", "SENAFRONT", "SENAN", "MINSEG", "MNJ"]
DASH_RANGOS_OFICIALES = [
    "COMISIONADO", "SUBCOMISIONADO", "MAYOR", "CAPITÁN", "TENIENTE",
    "SUBTENIENTE", "SARGENTO 1º", "SARGENTO 2º", "CABO 1º", "CABO 2º",
    "AGENTE", "MINSEG", "MNJ",
]

DASH_MAPA_CENTROS = {
    "CON": "CON", "C.O.N": "CON", "C.O.N.": "CON",
    "CORCOL": "CORCOL", "COR/COL": "CORCOL", "COR-COLÓN": "CORCOL", "COR-COLON": "CORCOL",
    "COMCH": "COMCH", "COM/CH": "COMCH", "COM CH": "COMCH",
    "COMDA": "COMDA", "COM/DA": "COMDA", "COM DA": "COMDA", "CALLE B SUR DAVID": "COMDA",
    "COMAR": "COMAR", "COM/AR": "COMAR", "COM AR": "COMAR",
    "COMSAM": "COMSAM", "COM/SAM": "COMSAM", "COM SAM": "COMSAM",
    "COMCHEP": "COMCHEP", "COM/CHEP": "COMCHEP", "COM CHEP": "COMCHEP",
    "CEVIBO": "CEVIBO", "CE/VIBO": "CEVIBO", "CEVI/BO": "CEVIBO",
}

DASH_MAPA_ESTAMENTOS = {
    "P.N": "PNP", "P.N.": "PNP", "PN": "PNP", "PNP": "PNP",
    "POLICIA NACIONAL": "PNP", "POLICÍA NACIONAL": "PNP",
    "SENAN": "SENAN", "SENAFRONT": "SENAFRONT", "SNFR": "SENAFRONT",
    "S.N.F": "SENAFRONT", "S.N.F.": "SENAFRONT", "MINSEG": "MINSEG",
    "MNJ": "MNJ", "M.N.J": "MNJ", "M.N.J.": "MNJ",
}

DASH_MAPA_RANGOS = {
    "COMISIONADO": "COMISIONADO", "COMISIONADO (A)": "COMISIONADO", "COMISIONADA": "COMISIONADO", "COM.": "COMISIONADO",
    "SUBCOMISIONADO": "SUBCOMISIONADO", "SUBCOMISIONADA": "SUBCOMISIONADO", "SUBCOM.": "SUBCOMISIONADO", "SUBCOM": "SUBCOMISIONADO",
    "MAYOR": "MAYOR", "CAPITÁN": "CAPITÁN", "CAPITAN": "CAPITÁN", "CAP.": "CAPITÁN",
    "TENIENTE": "TENIENTE", "TTE.": "TENIENTE", "SUBTENIENTE": "SUBTENIENTE", "SUBTTE.": "SUBTENIENTE",
    "SARGENTO 1º": "SARGENTO 1º", "SARGENTO 1°": "SARGENTO 1º", "SARGENTO 1RO": "SARGENTO 1º", "SARGENTO PRIMERO": "SARGENTO 1º",
    "SGTO 1º": "SARGENTO 1º", "SGTO 1°": "SARGENTO 1º",
    "SARGENTO 2º": "SARGENTO 2º", "SARGENTO 2°": "SARGENTO 2º", "SARGENTO 2DO": "SARGENTO 2º", "SARGENTO SEGUNDO": "SARGENTO 2º",
    "SGTO 2º": "SARGENTO 2º", "SGTO 2°": "SARGENTO 2º",
    "CABO 1º": "CABO 1º", "CABO 1°": "CABO 1º", "CABO 1RO": "CABO 1º", "CABO PRIMERO": "CABO 1º",
    "CABO 2º": "CABO 2º", "CABO 2°": "CABO 2º", "CABO 2DO": "CABO 2º", "CABO SEGUNDO": "CABO 2º",
    "AGENTE": "AGENTE", "MINSEG": "MINSEG", "MNJ": "MNJ", "M.N.J": "MNJ", "M.N.J.": "MNJ",
}


def _dash_norm_txt(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    return " ".join(str(val).strip().upper().split())

def _dash_sin_tildes(txt):
    return "".join(
        c for c in unicodedata.normalize("NFD", txt)
        if unicodedata.category(c) != "Mn"
    )

def _resolver_centro_dashboard(row):
    for col in ("ASIGNADO_CENTRO", "DIREC_DEPEN"):
        if col in row:
            raw = _dash_norm_txt(row[col])
            c = DASH_MAPA_CENTROS.get(raw, raw.replace("/", ""))
            if c in DASH_CENTROS_OFICIALES:
                return c
    return ""

def _normalizar_base_dashboard(df_recojo, df_agregadas):
    frames = []
    for df_src in (df_recojo, df_agregadas):
        if df_src is not None and not df_src.empty:
            frames.append(df_src.copy())

    if not frames:
        return pd.DataFrame(
            columns=["CENTRO_NORM", "ESTAMENTO_NORM", "RANGO_NORM", "OPERAT_NORM"]
        )

    df = pd.concat(frames, ignore_index=True)

    col_centro = "ASIGNADO_CENTRO" if "ASIGNADO_CENTRO" in df.columns else None
    col_est = "ESTAMENTO" if "ESTAMENTO" in df.columns else None
    col_rango = "RANGO" if "RANGO" in df.columns else None
    col_op = "OPERAT_NO_OPERAT" if "OPERAT_NO_OPERAT" in df.columns else None

    df["CENTRO_NORM"] = (
        df[col_centro].apply(lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", "")))
        if col_centro
        else ""
    )
    df["ESTAMENTO_NORM"] = (
        df[col_est].apply(lambda x: DASH_MAPA_ESTAMENTOS.get(_dash_norm_txt(x), _dash_norm_txt(x)))
        if col_est
        else ""
    )

    def _mapear_rango_fila(row):
        r_raw = _dash_norm_txt(row[col_rango]) if col_rango else ""
        r_norm = DASH_MAPA_RANGOS.get(r_raw, r_raw)
        if r_norm in DASH_RANGOS_OFICIALES:
            return r_norm
        est_n = row["ESTAMENTO_NORM"]
        if est_n in ("MINSEG", "MNJ"):
            return est_n
        return r_norm

    df["RANGO_NORM"] = df.apply(_mapear_rango_fila, axis=1)
    df["OPERAT_NORM"] = df[col_op].apply(_dash_norm_txt) if col_op else ""

    return df[df["CENTRO_NORM"].isin(DASH_CENTROS_OFICIALES)].copy()

def _normalizar_vacaciones_jubilacion(df_jpt):
    if df_jpt is None or df_jpt.empty:
        return pd.DataFrame(columns=["CENTRO_NORM", "ESTAMENTO_NORM"])

    df = df_jpt.copy()
    if "ESTADO_STATUS" not in df.columns:
        return pd.DataFrame(columns=["CENTRO_NORM", "ESTAMENTO_NORM"])

    st_limpio = df["ESTADO_STATUS"].apply(lambda x: _dash_sin_tildes(_dash_norm_txt(x)))
    es_vac_jubilacion = st_limpio.str.contains(r"VACACION.*JUBIL", regex=True, na=False)

    df_vac = df[es_vac_jubilacion].copy()
    if df_vac.empty:
        return pd.DataFrame(columns=["CENTRO_NORM", "ESTAMENTO_NORM"])

    df_vac["CENTRO_NORM"] = df_vac.apply(_resolver_centro_dashboard, axis=1)
    col_est = "ESTAMENTO" if "ESTAMENTO" in df_vac.columns else None
    df_vac["ESTAMENTO_NORM"] = (
        df_vac[col_est].apply(lambda x: DASH_MAPA_ESTAMENTOS.get(_dash_norm_txt(x), _dash_norm_txt(x)))
        if col_est
        else ""
    )

    return df_vac[df_vac["CENTRO_NORM"].isin(DASH_CENTROS_OFICIALES)].copy()

def formulas_fila_personal(num_fila):
    f_edad = f'=IF(ISBLANK(I{num_fila}),"",DATEDIF(I{num_fila},TODAY(),"Y"))'
    f_serv = f'=IF(ISBLANK(P{num_fila}),"",DATEDIF(P{num_fila},TODAY(),"Y"))'
    f_hijos = f'=IF(AND(ISBLANK(AY{num_fila}),ISBLANK(AZ{num_fila})),"",SUM(AY{num_fila}:AZ{num_fila}))'
    return f_edad, f_serv, f_hijos

def formulas_fila_novedad(num_fila):
    f_tot = f'=IF(OR(ISBLANK(R{num_fila}),ISBLANK(S{num_fila})),"",S{num_fila}-R{num_fila}+1)'
    f_rest = f'=IF(ISBLANK(S{num_fila}),"",MAX(0,S{num_fila}-TODAY()))'
    f_alerta = (
        f'=IF(V{num_fila}="","",IF(V{num_fila}="FINALIZADO","REINCORPORADO",'
        f'IF(V{num_fila}="ANULADO","ANULADO",IF(ISBLANK(S{num_fila}),"",'
        f'IF(S{num_fila}<TODAY(),"VENCIDO · DEBÍA REINCORPORARSE EL "&TEXT(S{num_fila}+1,"yyyy-mm-dd"),'
        f'IF(S{num_fila}-TODAY()<=2,"PRÓXIMO A REINCORPORAR ("&MAX(0,S{num_fila}-TODAY())&" DÍAS REST.) · REINCORPORA EL "&TEXT(S{num_fila}+1,"yyyy-mm-dd"),'
        f'"EN CURSO · LLEVA "&MAX(1,TODAY()-R{num_fila}+1)&" DÍA(S), QUEDAN "&(S{num_fila}-TODAY())&" · REINCORPORA EL "&TEXT(S{num_fila}+1,"yyyy-mm-dd")))))))'
    )
    return f_tot, f_rest, f_alerta

def clave_orden_rango_posic(fila):
    rango_txt = re.sub(r"\s+", " ", str(fila[2]).strip().upper())
    peso_rango = JERARQUIA_RANGOS.get(rango_txt, 99)
    posic_txt = str(fila[3]).strip()
    try:
        peso_posic = int(float(posic_txt)) if posic_txt else 999999999
    except ValueError:
        peso_posic = 999999999
    return (peso_rango, peso_posic, str(fila[6]).strip().upper(), str(fila[5]).strip().upper())

def siguiente_correlativo_id(valores_hoja, prefijo_anio):
    max_num = 0
    patron = re.compile(rf"^{re.escape(prefijo_anio)}-(\d+)$")
    for fila in valores_hoja[1:]:
        if fila:
            m = patron.match(str(fila[0]).strip().upper())
            if m:
                max_num = max(max_num, int(m.group(1)))
    return max_num + 1

@st.cache_resource
def conectar_google_sheets():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    return gspread.authorize(creds)
    
@st.cache_resource(ttl=300)
def obtener_libro_sheets():
    return conectar_google_sheets().open_by_key(ID_HOJA)

_HEADERS_VERIFICADOS = set()

def obtener_o_crear_worksheet(nombre_pestana, columnas_hdr=None):
    if columnas_hdr is None:
        columnas_hdr = {
            PESTANA_NOVEDADES: COLUMNAS_NOVEDADES,
            PESTANA_PARTE_DIARIO: COLUMNAS_PARTE_DIARIO,
            PESTANA_CHAT: COLUMNAS_CHAT,
            PESTANA_SANCIONES: COLUMNAS_SANCIONES,
        }.get(nombre_pestana, COLUMNAS_OFICIALES)
    libro = obtener_libro_sheets()
    try:
        ws = libro.worksheet(nombre_pestana)
    except gspread.WorksheetNotFound:
        ws = libro.add_worksheet(title=nombre_pestana, rows=1000, cols=len(columnas_hdr))
        ws.append_row(columnas_hdr, value_input_option="USER_ENTERED")
        _HEADERS_VERIFICADOS.add(nombre_pestana)
        return ws
    if nombre_pestana not in _HEADERS_VERIFICADOS:
        if not ws.row_values(1):
            ws.append_row(columnas_hdr, value_input_option="USER_ENTERED")
        _HEADERS_VERIFICADOS.add(nombre_pestana)
    return ws
    
def _buscar_fila_sheet_por_identidad(todos, cedula, posic, fallback_idx):
    ced_u, pos_u = limpiar_valor(cedula), limpiar_valor(posic)
    if ced_u or pos_u:
        for r_idx in range(1, len(todos)):
            fila_r = todos[r_idx]
            ced_r = limpiar_valor(fila_r[7]) if len(fila_r) > 7 else ""
            pos_r = limpiar_valor(fila_r[3]) if len(fila_r) > 3 else ""
            if ced_u and pos_u and ced_r == ced_u and pos_r == pos_u:
                return r_idx + 1
        for r_idx in range(1, len(todos)):
            fila_r = todos[r_idx]
            ced_r = limpiar_valor(fila_r[7]) if len(fila_r) > 7 else ""
            pos_r = limpiar_valor(fila_r[3]) if len(fila_r) > 3 else ""
            if (ced_u and ced_r == ced_u) or (pos_u and pos_r == pos_u):
                return r_idx + 1
    fila_sheet = fallback_idx + 2
    if fila_sheet < 2 or fila_sheet > len(todos):
        raise IndexError("No se encontró la fila seleccionada en Google Sheets.")
    return fila_sheet

def ordenar_pestana_por_rango(nombre_pestana):
    if nombre_pestana not in PESTANAS_ORDENADAS_RANGO:
        return

    ws = obtener_o_crear_worksheet(nombre_pestana, COLUMNAS_OFICIALES)
    todos = ws.get_all_values()
    if len(todos) <= 2:
        return

    num_cols = len(COLUMNAS_OFICIALES)
    encabezado = todos[0][:num_cols] + COLUMNAS_OFICIALES[len(todos[0]):]
    filas = [
        f[:num_cols] + [""] * max(0, num_cols - len(f))
        for f in todos[1:]
        if any(str(celda).strip() != "" for celda in f)
    ]

    filas_ordenadas = sorted(filas, key=clave_orden_rango_posic)

    for idx, fila in enumerate(filas_ordenadas, start=2):
        f_edad, f_serv, f_hijos = formulas_fila_personal(idx)
        fila[9] = f_edad
        fila[16] = f_serv
        fila[52] = f_hijos

    matriz_final = [encabezado] + filas_ordenadas
    ws.clear()
    ws.update(range_name=f"A1:BH{len(matriz_final)}", values=matriz_final, value_input_option="USER_ENTERED")

def guardar_cambios_lote_personal(nombre_pestana, df_original_base, df_editado_completo, usuario_actual, timestamp_str):
    ws = obtener_o_crear_worksheet(nombre_pestana, COLUMNAS_OFICIALES)
    todos = ws.get_all_values()
    encabezado = todos[0][:len(COLUMNAS_OFICIALES)] if todos else COLUMNAS_OFICIALES
    encabezado = encabezado + COLUMNAS_OFICIALES[len(encabezado):]
    usuario_limpio = limpiar_valor(usuario_actual) or "ADMINISTRADOR"
    orig_map = {}
    if df_original_base is not None and not df_original_base.empty:
        for idx_o, r_o in df_original_base.iterrows():
            orig_map[idx_o] = [
                limpiar_valor(r_o.get(col, "")) if col not in ("TIMESTAMP", "USUARIO_REGISTRO") else str(r_o.get(col, "")).strip()
                for col in COLUMNAS_OFICIALES
            ]
    filas_salida = []
    for idx_ed, row_ed in df_editado_completo.iterrows():
        fila_60 = [
            limpiar_valor(row_ed.get(col, "")) if col not in ("TIMESTAMP", "USUARIO_REGISTRO") else str(row_ed.get(col, "")).strip()
            for col in COLUMNAS_OFICIALES
        ]
        if not any(str(c).strip() != "" for c in fila_60):
            continue
        prev_60 = orig_map.get(idx_ed)
        if prev_60 is not None and [x for i, x in enumerate(fila_60) if i not in (0, 1)] == [x for i, x in enumerate(prev_60) if i not in (0, 1)]:
            fila_60[0], fila_60[1] = prev_60[0], prev_60[1]
        else:
            fila_60[0] = timestamp_str
            fila_60[1] = f"{usuario_limpio} (OP. EXCEL {timestamp_str})"
        filas_salida.append(fila_60)
    if nombre_pestana in PESTANAS_ORDENADAS_RANGO:
        filas_salida = sorted(filas_salida, key=clave_orden_rango_posic)
    for idx_f, fila_f in enumerate(filas_salida, start=2):
        fila_f[9], fila_f[16], fila_f[52] = formulas_fila_personal(idx_f)
    matriz_final = [encabezado] + filas_salida
    ws.clear()
    ws.update(range_name=f"A1:BH{len(matriz_final)}", values=matriz_final, value_input_option="USER_ENTERED")
    leer_pestana_df.clear()

def actualizar_fila_personal(nombre_pestana, indice_df, datos_actualizados, usuario_actual, timestamp_str):
    ws = obtener_o_crear_worksheet(nombre_pestana, COLUMNAS_OFICIALES)
    todos = ws.get_all_values()
    fila_sheet = indice_df + 2
    if fila_sheet < 2 or fila_sheet > len(todos):
        raise IndexError("No se encontró la fila seleccionada en Google Sheets.")

    num_cols = len(COLUMNAS_OFICIALES)
    fila_actual = todos[fila_sheet - 1]
    fila_actual = fila_actual[:num_cols] + [""] * max(0, num_cols - len(fila_actual))

    for idx_c, col_name in enumerate(COLUMNAS_OFICIALES):
        if col_name in datos_actualizados:
            fila_actual[idx_c] = datos_actualizados[col_name]

    fila_actual[0] = timestamp_str
    fila_actual[1] = f"{limpiar_valor(usuario_actual)} (EDITADO {timestamp_str})"

    f_edad, f_serv, f_hijos = formulas_fila_personal(fila_sheet)
    fila_actual[9] = f_edad
    fila_actual[16] = f_serv
    fila_actual[52] = f_hijos

    ws.update(range_name=f"A{fila_sheet}:BH{fila_sheet}", values=[fila_actual], value_input_option="USER_ENTERED")

    if nombre_pestana in PESTANAS_ORDENADAS_RANGO:
        ordenar_pestana_por_rango(nombre_pestana)

    leer_pestana_df.clear()

def actualizar_estado_novedad(id_nov, nuevo_estado, nueva_f_fin_str, obs_extra, usuario_actual, timestamp_str):
    ws = obtener_o_crear_worksheet(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
    todos = ws.get_all_values()
    fila_sheet = next(
        (i + 1 for i in range(1, len(todos)) if todos[i] and str(todos[i][0]).strip().upper() == str(id_nov).strip().upper()),
        None,
    )
    if fila_sheet is None:
        raise ValueError(f"No se encontró el expediente {id_nov}.")
    num_cols = len(COLUMNAS_NOVEDADES)
    fila_act = todos[fila_sheet - 1][:num_cols] + [""] * max(0, num_cols - len(todos[fila_sheet - 1]))
    fila_act[1] = timestamp_str
    fila_act[2] = f"{limpiar_valor(usuario_actual)} (ACT. {timestamp_str})"
    if nueva_f_fin_str:
        fila_act[18] = nueva_f_fin_str
    fila_act[21] = limpiar_valor(nuevo_estado)
    fila_act[19], fila_act[20], fila_act[22] = formulas_fila_novedad(fila_sheet)
    if limpiar_valor(obs_extra):
        prev_o = str(fila_act[26]).strip()
        fila_act[26] = f"{prev_o} | {limpiar_valor(obs_extra)}" if prev_o else limpiar_valor(obs_extra)
    ws.update(range_name=f"A{fila_sheet}:AA{fila_sheet}", values=[fila_act], value_input_option="USER_ENTERED")
    leer_pestana_df.clear()
    return fila_act

def sincronizar_novedad_en_parte_diario(cedula, posic, fecha_inicio, fecha_fin, tipo_nov, subtipo_nov, doc_respaldo, id_nov, estado_tramite):
    est_norm = limpiar_valor(estado_tramite)
    f_ini, f_fin = parsear_fecha_simple(fecha_inicio), parsear_fecha_simple(fecha_fin)
    if not f_ini or not f_fin:
        return 0
    ws = obtener_o_crear_worksheet(PESTANA_PARTE_DIARIO, COLUMNAS_PARTE_DIARIO)
    valores = ws.get_all_values()
    if len(valores) <= 20:
        return 0
    ced_u, pos_u = _norm_id_cruce(cedula), _norm_id_cruce(posic)
    tipo_n, subtipo_n = limpiar_valor(tipo_nov), limpiar_valor(subtipo_nov)
    tag_nov = f"CRUZADO AUTOMÁTICAMENTE CON {limpiar_valor(id_nov)}"
    actualizadas = 0
    if est_norm in ("VIGENTE", "PRORROGADO"):
        if tipo_n == "VACACIONES":
            motivo_res = (
                "VAC. PENDIENTES"
                if "PENDIENTE" in subtipo_n
                else (
                    "VAC. X PRESCRI. MÉDICA"
                    if ("PRESCRI" in subtipo_n or "MEDICA" in subtipo_n or "MÉDICA" in subtipo_n)
                    else "VAC. NORMALES"
                )
            )
        elif tipo_n in ("ATENCIÓN MÉDICA", "ATENCION MEDICA", "ATM"):
            motivo_res = "ATM"
        elif tipo_n in ("FALTO SIN MOTIVO", "FSM"):
            motivo_res = "FSM"
        else:
            motivo_res = {"INCAPACIDAD": "INCAPACITADO", "PERMISO": "PERMISO", "LICENCIA": "LICENCIA"}.get(tipo_n, tipo_n or "PERMISO")
        cruce_txt = f"{tipo_n} VIGENTE ({subtipo_n})".strip()
        for r_idx in range(20, len(valores)):
            fila_v = valores[r_idx]
            if len(fila_v) < 18:
                continue
            f_part = parsear_fecha_simple(fila_v[1])
            if not f_part or not (f_ini <= f_part <= f_fin):
                continue
            pos_p = _norm_id_cruce(fila_v[10]) if len(fila_v) > 10 else ""
            ced_p = _norm_id_cruce(fila_v[13]) if len(fila_v) > 13 else ""
            if not ((ced_u and ced_p and ced_u == ced_p) or (pos_u and pos_p and pos_u == pos_p)):
                continue
            fila_21 = fila_v[:21] + [""] * max(0, 21 - len(fila_v))
            fila_21[16], fila_21[17], fila_21[18] = "FALTO", motivo_res, cruce_txt
            if limpiar_valor(doc_respaldo):
                fila_21[19] = limpiar_valor(doc_respaldo)
            obs_prev = str(fila_21[20]).strip()
            if tag_nov.upper() not in obs_prev.upper():
                fila_21[20] = f"{obs_prev} | {tag_nov}" if obs_prev else tag_nov
            ws.update(range_name=f"A{r_idx + 1}:U{r_idx + 1}", values=[fila_21], value_input_option="USER_ENTERED")
            actualizadas += 1
    elif est_norm in ("FINALIZADO", "ANULADO"):
        for r_idx in range(20, len(valores)):
            fila_v = valores[r_idx]
            if len(fila_v) < 18:
                continue
            f_part = parsear_fecha_simple(fila_v[1])
            if not f_part or not (f_ini <= f_part <= f_fin):
                continue
            pos_p = _norm_id_cruce(fila_v[10]) if len(fila_v) > 10 else ""
            ced_p = _norm_id_cruce(fila_v[13]) if len(fila_v) > 13 else ""
            if not ((ced_u and ced_p and ced_u == ced_p) or (pos_u and pos_p and pos_u == pos_p)):
                continue
            obs_prev = str(fila_v[20]).strip() if len(fila_v) > 20 else ""
            if "CRUZADO AUTOMÁTICAMENTE" in obs_prev.upper() or "NOV-" in obs_prev.upper():
                fila_21 = fila_v[:21] + [""] * max(0, 21 - len(fila_v))
                fila_21[16], fila_21[17], fila_21[18] = "PRESENTE", "N/A", ""
                fila_21[20] = " | ".join(
                    [p.strip() for p in obs_prev.split("|") if "CRUZADO AUTOMÁTICAMENTE" not in p.upper() and "NOV-" not in p.upper()]
                )
                ws.update(range_name=f"A{r_idx + 1}:U{r_idx + 1}", values=[fila_21], value_input_option="USER_ENTERED")
                actualizadas += 1
    if actualizadas > 0:
        leer_parte_diario_df.clear()
        leer_pestana_df.clear()
        st.cache_data.clear()
    return actualizadas

def obtener_centro_restringido_sesion():
    rol = str(st.session_state.get("rol_usuario", "INVITADO")).strip().upper()
    if rol == "ADMINISTRADOR":
        return None
    usr = str(st.session_state.get("usuario_actual", "")).strip().upper()
    cen = CENTRO_POR_USUARIO.get(usr)
    if not cen:
        return None
    return DASH_MAPA_CENTROS.get(_dash_norm_txt(cen), _dash_norm_txt(cen).replace("/", ""))

def filtrar_df_por_centro_sesion(df, col_centro="ASIGNADO_CENTRO", es_jpt=False):
    centro_fijo = obtener_centro_restringido_sesion()
    if not centro_fijo or df is None or df.empty:
        return df
    if es_jpt:
        centros_s = df.apply(_resolver_centro_dashboard, axis=1)
        return df[centros_s == centro_fijo].copy()
    if col_centro in df.columns:
        centros_s = df[col_centro].apply(
            lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
        )
        return df[centros_s == centro_fijo].copy()
    return df

@st.cache_data(ttl=60)
def _leer_parte_diario_df_raw():
    try:
        ws = obtener_o_crear_worksheet(PESTANA_PARTE_DIARIO, COLUMNAS_PARTE_DIARIO)
        valores = ws.get_all_values()
        if not valores or len(valores) < 20:
            return pd.DataFrame(columns=COLUMNAS_PARTE_DIARIO)

        encabezados = [str(h).strip() for h in valores[19][:len(COLUMNAS_PARTE_DIARIO)]]
        if encabezados != COLUMNAS_PARTE_DIARIO:
            encabezados = COLUMNAS_PARTE_DIARIO

        filas_raw = valores[20:]
        num_cols = len(COLUMNAS_PARTE_DIARIO)
        filas_limpias = []
        for idx_offset, f in enumerate(filas_raw):
            f_norm = f[:num_cols] + [""] * max(0, num_cols - len(f))
            if any(str(c).strip() != "" for c in f_norm):
                filas_limpias.append((21 + idx_offset, f_norm))

        if not filas_limpias:
            return pd.DataFrame(columns=COLUMNAS_PARTE_DIARIO)

        df = pd.DataFrame([x[1] for x in filas_limpias], columns=COLUMNAS_PARTE_DIARIO)
        df["_ROW_SHEET"] = [x[0] for x in filas_limpias]
        return df
    except Exception as e:
        st.error(f"❌ Error al leer `{PESTANA_PARTE_DIARIO}`: {e}")
        return pd.DataFrame(columns=COLUMNAS_PARTE_DIARIO)

def leer_parte_diario_df():
    df = _leer_parte_diario_df_raw()
    return filtrar_df_por_centro_sesion(df, col_centro="CENTRO")

leer_parte_diario_df.clear = _leer_parte_diario_df_raw.clear


def guardar_lote_parte_diario(filas_nuevas):
    if not filas_nuevas:
        return 0, 0

    ws = obtener_o_crear_worksheet(PESTANA_PARTE_DIARIO, COLUMNAS_PARTE_DIARIO)
    valores = ws.get_all_values()

    claves_existentes = set()
    ultima_fila_ocupada = 20
    for r_idx in range(20, len(valores)):
        fila_v = valores[r_idx]
        if any(str(c).strip() != "" for c in fila_v[:21]):
            ultima_fila_ocupada = r_idx + 1
            f_part = str(fila_v[1]).strip() if len(fila_v) > 1 else ""
            cen_p = str(fila_v[4]).strip().upper() if len(fila_v) > 4 else ""
            tur_p = str(fila_v[5]).strip().upper() if len(fila_v) > 5 else ""
            pos_p = str(fila_v[10]).strip().upper() if len(fila_v) > 10 else ""
            ced_p = str(fila_v[13]).strip().upper() if len(fila_v) > 13 else ""
            claves_existentes.add((f_part, cen_p, tur_p, ced_p or pos_p))

    filas_a_insertar = []
    omitidas = 0
    for f_n in filas_nuevas:
        clave = (
            str(f_n[1]).strip(),
            str(f_n[4]).strip().upper(),
            str(f_n[5]).strip().upper(),
            (str(f_n[13]).strip().upper() or str(f_n[10]).strip().upper()),
        )
        if clave in claves_existentes:
            omitidas += 1
            continue
        claves_existentes.add(clave)
        filas_a_insertar.append(f_n)

    if filas_a_insertar:
        fila_inicio = ultima_fila_ocupada + 1
        fila_fin = fila_inicio + len(filas_a_insertar) - 1
        if fila_fin > ws.row_count:
            ws.add_rows(fila_fin - ws.row_count + 200)
        ws.update(
            range_name=f"A{fila_inicio}:U{fila_fin}",
            values=filas_a_insertar,
            value_input_option="USER_ENTERED",
        )
        ws.update(range_name="A5", values=[[str(filas_a_insertar[0][1])]], value_input_option="USER_ENTERED")

    leer_parte_diario_df.clear()
    return len(filas_a_insertar), omitidas

def actualizar_fila_parte_diario(row_sheet, fila_21):
    ws = obtener_o_crear_worksheet(PESTANA_PARTE_DIARIO, COLUMNAS_PARTE_DIARIO)
    ws.update(range_name=f"A{row_sheet}:U{row_sheet}", values=[fila_21], value_input_option="USER_ENTERED")
    leer_parte_diario_df.clear()

@st.cache_data(ttl=10)
def leer_chat_df():
    try:
        ws = obtener_o_crear_worksheet(PESTANA_CHAT, COLUMNAS_CHAT)
        valores = ws.get_all_values()
        if not valores or len(valores) <= 1:
            return pd.DataFrame(columns=COLUMNAS_CHAT)
        num_cols = len(COLUMNAS_CHAT)
        filas_norm = [
            f[:num_cols] + [""] * max(0, num_cols - len(f))
            for f in valores[1:]
            if any(str(c).strip() != "" for c in f[:num_cols])
        ]
        if not filas_norm:
            return pd.DataFrame(columns=COLUMNAS_CHAT)
        return pd.DataFrame(filas_norm, columns=COLUMNAS_CHAT)
    except Exception:
        return pd.DataFrame(columns=COLUMNAS_CHAT)

def actualizar_fila_sancion(indice_df, nuevo_estado, nuevo_enlace, nota_extra, usuario_actual, timestamp_str):
    ws = obtener_o_crear_worksheet(PESTANA_SANCIONES, COLUMNAS_SANCIONES)
    todos = ws.get_all_values()
    fila_sheet = indice_df + 2
    if fila_sheet < 2 or fila_sheet > len(todos):
        raise IndexError("No se encontró la fila seleccionada en Sanciones_y_Expediente.")

    num_cols = len(COLUMNAS_SANCIONES)
    fila_act = todos[fila_sheet - 1][:num_cols] + [""] * max(0, num_cols - len(todos[fila_sheet - 1]))
    fila_act[1] = timestamp_str
    fila_act[2] = f"{limpiar_valor(usuario_actual)} (ACT. {timestamp_str})"
    fila_act[21] = limpiar_valor(nuevo_estado)
    if str(nuevo_enlace).strip():
        fila_act[23] = str(nuevo_enlace).strip()
    if limpiar_valor(nota_extra):
        prev_res = str(fila_act[22]).strip()
        fila_act[22] = f"{prev_res} | {limpiar_valor(nota_extra)}" if prev_res else limpiar_valor(nota_extra)

    ws.update(range_name=f"A{fila_sheet}:X{fila_sheet}", values=[fila_act], value_input_option="USER_ENTERED")
    leer_pestana_df.clear()

def subir_respaldo_expediente_drive(archivo_subido, nombre_archivo, carpeta_destino="Expedientes_CON_RRHH"):
    import json as _json
    from google.auth.transport.requests import AuthorizedSession

    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive",
    ]
    creds = Credentials.from_service_account_info(
        dict(st.secrets["gcp_service_account"]), scopes=scopes
    )
    sesion = AuthorizedSession(creds)

    folder_id = st.secrets.get("drive_folder_expedientes", "").strip()
    if not folder_id:
        q = f"name='{carpeta_destino}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        resp_q = sesion.get(
            "https://www.googleapis.com/drive/v3/files",
            params={"q": q, "fields": "files(id,name)", "supportsAllDrives": True, "includeItemsFromAllDrives": True},
        )
        if resp_q.ok and resp_q.json().get("files"):
            folder_id = resp_q.json()["files"][0]["id"]

    if not folder_id:
        raise RuntimeError(
            f"No se encontró la carpeta compartida '{carpeta_destino}' en Drive. "
            "Compártela con tu cuenta de servicio o pega el enlace manualmente."
        )

    meta = {"name": nombre_archivo, "parents": [folder_id]}
    boundary = "===CON_C5_BOUNDARY==="
    mime_arch = archivo_subido.type or "application/pdf"
    cuerpo = (
        f"--{boundary}\r\n"
        f"Content-Type: application/json; charset=UTF-8\r\n\r\n"
        f"{_json.dumps(meta)}\r\n"
        f"--{boundary}\r\n"
        f"Content-Type: {mime_arch}\r\n\r\n"
    ).encode("utf-8") + archivo_subido.getvalue() + f"\r\n--{boundary}--".encode("utf-8")

    resp_up = sesion.post(
        "https://www.googleapis.com/upload/drive/v3/files",
        params={"uploadType": "multipart", "supportsAllDrives": True, "fields": "id,webViewLink"},
        headers={"Content-Type": f"multipart/related; boundary={boundary}"},
        data=cuerpo,
    )
    if not resp_up.ok:
        raise RuntimeError(f"Drive rechazó la subida ({resp_up.status_code}): {resp_up.text[:160]}")
    return resp_up.json().get("webViewLink", "")


SECCIONES_HOJA_MECANIZADA = [
    ("1. IDENTIFICACIÓN PERSONAL Y DATOS DE SERVICIO", [
        ("Rango", "RANGO"), ("Posición", "POSIC"), ("N.° Placa Metálica", "PLACA_METALICA"),
        ("Nombre", "NOMBRE"), ("Apellido", "APELLIDO"), ("Cédula", "CEDULA"),
        ("Fecha de Nacimiento", "FECHA_NACIMIENTO"), ("Edad", "EDAD"), ("Género", "GENERO"),
        ("Teléfono Personal", "TELEFONO_PERSONAL"), ("Estamento", "ESTAMENTO"),
        ("N.° Promoción", "NUM_PROMOCION"), ("Descripción Promoción", "DESCRIPCION_PROMOCION"),
        ("Fecha de Ingreso", "FECHA_INGRESO"), ("Años de Servicio", "ANOS_SERVICIOS"),
    ]),
    ("2. ASIGNACIÓN OPERATIVA Y FUNCIONES GENERALES", [
        ("Res. / OGD Asignación", "RES_OGD_ASIG"), ("Asig. / Traslado", "ASIG_TRASLADO"),
        ("Dirección / Dependencia", "DIREC_DEPEN"), ("Centro Asignado", "ASIGNADO_CENTRO"),
        ("Ubicación del Centro", "U_CENTRO_ASIGNADO"), ("Departamento", "DEPARTAMENTO"),
        ("Turno", "TURNO"), ("Grupo", "GRUPO"),
        ("Función", "FUNCION"), ("Estado / Status", "ESTADO_STATUS"),
    ]),
    ("3. OPERATIVIDAD, SALUD Y CONDICIÓN MÉDICA", [
        ("Estatus Operativo", "OPERAT_NO_OPERAT"), ("Permanente / Temporal", "PERM_TEMP"),
        ("Condición", "CONDICION"), ("Apto / No Apto", "APTO_NO_APTO"),
        ("Nivel de Salud", "NIVEL_SALUD"), ("Cert. Buena Salud", "CERT_BUENA_SALUD"),
        ("Fecha Diagnóstico", "FECHA_DIAGNOSTICO"), ("Próx. Evaluación", "F_PROX_EVALUACION"),
        ("Salud Ocupacional", "SALUD_OCUPACIONAL"), ("Pensionado", "PENSIONADO"),
        ("Observación Médica / General", "OBSERVACION"),
    ]),
    ("4. RESIDENCIA Y CONTACTO DE EMERGENCIA", [
        ("Provincia", "PROVINCIA"), ("Distrito", "DISTRITO"),
        ("Corregimiento", "CORREGIMIENTO"), ("Lugar / Dirección", "LUGAR"),
        ("Tipo de Sangre", "TIPO_SANGRE"), ("Contacto Emergencia", "NOMBRE_EMERGENCIA"),
        ("Parentesco", "PARENTESCO"), ("Tel. Emergencia", "TELEFONO_EMERGENCIA"),
    ]),
    ("5. ESTADO CIVIL, FAMILIA Y FORMACIÓN ACADÉMICA", [
        ("Estado Civil", "ESTADO_CIVIL"), ("Donante de Sangre", "DONANTE_SANGRE"),
        ("Secundaria", "SECUNDARIA"), ("Universidad / Técnico", "UNIVERSIDAD"),
        ("Hijos (M)", "HIJOS_M"), ("Hijas (F)", "HIJAS_F"), ("Total Hijos", "TOTAL_HIJOS"),
    ]),
    ("6. TALLAS DE UNIFORME Y EQUIPAMIENTO", [
        ("Talla Camisa", "TALLA_CAMISA"), ("Talla Pantalón", "TALLA_PANTALON"),
        ("Talla Suéter", "TALLA_SUETER"), ("Talla Botas", "TALLA_BOTAS"),
        ("Talla Zapatos", "TALLA_ZAPATOS"), ("Talla Quépi", "TALLA_QUEPI"),
        ("Talla Correa", "TALLA_CORREA"),
    ]),
    ("7. AUDITORÍA DEL REGISTRO EN BASE DE DATOS", [
        ("Última Actualización", "TIMESTAMP"), ("Usuario Registro / Edición", "USUARIO_REGISTRO"),
    ]),
]

def generar_html_hoja_mecanizada(unidad_dict, origen_hoja, df_nov_u, df_san_u, usuario_emite, timestamp_str, foto_b64="", foto_mime="image/png"):
    def _v(k):
        val = str(unidad_dict.get(k, "")).strip()
        return html.escape(val) if val else "—"

    foto_html = (
        f"<img src='data:{foto_mime};base64,{foto_b64}' style='width:95px;height:115px;object-fit:cover;border:2px solid #0f2744;border-radius:4px;'/>"
        if foto_b64
        else "<div style='width:95px;height:115px;border:1.5px dashed #52647a;display:flex;align-items:center;justify-content:center;font-size:10px;color:#52647a;text-align:center;border-radius:4px;'>FOTO<br>CARNET</div>"
    )

    bloques_sec = []
    for titulo_sec, campos in SECCIONES_HOJA_MECANIZADA:
        celdas = []
        for i in range(0, len(campos), 3):
            grupo = campos[i:i + 3]
            tds = []
            for lbl, col_k in grupo:
                colspan = f" colspan='{4 - len(grupo)}'" if (i + 3 >= len(campos) and len(grupo) < 3 and lbl == grupo[-1][0]) else ""
                tds.append(
                    f"<td{colspan} style='border:1px solid #c8d4e3;padding:5px 7px;vertical-align:top;width:33.3%;'>"
                    f"<div style='font-size:9px;font-weight:bold;color:#1c3f6e;text-transform:uppercase;'>{html.escape(lbl)}</div>"
                    f"<div style='font-size:11px;color:#111827;margin-top:2px;word-break:break-word;'>{_v(col_k)}</div>"
                    f"</td>"
                )
            celdas.append(f"<tr>{''.join(tds)}</tr>")
        bloques_sec.append(
            f"<div class='sec-title'>{html.escape(titulo_sec)}</div>"
            f"<table class='grid-tbl'>{''.join(celdas)}</table>"
        )

    if df_nov_u is not None and not df_nov_u.empty:
        filas_n = []
        for _, rn in df_nov_u.iterrows():
            filas_n.append(
                "<tr>"
                f"<td>{html.escape(str(rn.get('ID_NOVEDAD', '')))}</td>"
                f"<td>{html.escape(str(rn.get('TIPO_NOVEDAD', '')))}</td>"
                f"<td>{html.escape(str(rn.get('SUBTIPO_MOTIVO', '')))}</td>"
                f"<td>{html.escape(str(rn.get('FECHA_INICIO', '')))}</td>"
                f"<td>{html.escape(str(rn.get('FECHA_FIN', '')))}</td>"
                f"<td>{html.escape(str(rn.get('DIAS_TOTALES', '')))}</td>"
                f"<td>{html.escape(str(rn.get('ESTADO_TRAMITE', '')))}</td>"
                f"<td>{html.escape(str(rn.get('NUM_DOCUMENTO_RESPALDO', '')))}</td>"
                "</tr>"
            )
        tabla_nov_html = (
            "<table class='hist-tbl'><thead><tr>"
            "<th>ID</th><th>Tipo</th><th>Subtipo / Motivo</th><th>Inicio</th>"
            "<th>Fin</th><th>Días</th><th>Estado</th><th>Respaldo</th>"
            f"</tr></thead><tbody>{''.join(filas_n)}</tbody></table>"
        )
    else:
        tabla_nov_html = "<div class='empty-box'>Sin permisos, incapacidades, licencias ni vacaciones registradas en sistema.</div>"

    if df_san_u is not None and not df_san_u.empty:
        filas_s = []
        for _, rs in df_san_u.iterrows():
            filas_s.append(
                "<tr>"
                f"<td>{html.escape(str(rs.get('ID_EXPEDIENTE', '')))}</td>"
                f"<td>{html.escape(str(rs.get('CATEGORIA_DOC', '')))}</td>"
                f"<td>{html.escape(str(rs.get('GRAVEDAD', '')))}</td>"
                f"<td>{html.escape(str(rs.get('DIAS_SANCION_ARRESTO', '0')))}</td>"
                f"<td>{html.escape(str(rs.get('FECHA_HECHO_EMISION', '')))}</td>"
                f"<td>{html.escape(str(rs.get('NUM_RESOLUCION_EXP', '')))}</td>"
                f"<td>{html.escape(str(rs.get('ESTADO_EXPEDIENTE', '')))}</td>"
                f"<td>{html.escape(str(rs.get('RESUMEN_MOTIVO_ARTICULO', '')))}</td>"
                "</tr>"
            )
        tabla_san_html = (
            "<table class='hist-tbl'><thead><tr>"
            "<th>ID</th><th>Categoría</th><th>Gravedad</th><th>Días</th>"
            "<th>Fecha</th><th>Resolución / Doc.</th><th>Estado</th><th>Resumen / Artículo</th>"
            f"</tr></thead><tbody>{''.join(filas_s)}</tbody></table>"
        )
    else:
        tabla_san_html = "<div class='empty-box'>Sin sanciones, arrestos ni documentos disciplinarios registrados en sistema.</div>"

    nombre_comp = f"{_v('RANGO')} {_v('NOMBRE')} {_v('APELLIDO')}"
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<title>Hoja Mecanizada - {_v('POSIC')} {_v('NOMBRE')} {_v('APELLIDO')}</title>
<style>
  @page {{ size: letter portrait; margin: 10mm; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{ font-family: Arial, Helvetica, sans-serif; background: #eef2f7; margin: 0; padding: 14px; color: #111827; }}
  .toolbar {{ max-width: 820px; margin: 0 auto 12px auto; text-align: right; }}
  .btn-print {{ background: #0f2744; color: #ffffff; border: 2px solid #00d4ff; padding: 9px 18px; font-size: 13px; font-weight: bold; border-radius: 6px; cursor: pointer; }}
  .btn-print:hover {{ background: #1c3f6e; }}
  .sheet {{ max-width: 820px; margin: 0 auto; background: #ffffff; padding: 20px 24px; border: 1px solid #cbd5e1; box-shadow: 0 4px 18px rgba(0,0,0,0.12); }}
  .hdr {{ display: flex; justify-content: space-between; align-items: center; border-bottom: 3px solid #0f2744; padding-bottom: 10px; margin-bottom: 12px; gap: 14px; }}
  .hdr-txt {{ flex: 1; }}
  .inst {{ font-size: 11px; font-weight: bold; color: #1c3f6e; letter-spacing: 0.8px; }}
  .title {{ font-size: 17px; font-weight: bold; color: #0f2744; margin: 3px 0; }}
  .sub {{ font-size: 11px; color: #334155; }}
  .badge-bar {{ background: #eef4fa; border-left: 4px solid #0f2744; padding: 7px 10px; margin-bottom: 12px; font-size: 11px; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 8px; }}
  .sec-title {{ background: #0f2744; color: #ffffff; font-size: 11px; font-weight: bold; padding: 5px 9px; margin-top: 10px; letter-spacing: 0.4px; }}
  .grid-tbl {{ width: 100%; border-collapse: collapse; margin-bottom: 4px; }}
  .hist-tbl {{ width: 100%; border-collapse: collapse; font-size: 10px; margin-bottom: 6px; }}
  .hist-tbl th {{ background: #1c3f6e; color: #ffffff; padding: 5px; border: 1px solid #cbd5e1; text-align: left; }}
  .hist-tbl td {{ padding: 5px; border: 1px solid #cbd5e1; vertical-align: top; }}
  .hist-tbl tr:nth-child(even) {{ background: #f8fafc; }}
  .empty-box {{ border: 1px solid #cbd5e1; padding: 8px 10px; font-size: 10.5px; color: #475569; font-style: italic; background: #f8fafc; }}
  .firmas {{ display: flex; justify-content: space-between; margin-top: 28px; gap: 18px; page-break-inside: avoid; }}
  .firma-box {{ flex: 1; text-align: center; font-size: 10px; color: #1e293b; }}
  .firma-line {{ border-top: 1px solid #0f2744; margin-top: 34px; padding-top: 4px; font-weight: bold; }}
  .foot {{ margin-top: 14px; font-size: 9px; color: #64748b; text-align: center; border-top: 1px solid #e2e8f0; padding-top: 6px; }}
  @media print {{
    body {{ background: #ffffff; padding: 0; }}
    .toolbar {{ display: none !important; }}
    .sheet {{ box-shadow: none; border: none; max-width: 100%; padding: 0; }}
  }}
</style>
</head>
<body>
  <div class="toolbar">
    <button class="btn-print" onclick="window.print()">🖨️ Imprimir / Guardar en PDF</button>
  </div>
  <div class="sheet">
    <div class="hdr">
      <div class="hdr-txt">
        <div class="inst">REPÚBLICA DE PANAMÁ · MINISTERIO DE SEGURIDAD PÚBLICA</div>
        <div class="inst">CENTRO DE OPERACIÓN NACIONAL (CON-C5) · RECURSOS HUMANOS</div>
        <div class="title">HOJA MECANIZADA INTEGRAL DE PERSONAL</div>
        <div class="sub"><strong>Unidad:</strong> {nombre_comp} &nbsp;|&nbsp; <strong>Posición:</strong> {_v('POSIC')} &nbsp;|&nbsp; <strong>Cédula:</strong> {_v('CEDULA')}</div>
      </div>
      <div>{foto_html}</div>
    </div>

    <div class="badge-bar">
      <span><strong>Origen BD:</strong> {html.escape(str(origen_hoja))}</span>
      <span><strong>Estamento:</strong> {_v('ESTAMENTO')}</span>
      <span><strong>Centro:</strong> {_v('ASIGNADO_CENTRO')}</span>
      <span><strong>Estado:</strong> {_v('ESTADO_STATUS')}</span>
      <span><strong>Operatividad:</strong> {_v('OPERAT_NO_OPERAT')}</span>
    </div>

    {''.join(bloques_sec)}

    <div class="sec-title">8. HISTORIAL DE PERMISOS, INCAPACIDADES, LICENCIAS Y VACACIONES</div>
    {tabla_nov_html}

    <div class="sec-title">9. CUADRO DISCIPLINARIO, SANCIONES Y EXPEDIENTE DOCUMENTAL</div>
    {tabla_san_html}

    <div class="firmas">
      <div class="firma-box"><div class="firma-line">FIRMA DE LA UNIDAD</div><div>{_v('NOMBRE')} {_v('APELLIDO')} · Céd. {_v('CEDULA')}</div></div>
      <div class="firma-box"><div class="firma-line">RECURSOS HUMANOS · CON-C5</div><div>Emitido por: {html.escape(str(usuario_emite))}</div></div>
      <div class="firma-box"><div class="firma-line">DIRECCIÓN / JEFATURA CON-C5</div><div>Vo. Bo. MAYOR LORENZO BOWEN</div></div>
    </div>

    <div class="foot">Documento generado automáticamente desde el Sistema de Recursos Humanos CON-C5 · Fecha y hora de emisión (Panamá): {html.escape(str(timestamp_str))}</div>
  </div>
</body>
</html>"""

def generar_excel_hoja_mecanizada(unidad_dict, origen_hoja, df_nov_u, df_san_u, usuario_emite, timestamp_str):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Hoja_Mecanizada"

    fill_navy = PatternFill("solid", fgColor="0F2744")
    fill_sec = PatternFill("solid", fgColor="1C3F6E")
    fill_lbl = PatternFill("solid", fgColor="EEF4FA")
    thin = Side(style="thin", color="C8D4E3")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    ws.merge_cells("A1:F1")
    ws["A1"] = "MINISTERIO DE SEGURIDAD PÚBLICA · CENTRO DE OPERACIÓN NACIONAL (CON-C5) — HOJA MECANIZADA DE PERSONAL"
    ws["A1"].font = Font(name="Calibri", size=12, bold=True, color="FFFFFF")
    ws["A1"].fill = fill_navy
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 26

    ws.merge_cells("A2:F2")
    ws["A2"] = f"Origen BD: {origen_hoja} | Emitido por: {usuario_emite} | Fecha: {timestamp_str}"
    ws["A2"].font = Font(name="Calibri", size=9, italic=True, color="1C3F6E")
    ws["A2"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 18

    fila_r = 4
    for titulo_sec, campos in SECCIONES_HOJA_MECANIZADA:
        ws.merge_cells(start_row=fila_r, start_column=1, end_row=fila_r, end_column=6)
        c_tit = ws.cell(fila_r, 1, titulo_sec)
        c_tit.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        c_tit.fill = fill_sec
        c_tit.alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[fila_r].height = 21
        fila_r += 1

        for i in range(0, len(campos), 3):
            grupo = campos[i:i + 3]
            ws.row_dimensions[fila_r].height = 20
            for idx_g, (lbl, col_k) in enumerate(grupo):
                col_l = idx_g * 2 + 1
                col_v = col_l + 1
                c_l = ws.cell(fila_r, col_l, lbl)
                c_l.font = Font(name="Calibri", size=9, bold=True, color="0F2744")
                c_l.fill = fill_lbl
                c_l.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                c_l.border = bdr

                val_txt = str(unidad_dict.get(col_k, "")).strip() or "—"
                c_v = ws.cell(fila_r, col_v, val_txt)
                c_v.font = Font(name="Calibri", size=10, color="111827")
                c_v.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
                c_v.border = bdr
            fila_r += 1
        fila_r += 1

    ws.merge_cells(start_row=fila_r, start_column=1, end_row=fila_r, end_column=6)
    ws.cell(fila_r, 1, "8. HISTORIAL DE PERMISOS, INCAPACIDADES, LICENCIAS Y VACACIONES").font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    ws.cell(fila_r, 1).fill = fill_sec
    fila_r += 1
    for idx_h, h in enumerate(["ID", "TIPO", "SUBTIPO / MOTIVO", "INICIO / FIN", "DÍAS / ESTADO", "RESPALDO"], start=1):
        ch = ws.cell(fila_r, idx_h, h)
        ch.font = Font(name="Calibri", size=9, bold=True, color="0F2744")
        ch.fill = fill_lbl
        ch.border = bdr
    fila_r += 1
    if df_nov_u is not None and not df_nov_u.empty:
        for _, rn in df_nov_u.iterrows():
            vals_n = [
                str(rn.get("ID_NOVEDAD", "")),
                str(rn.get("TIPO_NOVEDAD", "")),
                str(rn.get("SUBTIPO_MOTIVO", "")),
                f"{rn.get('FECHA_INICIO', '')} a {rn.get('FECHA_FIN', '')}",
                f"{rn.get('DIAS_TOTALES', '')} día(s) · {rn.get('ESTADO_TRAMITE', '')}",
                str(rn.get("NUM_DOCUMENTO_RESPALDO", "")),
            ]
            for ci, v in enumerate(vals_n, start=1):
                c = ws.cell(fila_r, ci, v)
                c.font = Font(name="Calibri", size=9)
                c.border = bdr
            fila_r += 1
    else:
        ws.merge_cells(start_row=fila_r, start_column=1, end_row=fila_r, end_column=6)
        ws.cell(fila_r, 1, "Sin registros en Permiso,incapacidad,licencia.").font = Font(name="Calibri", size=9, italic=True)
        fila_r += 1

    fila_r += 1
    ws.merge_cells(start_row=fila_r, start_column=1, end_row=fila_r, end_column=6)
    ws.cell(fila_r, 1, "9. CUADRO DISCIPLINARIO, SANCIONES Y EXPEDIENTE DOCUMENTAL").font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    ws.cell(fila_r, 1).fill = fill_sec
    fila_r += 1
    for idx_h, h in enumerate(["ID", "CATEGORÍA", "GRAVEDAD / DÍAS", "FECHA", "RESOLUCIÓN / ESTADO", "RESUMEN / ARTÍCULO"], start=1):
        ch = ws.cell(fila_r, idx_h, h)
        ch.font = Font(name="Calibri", size=9, bold=True, color="0F2744")
        ch.fill = fill_lbl
        ch.border = bdr
    fila_r += 1
    if df_san_u is not None and not df_san_u.empty:
        for _, rs in df_san_u.iterrows():
            vals_s = [
                str(rs.get("ID_EXPEDIENTE", "")),
                str(rs.get("CATEGORIA_DOC", "")),
                f"{rs.get('GRAVEDAD', '')} · {rs.get('DIAS_SANCION_ARRESTO', '0')} día(s)",
                str(rs.get("FECHA_HECHO_EMISION", "")),
                f"{rs.get('NUM_RESOLUCION_EXP', '')} ({rs.get('ESTADO_EXPEDIENTE', '')})",
                str(rs.get("RESUMEN_MOTIVO_ARTICULO", "")),
            ]
            for ci, v in enumerate(vals_s, start=1):
                c = ws.cell(fila_r, ci, v)
                c.font = Font(name="Calibri", size=9)
                c.border = bdr
            fila_r += 1
    else:
        ws.merge_cells(start_row=fila_r, start_column=1, end_row=fila_r, end_column=6)
        ws.cell(fila_r, 1, "Sin registros en Sanciones_y_Expediente.").font = Font(name="Calibri", size=9, italic=True)

    for col_l, w in [("A", 19), ("B", 22), ("C", 19), ("D", 22), ("E", 19), ("F", 24)]:
        ws.column_dimensions[col_l].width = w
    ws.page_setup.orientation = ws.ORIENTATION_PORTRAIT
    ws.page_setup.paperSize = ws.PAPERSIZE_LETTER
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _pdf_cell_str(val):
    if val is None:
        return ""
    return str(val).strip()


def generar_pdf_parte_diario_ejecutivo(
    fecha_corte,
    filtro_txt,
    usuario_emite,
    timestamp_str,
    kpis_dict,
    df_c1_centros,
    df_c2_motivos,
    df_c3_turnos,
    df_c4_faltos,
):
    """Genera el PDF ejecutivo del Parte Diario en 1 página Carta horizontal (11x8.5 in) 100% encuadrado."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    buf = BytesIO()
    page_w, _ = landscape(letter)
    margin_x = 20
    margin_y = 18
    avail_w = page_w - 2 * margin_x

    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(letter),
        leftMargin=margin_x,
        rightMargin=margin_x,
        topMargin=margin_y,
        bottomMargin=margin_y,
    )
    styles = getSampleStyleSheet()
    st_title = ParagraphStyle(
        "TitleParte",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=12.5,
        textColor=colors.HexColor("#0E284A"),
        spaceAfter=2,
    )
    st_sub = ParagraphStyle(
        "SubParte",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.4,
        leading=9.2,
        textColor=colors.HexColor("#334155"),
        spaceAfter=5,
    )
    st_sec = ParagraphStyle(
        "SecParte",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.2,
        leading=10.0,
        textColor=colors.HexColor("#0E284A"),
        spaceBefore=3,
        spaceAfter=2,
    )
    st_cell = ParagraphStyle(
        "CellParte",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=6.2,
        leading=7.5,
        textColor=colors.HexColor("#111827"),
    )
    st_hdr = ParagraphStyle(
        "HdrParte",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=6.0,
        leading=7.2,
        textColor=colors.white,
    )

    elems = [
        Paragraph(
            "MINISTERIO DE SEGURIDAD PÚBLICA · CENTRO DE OPERACIÓN NACIONAL (CON-C5) — PARTE DIARIO EJECUTIVO",
            st_title,
        ),
        Paragraph(
            f"<b>Fecha Corte:</b> {_pdf_cell_str(fecha_corte)} &nbsp;|&nbsp; "
            f"<b>Filtro:</b> {_pdf_cell_str(filtro_txt)} &nbsp;|&nbsp; "
            f"<b>Programado:</b> {kpis_dict.get('programado', 0)} &nbsp;|&nbsp; "
            f"<b>Presentes:</b> {kpis_dict.get('presentes', 0)} &nbsp;|&nbsp; "
            f"<b>Faltos:</b> {kpis_dict.get('faltos', 0)} &nbsp;|&nbsp; "
            f"<b>Cobertura:</b> {kpis_dict.get('cobertura', '0.0%')} &nbsp;|&nbsp; "
            f"<b>Centros:</b> {kpis_dict.get('centros_rep', '0 / 8')}",
            st_sub,
        ),
    ]

    def _build_grid_table(df_src, total_w, col_ratios=None, font_sz=6.2):
        n_cols = len(df_src.columns)
        if col_ratios and len(col_ratios) == n_cols:
            s_r = sum(col_ratios)
            col_widths = [total_w * (x / s_r) for x in col_ratios]
        else:
            col_widths = [total_w / max(1, n_cols)] * n_cols

        hdrs = [Paragraph(_pdf_cell_str(c), st_hdr) for c in df_src.columns]
        rows_data = [hdrs]
        n_rows = len(df_src)
        for r_idx, (_, r_vals) in enumerate(df_src.iterrows()):
            is_total = (r_idx == n_rows - 1) and ("TOTAL" in _pdf_cell_str(r_vals.iloc[0]).upper())
            row_cells = []
            for c_idx, v in enumerate(r_vals):
                p_style = ParagraphStyle(
                    f"cp_{r_idx}_{c_idx}",
                    parent=st_cell,
                    fontSize=font_sz,
                    leading=font_sz + 1.3,
                    fontName="Helvetica-Bold" if is_total else "Helvetica",
                )
                row_cells.append(Paragraph(_pdf_cell_str(v), p_style))
            rows_data.append(row_cells)

        tbl = Table(rows_data, colWidths=col_widths, repeatRows=1)
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0E284A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94A3B8")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ]
        if n_rows > 0 and "TOTAL" in _pdf_cell_str(df_src.iloc[-1, 0]).upper():
            cmds.append(("BACKGROUND", (0, n_rows), (-1, n_rows), colors.HexColor("#DBEAFE")))
        tbl.setStyle(TableStyle(cmds))
        return tbl

    # Fila superior: Cuadro 1 (67% ancho) + Cuadro 2 (33% ancho)
    if (
        df_c1_centros is not None and not df_c1_centros.empty
        and df_c2_motivos is not None and not df_c2_motivos.empty
    ):
        gap = 8
        w_left = avail_w * 0.67 - gap
        w_right = avail_w * 0.33
        # 11 columnas: CENTRO, PNP, SENAN, SENAFRONT, MINSEG, MNJ, PROGRAMADO, PRESENTES, FALTOS, % COBERTURA, ESTATUS REPORTE
        c1_ratios = [1.15, 0.65, 0.75, 1.05, 0.80, 0.65, 1.15, 1.05, 0.80, 1.10, 1.15]
        # 3 columnas: MOTIVO DE AUSENCIA, CANTIDAD, % FALTOS
        c2_ratios = [2.35, 0.75, 0.85]
        t1 = _build_grid_table(df_c1_centros, total_w=w_left, col_ratios=c1_ratios, font_sz=6.0)
        t2 = _build_grid_table(df_c2_motivos, total_w=w_right, col_ratios=c2_ratios, font_sz=6.0)
        wrap_12 = Table(
            [
                [
                    Paragraph("1. CONSOLIDADO POR CENTRO Y ESTAMENTO", st_sec),
                    Paragraph("2. DESGLOSE DE FALTOS POR MOTIVO (INCLUYE FSM)", st_sec),
                ],
                [t1, t2],
            ],
            colWidths=[avail_w * 0.67, avail_w * 0.33],
        )
        wrap_12.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        elems.append(wrap_12)
        elems.append(Spacer(1, 4))

    # Cuadro 3: Distribución por Turno de Servicio y Centro (13 columnas exactas)
    if df_c3_turnos is not None and not df_c3_turnos.empty:
        elems.append(Paragraph("3. DISTRIBUCIÓN DE EFECTIVO PROGRAMADO POR TURNO DE SERVICIO Y CENTRO", st_sec))
        # 13 columnas: TURNO DE SERVICIO + 8 centros + PROGRAMADO + PRESENTES + FALTOS + % COBERTURA
        t3_ratios = [2.25, 0.65, 0.75, 0.75, 0.75, 0.75, 0.75, 0.80, 0.75, 1.05, 0.95, 0.75, 1.00]
        elems.append(_build_grid_table(df_c3_turnos, total_w=avail_w, col_ratios=t3_ratios, font_sz=6.0))
        elems.append(Spacer(1, 4))

    # Cuadro 4: Detalle exclusivo de unidades FALTO (8 columnas)
    elems.append(Paragraph("4. DETALLE DE UNIDADES FALTAS (DATOS PRINCIPALES — INCLUYE FSM: FALTO SIN MOTIVO)", st_sec))
    if df_c4_faltos is not None and not df_c4_faltos.empty:
        f4_ratios = [0.75, 0.85, 1.05, 1.85, 1.05, 1.25, 1.35, 1.85]
        elems.append(_build_grid_table(df_c4_faltos, total_w=avail_w, col_ratios=f4_ratios, font_sz=6.2))
    else:
        elems.append(Paragraph("Sin unidades con estatus FALTO en el corte y filtro seleccionados.", st_sub))

    elems.append(Spacer(1, 5))
    elems.append(
        Paragraph(
            f"<b>Emitido por:</b> {_pdf_cell_str(usuario_emite)} &nbsp;|&nbsp; "
            f"<b>Generado:</b> {_pdf_cell_str(timestamp_str)} &nbsp;|&nbsp; "
            "<i>Resumen numérico + detalle exclusivo de faltos (omite listado completo de presentes).</i>",
            st_sub,
        )
    )

    doc.build(elems)
    buf.seek(0)
    return buf.getvalue()
    
def obtener_encargado_centro(df_maestro_c, centro_sel):
    cen_u = DASH_MAPA_CENTROS.get(
        _dash_norm_txt(centro_sel),
        _dash_norm_txt(centro_sel).replace("/", ""),
    )
    fallback = f"ENCARGADO(A) DE CENTRO — {cen_u}"
    if df_maestro_c is None or df_maestro_c.empty:
        return fallback

    sub = df_maestro_c.copy()
    if "_CEN_8" in sub.columns:
        sub = sub[sub["_CEN_8"] == cen_u]
    elif "ASIGNADO_CENTRO" in sub.columns:
        sub = sub[
            sub["ASIGNADO_CENTRO"].apply(
                lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
            ) == cen_u
        ]
    if sub.empty:
        return fallback

    cols_busqueda = [
        c for c in ("CARGO", "FUNCION", "DEPARTAMENTO", "OBSERVACION", "RANGO")
        if c in sub.columns
    ]
    prioridades = ("ENCARGAD", "COORDINAD", "JEFE DE CENTRO", "DIRECTOR", "SUBJEFE")

    fila_match = None
    if cols_busqueda:
        texto_row = (
            sub[cols_busqueda]
            .fillna("")
            .astype(str)
            .agg(" ".join, axis=1)
            .apply(lambda t: _dash_sin_tildes(_dash_norm_txt(t)))
        )
        for pref in prioridades:
            hits = sub[texto_row.str.contains(pref, na=False)]
            if not hits.empty:
                fila_match = hits.iloc[0]
                break

    if fila_match is None:
        return fallback

    pos = limpiar_valor(fila_match.get("POSIC", ""))
    rango = limpiar_valor(fila_match.get("RANGO", ""))
    nom = limpiar_valor(fila_match.get("NOMBRE", ""))
    ape = limpiar_valor(fila_match.get("APELLIDO", ""))
    nombre_completo = " ".join(p for p in (rango, pos, nom, ape) if p).strip()
    return f"ENCARGADO(A) {cen_u}: {nombre_completo}" if nombre_completo else fallback

def _es_turno_nocturno_parte(val):
    t = _dash_norm_txt(val)
    return ("NOCTURNO" in t) or ("18:00-06:00" in t) or ("18 A 06" in t)


def calcular_parte_dinamico_centro(
    centro_sel,
    fecha_corte_str,
    df_maestro_c,
    df_dia_c,
    df_nov_c,
    df_jpt_c=None,
):
    """Calcula Parte Numérico y Desglose por Estatus con AMANECIDOS (18-06) y FRANCO GRUPO automáticos."""
    cen_u = DASH_MAPA_CENTROS.get(_dash_norm_txt(centro_sel), _dash_norm_txt(centro_sel).replace("/", ""))
    fecha_dt = parsear_fecha_simple(fecha_corte_str) or hoy_pa

    est_cols = ["PNP", "SENAFRONT", "SENAN", "MNJ", "MINSEG"]
    hdr_est_num = ["PN", "FRONT", "SENAN", "MNJ", "MINSEG"]
    hdr_est_det = ["P.N", "FRONT", "SENAN", "MNJ", "MINSEG"]

    def _norm_est(v):
        raw = _dash_norm_txt(v)
        return DASH_MAPA_ESTAMENTOS.get(raw, raw)

    def _clave_u(ced, pos, nom="", ape=""):
        k = _norm_id_cruce(ced) or _norm_id_cruce(pos)
        return k if k else f"{limpiar_valor(nom)}_{limpiar_valor(ape)}"

    # Subconjunto maestro del centro (Plan_de_Recojo + Unidades_Agregadas)
    if df_maestro_c is not None and not df_maestro_c.empty:
        if "_CEN_8" in df_maestro_c.columns:
            m_sub = df_maestro_c[df_maestro_c["_CEN_8"] == cen_u].copy()
        elif "ASIGNADO_CENTRO" in df_maestro_c.columns:
            m_sub = df_maestro_c[
                df_maestro_c["ASIGNADO_CENTRO"].apply(
                    lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
                ) == cen_u
            ].copy()
        else:
            m_sub = pd.DataFrame()
    else:
        m_sub = pd.DataFrame()

    # Subconjunto del Parte Diario del día para el centro
    if df_dia_c is not None and not df_dia_c.empty:
        if "_CENTRO_UP" in df_dia_c.columns:
            p_sub = df_dia_c[df_dia_c["_CENTRO_UP"] == cen_u].copy()
        elif "CENTRO" in df_dia_c.columns:
            p_sub = df_dia_c[
                df_dia_c["CENTRO"].apply(
                    lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
                ) == cen_u
            ].copy()
        else:
            p_sub = pd.DataFrame()
    else:
        p_sub = pd.DataFrame()

    estatus_filas = [
        (1, "VAC. JUBILACION"),
        (2, "VAC. POR P. MEDICA"),
        (3, "VAC. NORMALES"),
        (3, "PRUEBA DE POLIGRAFO"),
        (4, "BAJO INVESTIGACION"),
        (5, "FRANCO GRUPO"),
        (6, "AMANECIDOS"),
        (8, "PERMISO"),
        (9, "INCAPACITADO"),
        (10, "LICENCIA"),
        (11, "COMISION"),
        (12, "CITA MÉDICA"),
        (13, "FSM"),
    ]
    conteo_est = {est: {k: 0 for k in est_cols} for _, est in estatus_filas}
    faltos_por_cat = {est: [] for _, est in estatus_filas}

    ef_est = {k: 0 for k in est_cols}
    if not m_sub.empty and "ESTAMENTO" in m_sub.columns:
        s_est_m = m_sub["ESTAMENTO"].apply(_norm_est)
        for k in est_cols:
            ef_est[k] = int((s_est_m == k).sum())

    clasificados_activo = set()
    vistos_jpt = set()

    # 1) Vacaciones por jubilación (hoja JPT — fuera del efectivo activo)
    if df_jpt_c is not None and not df_jpt_c.empty and "ESTADO_STATUS" in df_jpt_c.columns:
        st_j = df_jpt_c["ESTADO_STATUS"].apply(lambda x: _dash_sin_tildes(_dash_norm_txt(x)))
        c_j = df_jpt_c.apply(_resolver_centro_dashboard, axis=1)
        sub_j = df_jpt_c[st_j.str.contains(r"VACACION.*JUBIL", regex=True, na=False) & (c_j == cen_u)]
        for _, rj in sub_j.iterrows():
            clave = _clave_u(rj.get("CEDULA", ""), rj.get("POSIC", ""), rj.get("NOMBRE", ""), rj.get("APELLIDO", ""))
            est_n = _norm_est(rj.get("ESTAMENTO", ""))
            if clave not in vistos_jpt and est_n in est_cols:
                vistos_jpt.add(clave)
                conteo_est["VAC. JUBILACION"][est_n] += 1
                faltos_por_cat["VAC. JUBILACION"].append({
                    "CENTRO": cen_u, "RANGO": limpiar_valor(rj.get("RANGO", "")),
                    "POS": limpiar_valor(rj.get("POSIC", "")),
                    "NOMBRE": limpiar_valor(rj.get("NOMBRE", "")),
                    "APELLIDO": limpiar_valor(rj.get("APELLIDO", "")),
                    "INSTITUCION": est_n,
                })

    # 2) Novedades vigentes en la fecha de corte (prioridad sobre turno)
    if df_nov_c is not None and not df_nov_c.empty:
        for _, rn in df_nov_c.iterrows():
            if limpiar_valor(rn.get("ESTADO_TRAMITE", "")) not in ("VIGENTE", "PRORROGADO"):
                continue
            cen_n = DASH_MAPA_CENTROS.get(_dash_norm_txt(rn.get("ASIGNADO_CENTRO", "")), _dash_norm_txt(rn.get("ASIGNADO_CENTRO", "")).replace("/", ""))
            if cen_n != cen_u:
                continue
            fi = parsear_fecha_simple(rn.get("FECHA_INICIO", ""))
            ff = parsear_fecha_simple(rn.get("FECHA_FIN", ""))
            if not (fi and ff and fi <= fecha_dt <= ff):
                continue
            clave = _clave_u(rn.get("CEDULA", ""), rn.get("POSIC", ""), rn.get("NOMBRE", ""), rn.get("APELLIDO", ""))
            if clave in clasificados_activo:
                continue
            tipo_n = limpiar_valor(rn.get("TIPO_NOVEDAD", ""))
            sub_n = limpiar_valor(rn.get("SUBTIPO_MOTIVO", ""))
            if tipo_n == "VACACIONES":
                cat_n = "VAC. POR P. MEDICA" if ("PRESCRI" in sub_n or "MEDICA" in sub_n or "MÉDICA" in sub_n) else "VAC. NORMALES"
            elif "INCAPAC" in tipo_n:
                cat_n = "INCAPACITADO"
            elif "LICENCIA" in tipo_n:
                cat_n = "LICENCIA"
            elif "COMIS" in tipo_n:
                cat_n = "COMISION"
            elif "ATM" in tipo_n or "CITA" in tipo_n or "ATENCI" in tipo_n:
                cat_n = "CITA MÉDICA"
            elif "FSM" in tipo_n or "SIN MOTIVO" in tipo_n:
                cat_n = "FSM"
            else:
                cat_n = "PERMISO"
            est_n = _norm_est(rn.get("ESTAMENTO", ""))
            if est_n in est_cols:
                clasificados_activo.add(clave)
                conteo_est[cat_n][est_n] += 1
                faltos_por_cat[cat_n].append({
                    "CENTRO": cen_u, "RANGO": limpiar_valor(rn.get("RANGO", "")),
                    "POS": limpiar_valor(rn.get("POSIC", "")),
                    "NOMBRE": limpiar_valor(rn.get("NOMBRE", "")),
                    "APELLIDO": limpiar_valor(rn.get("APELLIDO", "")),
                    "INSTITUCION": est_n,
                })

    # 3) Faltos reportados en el Parte Diario del día (cualquier turno)
    if not p_sub.empty:
        sub_f = p_sub[p_sub["ASISTENCIA_TURNO"].apply(_dash_norm_txt) == "FALTO"]
        for _, rf in sub_f.iterrows():
            clave = _clave_u(rf.get("CEDULA", ""), rf.get("POSIC", ""), rf.get("NOMBRE", ""), rf.get("APELLIDO", ""))
            if clave in clasificados_activo:
                continue
            mot = limpiar_valor(rf.get("MOTIVO_FALTA", ""))
            if "PRESCRI" in mot:
                cat_n = "VAC. POR P. MEDICA"
            elif "VAC" in mot:
                cat_n = "VAC. NORMALES"
            elif "INCAP" in mot or "HOSPIT" in mot:
                cat_n = "INCAPACITADO"
            elif "LIC" in mot:
                cat_n = "LICENCIA"
            elif "COMIS" in mot:
                cat_n = "COMISION"
            elif "ATM" in mot or "CITA" in mot or "ATENCI" in mot:
                cat_n = "CITA MÉDICA"
            elif "FSM" in mot or "SIN MOTIVO" in mot:
                cat_n = "FSM"
            else:
                cat_n = "PERMISO"
            est_n = _norm_est(rf.get("ESTAMENTO", ""))
            if est_n in est_cols:
                clasificados_activo.add(clave)
                conteo_est[cat_n][est_n] += 1
                faltos_por_cat[cat_n].append({
                    "CENTRO": cen_u, "RANGO": limpiar_valor(rf.get("RANGO", "")),
                    "POS": limpiar_valor(rf.get("POSIC", "")),
                    "NOMBRE": limpiar_valor(rf.get("NOMBRE", "")),
                    "APELLIDO": limpiar_valor(rf.get("APELLIDO", "")),
                    "INSTITUCION": est_n,
                })

    # 4) Presentes del Parte Diario: Diurno/Admin -> PRESENTE | Nocturno (18:00-06:00) -> AMANECIDOS
    pr_est = {k: 0 for k in est_cols}
    if not p_sub.empty:
        sub_p = p_sub[p_sub["ASISTENCIA_TURNO"].apply(_dash_norm_txt) == "PRESENTE"]
        # Primero Diurno / Administrativo
        for _, rp in sub_p.iterrows():
            if _es_turno_nocturno_parte(rp.get("TURNO", "")):
                continue
            clave = _clave_u(rp.get("CEDULA", ""), rp.get("POSIC", ""), rp.get("NOMBRE", ""), rp.get("APELLIDO", ""))
            est_n = _norm_est(rp.get("ESTAMENTO", ""))
            if clave not in clasificados_activo and est_n in est_cols:
                clasificados_activo.add(clave)
                pr_est[est_n] += 1
        # Luego Nocturno (18:00-06:00) -> AMANECIDOS
        for _, rp in sub_p.iterrows():
            if not _es_turno_nocturno_parte(rp.get("TURNO", "")):
                continue
            clave = _clave_u(rp.get("CEDULA", ""), rp.get("POSIC", ""), rp.get("NOMBRE", ""), rp.get("APELLIDO", ""))
            est_n = _norm_est(rp.get("ESTAMENTO", ""))
            if clave not in clasificados_activo and est_n in est_cols:
                clasificados_activo.add(clave)
                conteo_est["AMANECIDOS"][est_n] += 1
                faltos_por_cat["AMANECIDOS"].append({
                    "CENTRO": cen_u, "RANGO": limpiar_valor(rp.get("RANGO", "")),
                    "POS": limpiar_valor(rp.get("POSIC", "")),
                    "NOMBRE": limpiar_valor(rp.get("NOMBRE", "")),
                    "APELLIDO": limpiar_valor(rp.get("APELLIDO", "")),
                    "INSTITUCION": est_n,
                })

    # 5) FRANCO GRUPO automático: resto del Efectivo Activo no clasificado arriba
    # (si aún no se carga el turno 18:00-06:00, ese personal cae aquí hasta que lo carguen)
    if not m_sub.empty:
        for _, rm in m_sub.iterrows():
            clave = _clave_u(rm.get("CEDULA", ""), rm.get("POSIC", ""), rm.get("NOMBRE", ""), rm.get("APELLIDO", ""))
            est_n = _norm_est(rm.get("ESTAMENTO", ""))
            if clave not in clasificados_activo and est_n in est_cols:
                clasificados_activo.add(clave)
                conteo_est["FRANCO GRUPO"][est_n] += 1
                faltos_por_cat["FRANCO GRUPO"].append({
                    "CENTRO": cen_u, "RANGO": limpiar_valor(rm.get("RANGO", "")),
                    "POS": limpiar_valor(rm.get("POSIC", "")),
                    "NOMBRE": limpiar_valor(rm.get("NOMBRE", "")),
                    "APELLIDO": limpiar_valor(rm.get("APELLIDO", "")),
                    "INSTITUCION": est_n,
                })

    return {
        "cen_u": cen_u,
        "fecha_dt": fecha_dt,
        "est_cols": est_cols,
        "hdr_est_num": hdr_est_num,
        "hdr_est_det": hdr_est_det,
        "estatus_filas": estatus_filas,
        "ef_est": ef_est,
        "pr_est": pr_est,
        "conteo_est": conteo_est,
        "faltos_por_cat": faltos_por_cat,
        "m_sub": m_sub,
        "p_sub": p_sub,
        "tot_efectivo": sum(ef_est.values()),
        "tot_presente": sum(pr_est.values()),
        "tot_amanecidos": sum(conteo_est["AMANECIDOS"].values()),
        "tot_franco": sum(conteo_est["FRANCO GRUPO"].values()),
        "tot_novedades": sum(
            sum(conteo_est[e].values())
            for _, e in estatus_filas
            if e not in ("AMANECIDOS", "FRANCO GRUPO", "VAC. JUBILACION")
        ),
    }


def generar_excel_parte_formato_centro(
    centro_sel,
    fecha_corte_str,
    df_maestro_c,
    df_dia_c,
    df_nov_c,
    df_jpt_c=None,
):
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    calc = calcular_parte_dinamico_centro(
        centro_sel, fecha_corte_str, df_maestro_c, df_dia_c, df_nov_c, df_jpt_c
    )
    cen_u = calc["cen_u"]
    fecha_dt = calc["fecha_dt"]
    est_cols = calc["est_cols"]
    hdr_est_num = calc["hdr_est_num"]
    hdr_est_det = calc["hdr_est_det"]
    estatus_filas = calc["estatus_filas"]
    ef_est = calc["ef_est"]
    pr_est = calc["pr_est"]
    conteo_est = calc["conteo_est"]
    faltos_por_cat = calc["faltos_por_cat"]
    m_sub = calc["m_sub"]
    p_sub = calc["p_sub"]

    encargado_txt = obtener_encargado_centro(m_sub if not m_sub.empty else df_maestro_c, cen_u)

    wb = openpyxl.Workbook()
    navy = PatternFill("solid", fgColor="0E284A")
    sub_hdr = PatternFill("solid", fgColor="1C3F6E")
    soft_hdr = PatternFill("solid", fgColor="DCE6F1")
    tot_fill = PatternFill("solid", fgColor="DBEAFE")
    thin = Side(style="thin", color="808080")
    bdr = Border(left=thin, right=thin, top=thin, bottom=thin)

    # HOJA 1: PARTE NUMERICO
    ws1 = wb.active
    ws1.title = "PARTE NUMERICO"
    for r_idx, txt in [
        (6, "MINISTERIO DE SEGURIDAD PÚBLICA"),
        (7, "CENTRO DE OPERACIÓN NACIONAL - CON"),
        (8, f"PARTE DE UNIDADES DEL {cen_u}"),
    ]:
        ws1.merge_cells(start_row=r_idx, start_column=1, end_row=r_idx, end_column=9)
        c = ws1.cell(r_idx, 1, txt)
        c.font = Font(name="Calibri", size=12, bold=True)
        c.alignment = Alignment(horizontal="center", vertical="center")
    ws1.merge_cells("A9:I9")
    c9 = ws1.cell(9, 1, fecha_dt)
    c9.number_format = "YYYY-MM-DD"
    c9.font = Font(name="Calibri", size=11, bold=True)
    c9.alignment = Alignment(horizontal="center", vertical="center")

    fila_hdr_1 = [cen_u] + hdr_est_num + ["TOTAL"]
    for c_i, val in enumerate(fila_hdr_1, start=2):
        cell = ws1.cell(12, c_i, val)
        cell.fill = navy
        cell.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = bdr

    for offset, (lbl, es_formula_faltos) in enumerate([
        ("EFECTIVO", False),
        ("PRESENTE", False),
        ("FALTOS", True),
    ]):
        rr = 13 + offset
        cb = ws1.cell(rr, 2, lbl)
        cb.fill = soft_hdr
        cb.font = Font(name="Calibri", size=10, bold=True)
        cb.border = bdr
        for i_e, k_e in enumerate(est_cols):
            col_i = 3 + i_e
            col_l = openpyxl.utils.get_column_letter(col_i)
            val = f"={col_l}13-{col_l}14" if es_formula_faltos else (ef_est[k_e] if offset == 0 else pr_est[k_e])
            cc = ws1.cell(rr, col_i, val)
            cc.alignment = Alignment(horizontal="center", vertical="center")
            cc.border = bdr
        ct = ws1.cell(rr, 8, f"=SUM(C{rr}:G{rr})")
        ct.font = Font(name="Calibri", size=10, bold=True)
        ct.alignment = Alignment(horizontal="center", vertical="center")
        ct.border = bdr

    ws1.merge_cells("A19:A20")
    ws1.merge_cells("B19:B20")
    ws1.merge_cells("C19:G19")
    ws1.merge_cells("H19:H20")
    for r_m, c_m, txt in [(19, 1, "N°"), (19, 2, "ESTATUS"), (19, 3, cen_u), (19, 8, "TOTAL")]:
        cm = ws1.cell(r_m, c_m, txt)
        cm.fill = sub_hdr
        cm.font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
        cm.alignment = Alignment(horizontal="center", vertical="center")
        cm.border = bdr
    for i_e, lbl_e in enumerate(hdr_est_det):
        ce = ws1.cell(20, 3 + i_e, lbl_e)
        ce.fill = sub_hdr
        ce.font = Font(name="Calibri", size=9, bold=True, color="FFFFFF")
        ce.alignment = Alignment(horizontal="center", vertical="center")
        ce.border = bdr

    for idx_s, (num_s, est_s) in enumerate(estatus_filas):
        rr = 21 + idx_s
        ws1.cell(rr, 1, num_s).alignment = Alignment(horizontal="center")
        ws1.cell(rr, 2, est_s)
        for i_e, k_e in enumerate(est_cols):
            cell_v = ws1.cell(rr, 3 + i_e, conteo_est[est_s][k_e])
            cell_v.alignment = Alignment(horizontal="center")
            cell_v.border = bdr
        ws1.cell(rr, 1).border = bdr
        ws1.cell(rr, 2).border = bdr
        ct_row = ws1.cell(rr, 8, f"=SUM(C{rr}:G{rr})")
        ct_row.alignment = Alignment(horizontal="center")
        ct_row.border = bdr

    rr_tot = 21 + len(estatus_filas)
    ws1.merge_cells(f"A{rr_tot}:B{rr_tot}")
    ws1.cell(rr_tot, 1, "TOTAL").font = Font(bold=True)
    for col_i in range(3, 9):
        col_l = openpyxl.utils.get_column_letter(col_i)
        ctot = ws1.cell(rr_tot, col_i, f"=SUM({col_l}21:{col_l}{rr_tot - 1})")
        ctot.font = Font(bold=True)
        ctot.fill = tot_fill
        ctot.border = bdr
        ctot.alignment = Alignment(horizontal="center")

    rr_firma = rr_tot + 3
    ws1.merge_cells(f"A{rr_firma}:H{rr_firma}")
    ws1.cell(rr_firma, 1, "________________________________________").alignment = Alignment(horizontal="center")
    ws1.merge_cells(f"A{rr_firma + 1}:H{rr_firma + 1}")
    cf1 = ws1.cell(rr_firma + 1, 1, encargado_txt)
    cf1.font = Font(name="Calibri", size=10, bold=True)
    cf1.alignment = Alignment(horizontal="center")

    # HOJA 2: P DE FUNCIONES (excluye turno nocturno / amanecidos)
    ws2 = wb.create_sheet("P DE FUNCIONES")
    ws2.merge_cells("A4:V4")
    ws2["A4"] = "CENTRO DE OPERACIÓN NACIONAL"
    ws2["A4"].font = Font(bold=True, size=12)
    ws2.merge_cells("A5:V5")
    ws2["A5"] = f"{cen_u}- PARTE DIARIO DE SERVICIO"
    ws2["A5"].font = Font(bold=True, size=11)
    ws2.merge_cells("A6:V6")
    ws2["A6"] = f"FECHA DE CORTE: {fecha_dt.strftime('%Y-%m-%d')}"
    ws2["A6"].font = Font(bold=True, size=10)

    r_p = 8
    p_sub_imp = (
        p_sub[
            (~p_sub["TURNO"].apply(_es_turno_nocturno_parte))
            & (p_sub["ASISTENCIA_TURNO"].apply(_dash_norm_txt) == "PRESENTE")
        ].copy()
        if (p_sub is not None and not p_sub.empty and "TURNO" in p_sub.columns)
        else pd.DataFrame()
    )
    turnos_grp = sorted(p_sub_imp["TURNO"].dropna().unique().tolist()) if not p_sub_imp.empty else ["SIN TURNO"]
    for t_lbl in turnos_grp:
        sub_t = p_sub_imp[p_sub_imp["TURNO"] == t_lbl] if not p_sub_imp.empty else pd.DataFrame()
        n_ef = len(sub_t)
        n_pr = int((sub_t["ASISTENCIA_TURNO"].apply(_dash_norm_txt) == "PRESENTE").sum()) if not sub_t.empty else 0
        n_fa = max(0, n_ef - n_pr)
        ws2.merge_cells(start_row=r_p, start_column=1, end_row=r_p, end_column=10)
        ws2.cell(r_p, 1, f"TURNO: {t_lbl} | EFECTIVO: {n_ef} | PRESENTES: {n_pr} | FALTOS: {n_fa}").font = Font(bold=True)
        r_p += 1
        for ci, htxt in enumerate(["ASIGNACIÓN", "N°", "RANGO", "POSICIÓN", "NOMBRE", "APELLIDO", "ESTADO"], start=1):
            ch = ws2.cell(r_p, ci, htxt)
            ch.fill = sub_hdr
            ch.font = Font(color="FFFFFF", bold=True, size=9)
            ch.border = bdr
        r_p += 1
        if not sub_t.empty:
            sub_t_ord = sub_t.copy()
            sub_t_ord["_D_ORD"] = sub_t_ord["DEPARTAMENTO"].fillna("").astype(str)
            sub_t_ord = sub_t_ord.sort_values(by=["_D_ORD"])
            for idx_u, (_, ru) in enumerate(sub_t_ord.iterrows(), start=1):
                for ci, vu in enumerate([
                    ru.get("DEPARTAMENTO", ""), idx_u, ru.get("RANGO", ""),
                    ru.get("POSIC", ""), ru.get("NOMBRE", ""), ru.get("APELLIDO", ""),
                    ru.get("ASISTENCIA_TURNO", ""),
                ], start=1):
                    ws2.cell(r_p, ci, vu).border = bdr
                r_p += 1
        r_p += 1

    r_p += 2
    ws2.merge_cells(start_row=r_p, start_column=1, end_row=r_p, end_column=10)
    ws2.cell(r_p, 1, "________________________________________").alignment = Alignment(horizontal="center")
    ws2.merge_cells(start_row=r_p + 1, start_column=1, end_row=r_p + 1, end_column=10)
    cf2 = ws2.cell(r_p + 1, 1, encargado_txt)
    cf2.font = Font(bold=True, size=10)
    cf2.alignment = Alignment(horizontal="center")

    # HOJA 3: FALTOS DE SERVICIO (solo novedades reales; excluye FRANCO GRUPO y AMANECIDOS)
    ws3 = wb.create_sheet("FALTOS DE SERVICIO")
    for r_idx, txt in [
        (6, "MINISTERIO DE SEGURIDAD PÚBLICA"),
        (7, "CENTRO DE OPERACIÓN NACIONAL - CON"),
        (8, f"PARTE DE UNIDADES FALTOS DEL {cen_u}"),
    ]:
        ws3.merge_cells(start_row=r_idx, start_column=2, end_row=r_idx, end_column=9)
        c3 = ws3.cell(r_idx, 2, txt)
        c3.font = Font(bold=True, size=11)
        c3.alignment = Alignment(horizontal="center")
    ws3.merge_cells("B9:I9")
    c3f = ws3.cell(9, 2, fecha_dt)
    c3f.number_format = "YYYY-MM-DD"
    c3f.alignment = Alignment(horizontal="center")

    r_f = 11
    for _, est_s in estatus_filas:
        if est_s in ("FRANCO GRUPO", "AMANECIDOS"):
            continue
        lista_f = faltos_por_cat.get(est_s, [])
        if not lista_f:
            continue
        ws3.cell(r_f, 1, est_s).font = Font(bold=True)
        for ci, htxt in enumerate(["N°", "CENTRO", "RANGO", "POS.", "NOMBRE", "APELLIDO", "INSTITUCION"], start=2):
            ch = ws3.cell(r_f, ci, htxt)
            ch.fill = soft_hdr
            ch.font = Font(bold=True, size=9)
            ch.border = bdr
        for i_u, u_f in enumerate(lista_f, start=1):
            rr_u = r_f + i_u
            for ci, v_f in enumerate([i_u, u_f["CENTRO"], u_f["RANGO"], u_f["POS"], u_f["NOMBRE"], u_f["APELLIDO"], u_f["INSTITUCION"]], start=2):
                ws3.cell(rr_u, ci, v_f).border = bdr
        r_f += len(lista_f) + 2

    for ws_cur in (ws1, ws2, ws3):
        ws_cur.page_setup.orientation = ws_cur.ORIENTATION_LANDSCAPE
        ws_cur.page_setup.paperSize = ws_cur.PAPERSIZE_LETTER

    buf = BytesIO()
    wb.save(buf)
    return buf.getvalue()


def generar_pdf_parte_formato_centro(
    centro_sel,
    fecha_corte_str,
    df_maestro_c,
    df_dia_c,
    df_nov_c,
    df_jpt_c=None,
    usuario_emite="ADMINISTRADOR",
    timestamp_str="",
):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

    calc = calcular_parte_dinamico_centro(
        centro_sel, fecha_corte_str, df_maestro_c, df_dia_c, df_nov_c, df_jpt_c
    )
    cen_u = calc["cen_u"]
    fecha_dt = calc["fecha_dt"]
    fecha_txt = fecha_dt.strftime("%Y-%m-%d")
    est_cols = calc["est_cols"]
    hdr_est_num = calc["hdr_est_num"]
    estatus_filas = calc["estatus_filas"]
    ef_est = calc["ef_est"]
    pr_est = calc["pr_est"]
    conteo_est = calc["conteo_est"]
    faltos_por_cat = calc["faltos_por_cat"]
    m_sub = calc["m_sub"]
    p_sub = calc["p_sub"]

    encargado_txt = obtener_encargado_centro(m_sub if not m_sub.empty else df_maestro_c, cen_u)

    buf = BytesIO()
    page_w, _ = landscape(letter)
    margin = 22
    avail_w = page_w - 2 * margin
    doc = SimpleDocTemplate(
        buf, pagesize=landscape(letter), leftMargin=margin, rightMargin=margin, topMargin=18, bottomMargin=18
    )
    styles = getSampleStyleSheet()
    st_t = ParagraphStyle("PT", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, alignment=1, textColor=colors.HexColor("#0E284A"), spaceAfter=2)
    st_sub = ParagraphStyle("PS", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, alignment=1, textColor=colors.HexColor("#334155"), spaceAfter=6)
    st_sec = ParagraphStyle("PSEC", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, textColor=colors.HexColor("#0E284A"), spaceBefore=6, spaceAfter=3)
    st_ft = ParagraphStyle("PFT", parent=styles["Normal"], fontName="Helvetica", fontSize=6.8, textColor=colors.HexColor("#475569"))
    st_fl = ParagraphStyle("PFL", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, alignment=1, spaceBefore=22, spaceAfter=2)
    st_ftxt = ParagraphStyle("PFTXT", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, alignment=1, textColor=colors.HexColor("#0E284A"))

    elems = [
        Paragraph("MINISTERIO DE SEGURIDAD PÚBLICA · CENTRO DE OPERACIÓN NACIONAL - CON", st_t),
        Paragraph(f"PARTE DE UNIDADES DEL {cen_u} &nbsp;|&nbsp; FECHA CORTE: {fecha_txt}", st_sub),
        Paragraph("1. PARTE NUMÉRICO", st_sec),
    ]

    data_res = [
        [cen_u] + hdr_est_num + ["TOTAL"],
        ["EFECTIVO"] + [ef_est[k] for k in est_cols] + [sum(ef_est.values())],
        ["PRESENTE"] + [pr_est[k] for k in est_cols] + [sum(pr_est.values())],
        ["FALTOS"] + [max(0, ef_est[k] - pr_est[k]) for k in est_cols] + [max(0, sum(ef_est.values()) - sum(pr_est.values()))],
    ]
    t_res = Table(data_res, colWidths=[avail_w * 0.28] + [avail_w * 0.12] * 6)
    t_res.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0E284A")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (-1, 1), (-1, -1), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (0, -1), colors.HexColor("#DCE6F1")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94A3B8")),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    elems.append(t_res)

    elems.append(Spacer(1, 6))
    elems.append(Paragraph("2. DESGLOSE POR ESTATUS (INCLUYE AMANECIDOS Y FRANCO GRUPO)", st_sec))
    data_est = [["N°", "ESTATUS"] + hdr_est_num + ["TOTAL"]]
    for num_s, est_s in estatus_filas:
        data_est.append([num_s, est_s] + [conteo_est[est_s][k] for k in est_cols] + [sum(conteo_est[est_s].values())])
    tot_cols_est = [sum(conteo_est[est_s][k] for _, est_s in estatus_filas) for k in est_cols]
    data_est.append(["", "TOTAL"] + tot_cols_est + [sum(tot_cols_est)])
    t_est = Table(data_est, colWidths=[avail_w * 0.06, avail_w * 0.28] + [avail_w * 0.11] * 6)
    t_est.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1C3F6E")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#DBEAFE")),
        ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94A3B8")),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),
        ("ALIGN", (2, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.2),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    elems.append(t_est)

    elems.append(PageBreak())
    elems.append(Paragraph(f"3. DETALLE DE FALTOS Y NOVEDADES VIGENTES — {cen_u} &nbsp;|&nbsp; {fecha_txt}", st_t))
    filas_f_pdf = [["N°", "CATEGORÍA", "CENTRO", "RANGO", "POS.", "NOMBRE", "APELLIDO", "INSTITUCIÓN"]]
    idx_f = 0
    for _, est_s in estatus_filas:
        if est_s in ("FRANCO GRUPO", "AMANECIDOS"):
            continue
        for u_f in faltos_por_cat.get(est_s, []):
            idx_f += 1
            filas_f_pdf.append([
                idx_f, est_s, u_f["CENTRO"], u_f["RANGO"], u_f["POS"],
                u_f["NOMBRE"], u_f["APELLIDO"], u_f["INSTITUCION"],
            ])

    if len(filas_f_pdf) > 1:
        t_fal = Table(
            filas_f_pdf,
            colWidths=[avail_w * 0.05, avail_w * 0.18, avail_w * 0.10, avail_w * 0.13, avail_w * 0.09, avail_w * 0.17, avail_w * 0.17, avail_w * 0.11],
            repeatRows=1,
        )
        t_fal.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0E284A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94A3B8")),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ALIGN", (2, 0), (2, -1), "CENTER"),
            ("ALIGN", (4, 0), (4, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.0),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ]))
        elems.append(t_fal)
    else:
        elems.append(Paragraph("Sin unidades registradas en FALTOS / Novedades vigentes para esta fecha y centro.", st_sub))

    elems.append(Spacer(1, 10))
    elems.append(Paragraph(f"4. PERSONAL DE TURNO DESGLOSADO POR PUESTO ASIGNADO — {cen_u} &nbsp;|&nbsp; {fecha_txt}", st_t))
    p_orden = (
        p_sub[
            (~p_sub["TURNO"].apply(_es_turno_nocturno_parte))
            & (p_sub["ASISTENCIA_TURNO"].apply(_dash_norm_txt) == "PRESENTE")
        ].copy()
        if (p_sub is not None and not p_sub.empty and "TURNO" in p_sub.columns)
        else pd.DataFrame()
    )
    if not p_orden.empty:
        p_orden["_T_ORD"] = p_orden["TURNO"].fillna("").astype(str)
        p_orden["_D_ORD"] = p_orden["DEPARTAMENTO"].fillna("").astype(str)
        p_orden = p_orden.sort_values(by=["_T_ORD", "_D_ORD"])

        filas_t_pdf = [["N°", "TURNO", "PUESTO / ASIGNACIÓN", "RANGO", "POS.", "NOMBRE", "APELLIDO", "ESTADO"]]
        for idx_t, (_, rt) in enumerate(p_orden.iterrows(), start=1):
            filas_t_pdf.append([
                idx_t,
                limpiar_valor(rt.get("TURNO", "")),
                limpiar_valor(rt.get("DEPARTAMENTO", "")),
                limpiar_valor(rt.get("RANGO", "")),
                limpiar_valor(rt.get("POSIC", "")),
                limpiar_valor(rt.get("NOMBRE", "")),
                limpiar_valor(rt.get("APELLIDO", "")),
                limpiar_valor(rt.get("ASISTENCIA_TURNO", "")),
            ])

        t_tur = Table(
            filas_t_pdf,
            colWidths=[avail_w * 0.04, avail_w * 0.19, avail_w * 0.17, avail_w * 0.12, avail_w * 0.08, avail_w * 0.15, avail_w * 0.15, avail_w * 0.10],
            repeatRows=1,
        )
        t_tur.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1C3F6E")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94A3B8")),
            ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ("ALIGN", (4, 0), (4, -1), "CENTER"),
            ("ALIGN", (7, 0), (7, -1), "CENTER"),
            ("FONTSIZE", (0, 0), (-1, -1), 6.8),
            ("TOPPADDING", (0, 0), (-1, -1), 2.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
        ]))
        elems.append(t_tur)
    else:
        elems.append(Paragraph("Sin personal de turno diurno/administrativo cargado para esta fecha y centro.", st_sub))

    elems.append(Paragraph("________________________________________________", st_fl))
    elems.append(Paragraph(_pdf_cell_str(encargado_txt), st_ftxt))
    elems.append(Spacer(1, 8))
    elems.append(Paragraph(f"<b>Emitido por:</b> {_pdf_cell_str(usuario_emite)} &nbsp;|&nbsp; <b>Generado:</b> {_pdf_cell_str(timestamp_str)}", st_ft))
    doc.build(elems)
    buf.seek(0)
    return buf.getvalue()

def generar_pdf_dashboard_ejecutivo(usuario_emite, timestamp_str, filtro_txt, kpis_dash, df_dist_p, df_op_p, df_jub_p, df_rango_p):
    """Genera el PDF ejecutivo del Dashboard de Efectivo Total en formato horizontal."""
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter, landscape
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle

    buf = BytesIO()
    page_w, _ = landscape(letter)
    margin_x = 18
    margin_y = 16
    avail_w = page_w - 2 * margin_x

    doc = SimpleDocTemplate(buf, pagesize=landscape(letter), leftMargin=margin_x, rightMargin=margin_x, topMargin=margin_y, bottomMargin=margin_y)
    styles = getSampleStyleSheet()
    st_title = ParagraphStyle("TitleDash", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11, leading=13, textColor=colors.HexColor("#0E284A"), spaceAfter=2)
    st_sub = ParagraphStyle("SubDash", parent=styles["Normal"], fontName="Helvetica", fontSize=7.5, leading=9.5, textColor=colors.HexColor("#334155"), spaceAfter=5)
    st_sec = ParagraphStyle("SecDash", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.5, leading=10.5, textColor=colors.HexColor("#0E284A"), spaceBefore=3, spaceAfter=2)
    st_cell = ParagraphStyle("CellDash", parent=styles["Normal"], fontName="Helvetica", fontSize=6.6, leading=8.0, textColor=colors.HexColor("#111827"))
    st_hdr = ParagraphStyle("HdrDash", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=6.6, leading=8.0, textColor=colors.white)

    elems = [
        Paragraph("MINISTERIO DE SEGURIDAD PÚBLICA · CENTRO DE OPERACIÓN NACIONAL (CON-C5) — DASHBOARD DE EFECTIVO TOTAL", st_title),
        Paragraph(
            f"<b>Filtro:</b> {_pdf_cell_str(filtro_txt)} &nbsp;|&nbsp; "
            f"<b>Efectivo Activo:</b> {kpis_dash.get('activo', '0')} &nbsp;|&nbsp; "
            f"<b>Operativo:</b> {kpis_dash.get('operativo', '0')} &nbsp;|&nbsp; "
            f"<b>No Op. / Órdenes:</b> {kpis_dash.get('no_op_ord', '0')} &nbsp;|&nbsp; "
            f"<b>Uniformados:</b> {kpis_dash.get('uniformados', '0')} &nbsp;|&nbsp; "
            f"<b>Civil:</b> {kpis_dash.get('civil', '0')} &nbsp;|&nbsp; "
            f"<b>Vac. Jubilación:</b> {kpis_dash.get('vac_jub', '0')}",
            st_sub,
        ),
    ]

    def _build_dash_tbl(df_src, font_sz=6.5):
        n_cols = max(1, len(df_src.columns))
        c_widths = [avail_w / n_cols] * n_cols
        hdrs = [Paragraph(_pdf_cell_str(c), st_hdr) for c in df_src.columns]
        rows_data = [hdrs]
        n_rows = len(df_src)
        for r_idx, (_, r_vals) in enumerate(df_src.iterrows()):
            is_total = (r_idx == n_rows - 1) and ("TOTAL" in _pdf_cell_str(r_vals.iloc[0]).upper())
            row_cells = []
            for c_idx, v in enumerate(r_vals):
                p_style = ParagraphStyle(f"cd_{r_idx}_{c_idx}", parent=st_cell, fontSize=font_sz, leading=font_sz + 1.4, fontName="Helvetica-Bold" if is_total else "Helvetica")
                row_cells.append(Paragraph(_pdf_cell_str(v), p_style))
            rows_data.append(row_cells)
        tbl = Table(rows_data, colWidths=c_widths, repeatRows=1)
        cmds = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0E284A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94A3B8")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("LEFTPADDING", (0, 0), (-1, -1), 3),
            ("RIGHTPADDING", (0, 0), (-1, -1), 3),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
        ]
        if n_rows > 0 and "TOTAL" in _pdf_cell_str(df_src.iloc[-1, 0]).upper():
            cmds.append(("BACKGROUND", (0, n_rows), (-1, n_rows), colors.HexColor("#DBEAFE")))
        tbl.setStyle(TableStyle(cmds))
        return tbl

    for sec_lbl, df_item in [
        ("1. DISTRIBUCIÓN POR CENTROS Y ESTAMENTOS", df_dist_p),
        ("2. PARTE DE OPERATIVIDAD POR CENTRO", df_op_p),
        ("3. VACACIONES POR JUBILACIÓN (SOLO ÍTEM: VACACION POR JUBILACION)", df_jub_p),
        ("4. TOTAL DE UNIDADES POR RANGO Y CENTROS", df_rango_p),
    ]:
        if df_item is not None and not df_item.empty:
            elems.append(Paragraph(sec_lbl, st_sec))
            elems.append(_build_dash_tbl(df_item))
            elems.append(Spacer(1, 4))

    elems.append(Paragraph(f"<b>Emitido por:</b> {_pdf_cell_str(usuario_emite)} &nbsp;|&nbsp; <b>Corte:</b> {_pdf_cell_str(timestamp_str)}", st_sub))
    doc.build(elems)
    buf.seek(0)
    return buf.getvalue()


def enviar_mensaje_chat(usuario, prioridad, mensaje, timestamp_str):
    texto_limpio = str(mensaje).strip()
    if not texto_limpio:
        return
    ws = obtener_o_crear_worksheet(PESTANA_CHAT, COLUMNAS_CHAT)
    fila_chat = [
        timestamp_str,
        limpiar_valor(usuario) or "USUARIO",
        limpiar_valor(prioridad) or "NORMAL",
        texto_limpio,
    ]
    ws.append_row(fila_chat, value_input_option="RAW")
    leer_chat_df.clear()

@st.cache_data(ttl=60)
def _leer_pestana_df_raw(nombre_pestana, columnas_esperadas):
    try:
        ws = obtener_o_crear_worksheet(nombre_pestana, columnas_esperadas)
        valores = ws.get_all_values()
        if not valores or len(valores) <= 1:
            return pd.DataFrame(columns=columnas_esperadas)
        encabezados = [str(h).strip() for h in valores[0]]
        filas = valores[1:]
        num_cols = len(encabezados)
        filas_norm = [
            f[:num_cols] + [""] * max(0, num_cols - len(f))
            for f in filas
        ]
        df = pd.DataFrame(filas_norm, columns=encabezados)

        hoy_live = datetime.now(pytz.timezone("America/Panama")).date()
        if nombre_pestana in PESTANAS_UNIDADES and not df.empty:
            if "FECHA_NACIMIENTO" in df.columns and "EDAD" in df.columns:
                df["EDAD"] = df["FECHA_NACIMIENTO"].apply(
                    lambda v: str(calcular_anios(parsear_fecha_simple(v), hoy_live))
                    if parsear_fecha_simple(v) else ""
                )
            if "FECHA_INGRESO" in df.columns and "ANOS_SERVICIOS" in df.columns:
                df["ANOS_SERVICIOS"] = df["FECHA_INGRESO"].apply(
                    lambda v: str(calcular_anios(parsear_fecha_simple(v), hoy_live))
                    if parsear_fecha_simple(v) else ""
                )
            if "HIJOS_M" in df.columns and "HIJAS_F" in df.columns and "TOTAL_HIJOS" in df.columns:
                df["TOTAL_HIJOS"] = [
                    str(calcular_hijos_fila(m, f))
                    for m, f in zip(df["HIJOS_M"], df["HIJAS_F"])
                ]
        elif nombre_pestana == PESTANA_NOVEDADES and not df.empty:
            for idx_r in range(len(df)):
                d_tot, d_rest, d_alerta = calcular_metricas_novedad_fila(
                    df.loc[idx_r, "FECHA_INICIO"],
                    df.loc[idx_r, "FECHA_FIN"],
                    df.loc[idx_r, "ESTADO_TRAMITE"],
                    hoy_live,
                )
                if d_tot != "":
                    df.loc[idx_r, "DIAS_TOTALES"] = d_tot
                if d_rest != "":
                    df.loc[idx_r, "DIAS_RESTANTES"] = d_rest
                df.loc[idx_r, "ALERTA_REINTEGRO"] = d_alerta
        return df
    except Exception as e:
        st.error(f"❌ Error al leer la pestaña `{nombre_pestana}`: {e}")
        return pd.DataFrame(columns=columnas_esperadas)

def leer_pestana_df(nombre_pestana, columnas_esperadas):
    df = _leer_pestana_df_raw(nombre_pestana, columnas_esperadas)
    return filtrar_df_por_centro_sesion(df, col_centro="ASIGNADO_CENTRO", es_jpt=(nombre_pestana == PESTANA_JUB_PRES_TRAS))

leer_pestana_df.clear = _leer_pestana_df_raw.clear

def mover_unidad_entre_pestanas(
    pestana_origen,
    pestana_destino,
    indice_df_origen,
    nuevo_estado_status,
    usuario_actual,
    timestamp_str,
    respaldo_mov="",
    obs_adicional="",
):
    if pestana_origen == pestana_destino:
        raise ValueError("La pestaña de origen y destino no pueden ser la misma.")

    ws_orig = obtener_o_crear_worksheet(pestana_origen, COLUMNAS_OFICIALES)
    ws_dest = obtener_o_crear_worksheet(pestana_destino, COLUMNAS_OFICIALES)

    todos_orig = ws_orig.get_all_values()
    if len(todos_orig) <= 1:
        raise ValueError(f"La pestaña `{pestana_origen}` no tiene registros.")

    encabezados = [str(h).strip() for h in todos_orig[0]]
    num_cols = len(COLUMNAS_OFICIALES)

    fila_sheet_num = indice_df_origen + 2
    if fila_sheet_num < 2 or fila_sheet_num > len(todos_orig):
        raise IndexError("No se encontró la fila seleccionada en la hoja de origen.")

    fila_cruda = todos_orig[fila_sheet_num - 1]
    fila_60 = fila_cruda[:num_cols] + [""] * max(0, num_cols - len(fila_cruda))

    mapa_cols = {col: idx for idx, col in enumerate(COLUMNAS_OFICIALES)}
    if encabezados != COLUMNAS_OFICIALES:
        dic_fila = {col: "" for col in COLUMNAS_OFICIALES}
        for c_idx, h_name in enumerate(encabezados):
            if h_name in dic_fila and c_idx < len(fila_cruda):
                dic_fila[h_name] = fila_cruda[c_idx]
        fila_60 = [dic_fila[c] for c in COLUMNAS_OFICIALES]

    estado_limpio = limpiar_valor(nuevo_estado_status)
    if estado_limpio:
        fila_60[mapa_cols["ESTADO_STATUS"]] = estado_limpio

    if limpiar_valor(respaldo_mov):
        prev_res = str(fila_60[mapa_cols["RES_OGD_ASIG"]]).strip()
        nuevo_res = limpiar_valor(respaldo_mov)
        fila_60[mapa_cols["RES_OGD_ASIG"]] = (
            f"{prev_res} | {nuevo_res}" if prev_res and nuevo_res not in prev_res else (nuevo_res or prev_res)
        )

    nota_mov = f"MOVIDO [{pestana_origen} -> {pestana_destino}] POR {limpiar_valor(usuario_actual)} ({timestamp_str})"
    if limpiar_valor(obs_adicional):
        nota_mov = f"{nota_mov} · {limpiar_valor(obs_adicional)}"

    obs_previa = str(fila_60[mapa_cols["OBSERVACION"]]).strip()
    fila_60[mapa_cols["OBSERVACION"]] = f"{obs_previa} | {nota_mov}" if obs_previa else nota_mov

    fila_dest_num = len(ws_dest.get_all_values()) + 1
    f_edad, f_serv, f_hijos = formulas_fila_personal(fila_dest_num)
    fila_60[mapa_cols["EDAD"]] = f_edad
    fila_60[mapa_cols["ANOS_SERVICIOS"]] = f_serv
    fila_60[mapa_cols["TOTAL_HIJOS"]] = f_hijos

    ws_dest.append_row(fila_60, value_input_option="USER_ENTERED")
    ws_orig.delete_rows(fila_sheet_num)

    if pestana_destino in PESTANAS_ORDENADAS_RANGO:
        ordenar_pestana_por_rango(pestana_destino)
    if pestana_origen in PESTANAS_ORDENADAS_RANGO:
        ordenar_pestana_por_rango(pestana_origen)

    leer_pestana_df.clear()

def convertir_df_a_excel(df, nombre_hoja="Datos"):
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=nombre_hoja[:31])
    return buffer.getvalue()

def es_placeholder_vacio(val):
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return True
    s = str(val).strip()
    if s == "" or s.upper() in ("NAN", "NAT", "NONE", "00:00:00", "SELECCIONAR"):
        return True
    if s.upper() in ("X", "XX", "XXX", "XXXX", "XXXXX", "XXXXXX", "********", "…"):
        return True
    if re.fullmatch(r"[xX*\-.\s…]+", s) and s.upper() not in ("XX", "X"):
        return True
    return False

def limpiar_valor(val):
    if es_placeholder_vacio(val):
        return ""
    if isinstance(val, (datetime, date, pd.Timestamp)):
        return val.strftime("%Y-%m-%d")
    s = re.sub(r"\s+", " ", str(val).strip())
    if re.fullmatch(r"\d+\.0", s):
        s = s[:-2]
    return s.upper()

def normalizar_centro_parte(val):
    s = limpiar_valor(val).replace("/", "")
    return s

def parsear_fecha_simple(val):
    if es_placeholder_vacio(val):
        return None
    if isinstance(val, (datetime, date, pd.Timestamp)):
        return val.date() if isinstance(val, datetime) else val
    s = str(val).strip()
    m_iso = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m_iso:
        try:
            return date(int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3)))
        except ValueError:
            pass
    dt = pd.to_datetime(s, errors="coerce", dayfirst=True)
    return dt.date() if pd.notna(dt) else None

def calcular_anios(fecha_ref, hoy):
    if not fecha_ref:
        return ""
    return hoy.year - fecha_ref.year - ((hoy.month, hoy.day) < (fecha_ref.month, fecha_ref.day))

def calcular_hijos_fila(m_val, f_val):
    m_txt = str(m_val).strip()
    f_txt = str(f_val).strip()
    if m_txt == "" and f_txt == "":
        return ""
    m_num = int(float(m_txt)) if re.fullmatch(r"\d+(\.\d+)?", m_txt) else 0
    f_num = int(float(f_txt)) if re.fullmatch(r"\d+(\.\d+)?", f_txt) else 0
    return m_num + f_num

def calcular_metricas_novedad_fila(f_ini_raw, f_fin_raw, estado_raw, hoy):
    f_ini = parsear_fecha_simple(f_ini_raw)
    f_fin = parsear_fecha_simple(f_fin_raw)

    dias_tot = str((f_fin - f_ini).days + 1) if (f_ini and f_fin and f_fin >= f_ini) else ""
    dias_rest = str(max(0, (f_fin - hoy).days)) if f_fin else ""
    alerta = calcular_alerta_reintegro(f_ini, f_fin, estado_raw, hoy)
    return dias_tot, dias_rest, alerta

def calcular_alerta_reintegro(fecha_inicio, fecha_fin, estado_tramite, hoy):
    est = limpiar_valor(estado_tramite)
    if est == "FINALIZADO":
        return "REINCORPORADO"
    if est == "ANULADO":
        return "ANULADO"
    if not fecha_fin:
        return ""

    fecha_reintegro = fecha_fin + timedelta(days=1)
    reintegro_str = fecha_reintegro.strftime("%Y-%m-%d")

    if fecha_fin < hoy:
        dias_atraso = (hoy - fecha_fin).days
        return f"VENCIDO ({dias_atraso} DÍA(S) DE ATRASO) · DEBE REINCORPORARSE EL {reintegro_str}"

    dias_restantes = (fecha_fin - hoy).days
    return f"DÍAS RESTANTES: {dias_restantes} · DEBE REINCORPORARSE EL {reintegro_str}"

def _norm_id_cruce(val):
    s = limpiar_valor(val)
    return re.sub(r"[\s\-]", "", s)

def buscar_novedad_activa_unidad(df_nov, cedula, posic, fecha_eval):
    if df_nov is None or df_nov.empty:
        return None
    ced_u = _norm_id_cruce(cedula)
    pos_u = _norm_id_cruce(posic)
    if not ced_u and not pos_u:
        return None

    for _, row_n in df_nov.iterrows():
        est_t = limpiar_valor(row_n.get("ESTADO_TRAMITE", ""))
        if est_t not in ("VIGENTE", "PRORROGADO"):
            continue
        ced_n = _norm_id_cruce(row_n.get("CEDULA", ""))
        pos_n = _norm_id_cruce(row_n.get("POSIC", ""))
        coincide = (ced_u and ced_n and ced_u == ced_n) or (pos_u and pos_n and pos_u == pos_n)
        if not coincide:
            continue

        f_ini = parsear_fecha_simple(row_n.get("FECHA_INICIO", ""))
        f_fin = parsear_fecha_simple(row_n.get("FECHA_FIN", ""))
        if f_ini and f_fin and f_ini <= fecha_eval <= f_fin:
            tipo_n = limpiar_valor(row_n.get("TIPO_NOVEDAD", "PERMISO"))
            subtipo_n = limpiar_valor(row_n.get("SUBTIPO_MOTIVO", ""))
            motivo_map = {
                "INCAPACIDAD": "INCAPACITADO",
                "PERMISO": "PERMISO",
                "LICENCIA": "LICENCIA",
            }
            if tipo_n == "VACACIONES":
                if "PENDIENTE" in subtipo_n:
                    motivo_res = "VAC. PENDIENTES"
                elif "PRESCRI" in subtipo_n or "MEDICA" in subtipo_n or "MÉDICA" in subtipo_n:
                    motivo_res = "VAC. X PRESCRI. MÉDICA"
                else:
                    motivo_res = "VAC. NORMALES"
            elif "ATENCI" in tipo_n or "ATM" in tipo_n:
                motivo_res = "ATM"
            elif "FSM" in tipo_n or "SIN MOTIVO" in tipo_n:
                motivo_res = "FSM"
            else:
                motivo_res = motivo_map.get(tipo_n, tipo_n or "PERMISO")

            return {
                "motivo_falta": motivo_res,
                "tipo_cruce": f"{tipo_n} VIGENTE ({subtipo_n})".strip(),
                "doc": limpiar_valor(row_n.get("NUM_DOCUMENTO_RESPALDO", "")),
                "obs": f"CRUZADO AUTOMÁTICAMENTE CON {limpiar_valor(row_n.get('ID_NOVEDAD', ''))}",
            }
    return None

def aplicar_cruce_novedades_parte_dia(df_dia, df_nov, fecha_eval_str):
    if df_dia is None or df_dia.empty:
        return df_dia, []

    fecha_eval = parsear_fecha_simple(fecha_eval_str)
    if not fecha_eval:
        return df_dia, []

    df_out = df_dia.copy()
    cambios_hoja = []

    for idx_r, row_p in df_out.iterrows():
        nov_hit = buscar_novedad_activa_unidad(
            df_nov,
            row_p.get("CEDULA", ""),
            row_p.get("POSIC", ""),
            fecha_eval,
        )

        asist_actual = limpiar_valor(row_p.get("ASISTENCIA_TURNO", ""))
        motivo_actual = limpiar_valor(row_p.get("MOTIVO_FALTA", ""))
        obs_actual = str(row_p.get("OBSERVACION", "")).strip()
        es_cruce_previo = (
            "CRUZADO AUTOMÁTICAMENTE" in obs_actual.upper()
            or "NOV-" in obs_actual.upper()
        )

        if nov_hit:
            nuevo_asist = "FALTO"
            nuevo_motivo = nov_hit["motivo_falta"]
            nuevo_cruce = nov_hit["tipo_cruce"]
            nuevo_doc = nov_hit["doc"] or limpiar_valor(row_p.get("DOCUMENTO_RESPALDO", ""))
            tag_cruce = f"CRUZADO AUTOMÁTICAMENTE CON NOVEDAD ({fecha_eval_str})"

            if (
                asist_actual != nuevo_asist
                or motivo_actual != nuevo_motivo
                or es_cruce_previo
            ):
                df_out.loc[idx_r, "ASISTENCIA_TURNO"] = nuevo_asist
                df_out.loc[idx_r, "MOTIVO_FALTA"] = nuevo_motivo
                df_out.loc[idx_r, "TIPO_NOVEDAD_CRUCE"] = nuevo_cruce
                df_out.loc[idx_r, "DOCUMENTO_RESPALDO"] = nuevo_doc
                if tag_cruce.upper() not in obs_actual.upper():
                    df_out.loc[idx_r, "OBSERVACION"] = (
                        f"{obs_actual} | {tag_cruce}" if obs_actual else tag_cruce
                    )

                if "_ROW_SHEET" in df_out.columns and str(row_p.get("_ROW_SHEET", "")).strip():
                    fila_21 = [str(df_out.loc[idx_r, c]) for c in COLUMNAS_PARTE_DIARIO]
                    cambios_hoja.append((int(row_p["_ROW_SHEET"]), fila_21))

        elif es_cruce_previo and asist_actual == "FALTO":
            obs_limpia = " | ".join(
                [
                    p.strip()
                    for p in obs_actual.split("|")
                    if "CRUZADO AUTOMÁTICAMENTE" not in p.upper() and "NOV-" not in p.upper()
                ]
            )
            df_out.loc[idx_r, "ASISTENCIA_TURNO"] = "PRESENTE"
            df_out.loc[idx_r, "MOTIVO_FALTA"] = "N/A"
            df_out.loc[idx_r, "TIPO_NOVEDAD_CRUCE"] = ""
            df_out.loc[idx_r, "OBSERVACION"] = obs_limpia

            if "_ROW_SHEET" in df_out.columns and str(row_p.get("_ROW_SHEET", "")).strip():
                fila_21 = [str(df_out.loc[idx_r, c]) for c in COLUMNAS_PARTE_DIARIO]
                cambios_hoja.append((int(row_p["_ROW_SHEET"]), fila_21))

    return df_out, cambios_hoja

TOPE_PERMISOS_LEY_DIAS = 15

def _centro_normalizado_seguro(val):
    raw = _dash_norm_txt(val)
    return DASH_MAPA_CENTROS.get(raw, raw.replace("/", ""))

def construir_cuadro_estadistico_15d(df_nov, df_san, fecha_desde=None, fecha_hasta=None, centro_filtro="TODOS"):
    def _en_rango(f_raw):
        f_dt = parsear_fecha_simple(f_raw)
        if not f_dt:
            return True
        if fecha_desde and f_dt < fecha_desde:
            return False
        if fecha_hasta and f_dt > fecha_hasta:
            return False
        return True

    centro_fijo = obtener_centro_restringido_sesion()
    centro_req = centro_fijo or (
        _centro_normalizado_seguro(centro_filtro)
        if centro_filtro and centro_filtro != "TODOS"
        else None
    )

    acum = {}

    def _asegurar(ced, pos, rango, nom, ape, centro):
        cen_n = _centro_normalizado_seguro(centro)
        if centro_req and cen_n != centro_req:
            return None
        clave = _norm_id_cruce(ced) or _norm_id_cruce(pos)
        if not clave:
            return None
        if clave not in acum:
            acum[clave] = {
                "ID / POSIC": limpiar_valor(pos) or limpiar_valor(ced),
                "RANGO": limpiar_valor(rango),
                "NOMBRE Y APELLIDO": " ".join(p for p in (limpiar_valor(nom), limpiar_valor(ape)) if p),
                "CÉDULA": limpiar_valor(ced),
                "CENTRO": cen_n,
                "DIAS_PERMISO": 0,
                "CASOS_INCAP": 0,
                "DIAS_INCAP": 0,
                "CASOS_ARRESTO": 0,
                "DIAS_ARRESTO": 0,
            }
        return acum[clave]

    if df_nov is not None and not df_nov.empty:
        for _, rn in df_nov.iterrows():
            if limpiar_valor(rn.get("ESTADO_TRAMITE", "")) == "ANULADO":
                continue
            if not _en_rango(rn.get("FECHA_INICIO", "")):
                continue
            rec = _asegurar(
                rn.get("CEDULA", ""), rn.get("POSIC", ""), rn.get("RANGO", ""),
                rn.get("NOMBRE", ""), rn.get("APELLIDO", ""), rn.get("ASIGNADO_CENTRO", ""),
            )
            if not rec:
                continue
            dias_raw = pd.to_numeric(rn.get("DIAS_TOTALES", 0), errors="coerce")
            dias = int(dias_raw) if pd.notna(dias_raw) and dias_raw > 0 else 0
            if dias == 0:
                fi = parsear_fecha_simple(rn.get("FECHA_INICIO", ""))
                ff = parsear_fecha_simple(rn.get("FECHA_FIN", ""))
                if fi and ff and ff >= fi:
                    dias = (ff - fi).days + 1
            tipo_n = limpiar_valor(rn.get("TIPO_NOVEDAD", ""))
            if tipo_n == "PERMISO":
                rec["DIAS_PERMISO"] += dias
            elif "INCAPAC" in tipo_n:
                rec["CASOS_INCAP"] += 1
                rec["DIAS_INCAP"] += dias

    if df_san is not None and not df_san.empty:
        for _, rs in df_san.iterrows():
            if limpiar_valor(rs.get("ESTADO_EXPEDIENTE", "")) == "ANULADO":
                continue
            if not _en_rango(rs.get("FECHA_HECHO_EMISION", "")):
                continue
            cat = limpiar_valor(rs.get("CATEGORIA_DOC", ""))
            if "ARRESTO" not in cat and "SANCI" not in cat:
                continue
            rec = _asegurar(
                rs.get("CEDULA", ""), rs.get("POSIC", ""), rs.get("RANGO", ""),
                rs.get("NOMBRE", ""), rs.get("APELLIDO", ""), rs.get("ASIGNADO_CENTRO", ""),
            )
            if not rec:
                continue
            dias_raw = pd.to_numeric(rs.get("DIAS_SANCION_ARRESTO", 0), errors="coerce")
            rec["CASOS_ARRESTO"] += 1
            rec["DIAS_ARRESTO"] += int(dias_raw) if pd.notna(dias_raw) and dias_raw > 0 else 0

    if not acum:
        return pd.DataFrame()

    filas = []
    for r in acum.values():
        rest = TOPE_PERMISOS_LEY_DIAS - r["DIAS_PERMISO"]
        if r["DIAS_PERMISO"] >= TOPE_PERMISOS_LEY_DIAS:
            alerta = "🚨 EXCEDIDO / EN TOPE (≥15D)"
        elif r["DIAS_PERMISO"] >= 10:
            alerta = "⚠️ POR VENCER (10-14D)"
        else:
            alerta = "✅ DENTRO DE LEY"
        filas.append({
            "ID / POSIC": r["ID / POSIC"],
            "RANGO": r["RANGO"],
            "NOMBRE Y APELLIDO": r["NOMBRE Y APELLIDO"],
            "CÉDULA": r["CÉDULA"],
            "CENTRO": r["CENTRO"],
            "DÍAS PERMISO (ACUM.)": r["DIAS_PERMISO"],
            "RESTANTE (TOPE 15D)": rest,
            "ALERTA 15D": alerta,
            "INCAPACIDADES (CASOS / DÍAS)": f"{r['CASOS_INCAP']} / {r['DIAS_INCAP']}",
            "ARRESTOS (CASOS / DÍAS)": f"{r['CASOS_ARRESTO']} / {r['DIAS_ARRESTO']}",
            "_DIAS_PERM": r["DIAS_PERMISO"],
            "_DIAS_ARR": r["DIAS_ARRESTO"],
            "_DIAS_INC": r["DIAS_INCAP"],
        })

    df_out = pd.DataFrame(filas).sort_values(
        by=["_DIAS_PERM", "_DIAS_ARR", "_DIAS_INC"],
        ascending=[False, False, False],
    )
    return df_out.drop(columns=["_DIAS_PERM", "_DIAS_ARR", "_DIAS_INC"]).reset_index(drop=True)


# --- 2. ESTADOS DE SESIÓN ---
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
if "rol_usuario" not in st.session_state:
    st.session_state.rol_usuario = "INVITADO"

# --- 3. PANTALLA DE LOGIN CON ESTILO NEÓN ---
def pantalla_login():
    st.markdown(
        """
        <div style='text-align: center; margin-bottom: 20px;'>
            <h1 style='color: #00d4ff; text-shadow: 0 0 15px #00d4ff; margin-bottom: 0px;'>🔐 RECURSOS HUMANOS - C.O.N</h1>
            <p style='color: #00d4ff; font-size: 16px; font-style: italic; margin-top: 5px;'>Desarrollado por: CABO 1RO ELMER RODRIGUEZ</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form("login_form"):
            user = st.text_input("👤 Usuario institucional").strip().upper()
            password = st.text_input("🔑 Contraseña", type="password").strip()

            submitted = st.form_submit_button("Iniciar Sesión", use_container_width=True)

            if submitted:
                usuarios_norm = obtener_usuarios_permitidos()
                roles_norm = {k.strip().upper(): v.strip().upper() for k, v in ROLES_USUARIOS.items()}

                if user in usuarios_norm and usuarios_norm[user] == password.upper():
                    rol_asignado = roles_norm.get(user, "INVITADO")
                    st.session_state.autenticado = True
                    st.session_state.usuario_actual = user
                    st.session_state.rol_usuario = rol_asignado
                    st.success(f"¡Bienvenido, {user} ({rol_asignado})!")
                    st.rerun()
                else:
                    st.error("❌ Usuario o contraseña incorrectos")


# --- 4. APLICACIÓN PRINCIPAL ---
if not st.session_state.autenticado:
    pantalla_login()
else:
    rol_actual = st.session_state.get("rol_usuario", "INVITADO")
    es_admin = rol_actual == "ADMINISTRADOR"

    st.markdown(
        '<p class="author">CENTRO DE OPERACIÓN NACIONAL - GESTIÓN DE PERSONAL - ENCARGADA: TENIENTE TANISHKA CONEY</p>',
        unsafe_allow_html=True,
    )

    lista_rangos = [
        "SELECCIONAR", "COMISIONADO", "SUBCOMISIONADO", "MAYOR", "CAPITÁN",
        "TENIENTE", "SUBTENIENTE", "SARGENTO 1º", "SARGENTO 2º", "CABO 1º",
        "CABO 2º", "AGENTE", "MNJ",
    ]
    lista_estamentos = ["SELECCIONAR", "P.N", "SENAFRONT", "SENAN", "MINSEG", "MNJ"]
    centro_fijo_sesion = obtener_centro_restringido_sesion()
    lista_centros = [centro_fijo_sesion] if centro_fijo_sesion else ["SELECCIONAR", "CON", "CORCOL", "COMCH", "COMDA", "COMAR", "COMSAM", "COMCHEP", "CEVIBO"]
    lista_centros_8 = [centro_fijo_sesion] if centro_fijo_sesion else ["CON", "CORCOL", "COMCH", "COMDA", "COMAR", "COMSAM", "COMCHEP", "CEVIBO"]

    lista_departamentos = [
        "SELECCIONAR", "DIRECCION", "SUPERVISORA ADM", "PLANEAMIENTO",
        "COOR. TECNOLOGICO", "OPERACIONES", "ESTADISTICA", "RECURSOS HUMANOS",
        "CLL-104", "VIDEO SEGURIDAD", "DESPACHO",
    ]
    lista_turnos = ["SELECCIONAR", "4X4", "5X2", "7X7", "20X20", "24X24", "ROTATIVO", "ADMINISTRATIVO"]
    lista_turnos_parte = [
        "DIURNO (06:00-18:00)",
        "NOCTURNO (18:00-06:00)",
        "ADMINISTRATIVO (08:00-16:00)",
    ]
    lista_motivos_falta = [
        "N/A", "PERMISO", "INCAPACITADO", "LICENCIA", "COMISIÓN",
        "ATENCIÓN MÉDICA", "HOSPITALIZADO", "VAC. NORMALES",
        "VAC. PENDIENTES", "VAC. X PRESCRI. MÉDICA", "FSM",
    ]
    lista_subtipos_vacaciones = [
        "VAC. NORMALES",
        "VAC. PENDIENTES",
        "VAC. X PRESCRI. MÉDICA",
    ]
    lista_sangre = ["SELECCIONAR", "A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
    lista_provincias = [
        "SELECCIONAR", "PANAMÁ", "PANAMÁ OESTE", "COLÓN", "CHIRIQUÍ", "VERAGUAS",
        "COCLÉ", "HERRERA", "LOS SANTOS", "BOCAS DEL TORO", "DARIÉN",
        "COMARCA NGÄBE-BUGLÉ", "COMARCA GUNA YALA", "COMARCA EMBERÁ-WOUNAAN",
    ]
    lista_estados = [
        "SELECCIONAR", "ACTIVO", "INACTIVO", "VACACIONES",
        "VACACION POR JUBILACION", "JUBILADO", "TRASLADADOS",
        "PRESTADO", "ASIGNADO", "PENSIONADO", "INCAPACITADO",
    ]
    lista_estado_civil = ["SELECCIONAR", "SOLTERO/A", "CASADO/A", "UNIDO/A", "DIVORCIADO/A", "VIUDO/A"]
    lista_si_no = ["NO", "SÍ"]
    lista_select_si_no = ["SELECCIONAR", "SÍ", "NO"]

    modulos_menu = [
        "📈 Dashboard Ejecutivo",
        "➕ Registro Individual",
        "🔄 Movimiento de Unidades",
        "🩺 Permisos, Incapacidades, Licencias y Vacaciones",
        "📋 Parte Diario de Personal",
        "📊 Consulta de Bases de Datos",
        "⚖️ Sanciones y Expediente",
        "🪪 Hoja Mecanizada",
        "💬 Chat Institucional",
    ]
    if es_admin:
        modulos_menu.append("🛠️ Módulo de Operación")

    with st.sidebar:
        st.write(
            f"👤 Usuario: **{st.session_state.get('usuario_actual', 'Admin')}** (`{rol_actual}`)"
        )

        st.subheader("🕒 Hora Actual")
        components.html(
            """
            <div id="reloj" style="font-size: 20px; font-weight: bold; color: #00ffff; text-shadow: 0 0 10px #00ffff;"></div>
            <script>
                function actualizarReloj() {
                    const ahora = new Date();
                    const opciones = { timeZone: 'America/Panama', hour12: false, hour: '2-digit', minute:'2-digit', second:'2-digit' };
                    document.getElementById('reloj').innerText = ahora.toLocaleTimeString('es-PA', opciones);
                }
                setInterval(actualizarReloj, 1000);
                actualizarReloj();
            </script>
            """,
            height=35,
        )

        st.divider()
        st.subheader("Módulos de Operación")
        rol_actual = st.session_state.get("rol_usuario", "INVITADO")
        opciones_menu_rol = modulos_habilitados_para_rol(rol_actual) or MODULOS_MENU
        modulo_activo = st.radio(
            "Seleccione un módulo:",
            opciones_menu_rol,
            index=0,
            label_visibility="collapsed",
        )

        st.divider()
        if st.button("Cerrar Sesión", use_container_width=True):
            st.session_state.autenticado = False
            st.session_state.rol_usuario = "INVITADO"
            st.rerun()

    tz_pa = pytz.timezone("America/Panama")
    ahora_pa = datetime.now(tz_pa)
    hoy_pa = ahora_pa.date()
    hora_actual_pa = ahora_pa.strftime("%H:%M")
    timestamp_actual = ahora_pa.strftime("%Y-%m-%d %H:%M:%S")

    if modulo_activo not in opciones_menu_rol:
        st.warning("Este módulo está DESHABILITADO para tu rol actual.")
        st.stop()

    if modulo_activo != "💬 Chat Institucional":
        df_chat_aviso = leer_chat_df()
        if not df_chat_aviso.empty:
            hoy_str_chat = hoy_pa.strftime("%Y-%m-%d")
            urg_hoy = df_chat_aviso[
                df_chat_aviso["TIMESTAMP"].astype(str).str.startswith(hoy_str_chat)
                & (df_chat_aviso["PRIORIDAD"].astype(str).str.upper() == "URGENTE")
            ]
            if not urg_hoy.empty:
                ult_urg = urg_hoy.iloc[-1]
                st.warning(
                    f"🚨 **AVISO URGENTE EN CHAT ({ult_urg['TIMESTAMP'][11:16]} · {ult_urg['USUARIO']}):** "
                    f"{ult_urg['MENSAJE']}"
                )

    # ==========================================
    # MÓDULO 0: DASHBOARD EJECUTIVO DINÁMICO (CON DESCARGA PDF EFECTIVO TOTAL)
    # ==========================================
    if modulo_activo == "📈 Dashboard Ejecutivo":
        col_dt1, col_dt2 = st.columns([5, 1])
        with col_dt1:
            st.markdown(
                "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>📈 DASHBOARD EJECUTIVO DE PERSONAL — CON-C5</h1>",
                unsafe_allow_html=True,
            )
        with col_dt2:
            st.write("")
            if st.button("🔄 Actualizar", use_container_width=True, key="btn_sync_dash_exec"):
                leer_pestana_df.clear()
                st.rerun()

        df_dash_recojo = leer_pestana_df(PESTANA_PERSONAL, COLUMNAS_OFICIALES)
        df_dash_agregadas = leer_pestana_df(PESTANA_AGREGADAS, COLUMNAS_OFICIALES)
        df_dash_jpt = leer_pestana_df(PESTANA_JUB_PRES_TRAS, COLUMNAS_OFICIALES)

        df_dash_base = _normalizar_base_dashboard(df_dash_recojo, df_dash_agregadas)
        df_dash_jub = _normalizar_vacaciones_jubilacion(df_dash_jpt)

        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.caption(
            f"Cálculo dinámico automático en vivo (`{timestamp_actual}` · Hora de Panamá) consolidando "
            "**`Plan_de_Recojo`**, **`Unidades_Agregadas`** y **`Vac.Jubilacion_U.Prestados_U.Trasladados`** "
            "(ítem exclusivo: `VACACION POR JUBILACION`)."
        )

        dash_centros_disp = [centro_fijo_sesion] if centro_fijo_sesion else DASH_CENTROS_OFICIALES

        cf1, cf2 = st.columns(2)
        with cf1:
            if centro_fijo_sesion:
                centros_sel_dash = st.multiselect(
                    "🏢 Centro Asignado:",
                    options=dash_centros_disp,
                    default=dash_centros_disp,
                    disabled=True,
                    key="dash_exec_centros_lock",
                )
            else:
                centros_sel_dash = st.multiselect(
                    "🏢 Filtrar por Centro:",
                    options=dash_centros_disp,
                    default=[],
                    placeholder="Todos los centros (clic para elegir)...",
                    key="dash_exec_centros",
                )
        with cf2:
            estamentos_sel_dash = st.multiselect(
                "🛡️ Filtrar por Estamento:",
                options=DASH_ESTAMENTOS_OFICIALES,
                default=[],
                placeholder="Todos los estamentos (clic para elegir)...",
                key="dash_exec_estamentos",
            )

        centros_activos = centros_sel_dash if centros_sel_dash else dash_centros_disp
        estamentos_activos = estamentos_sel_dash if estamentos_sel_dash else DASH_ESTAMENTOS_OFICIALES

        df_dash_f = df_dash_base[
            df_dash_base["CENTRO_NORM"].isin(centros_activos)
            & df_dash_base["ESTAMENTO_NORM"].isin(estamentos_activos)
        ].copy()

        df_jub_f = df_dash_jub[
            df_dash_jub["CENTRO_NORM"].isin(centros_activos)
            & df_dash_jub["ESTAMENTO_NORM"].isin(estamentos_activos)
        ].copy()

        rows_dist = []
        for centro in centros_activos:
            sub_c = df_dash_f[df_dash_f["CENTRO_NORM"] == centro]
            fila = {"ESTAMENTO / CENTRO": centro}
            for est in estamentos_activos:
                fila[est] = int((sub_c["ESTAMENTO_NORM"] == est).sum())
            fila["TOTAL"] = sum(fila[e] for e in estamentos_activos)
            rows_dist.append(fila)

        tot_vert_dist = {"ESTAMENTO / CENTRO": "TOTAL VERTICAL"}
        for col_name in estamentos_activos + ["TOTAL"]:
            tot_vert_dist[col_name] = sum(r[col_name] for r in rows_dist)
        rows_dist.append(tot_vert_dist)
        df_dist = pd.DataFrame(rows_dist)

        rows_op = []
        for centro in centros_activos:
            sub_c = df_dash_f[df_dash_f["CENTRO_NORM"] == centro]
            es_civil = sub_c["ESTAMENTO_NORM"].isin(["MNJ", "MINSEG"])
            op_cnt = int(((sub_c["OPERAT_NORM"] == "OPERATIVO") & (~es_civil)).sum())
            noop_cnt = int(((sub_c["OPERAT_NORM"] == "NO OPERATIVO") & (~es_civil)).sum())
            acomp_cnt = int((sub_c["OPERAT_NORM"].str.contains("A.COMP", na=False) & (~es_civil)).sum())
            drp_cnt = int((sub_c["OPERAT_NORM"].str.contains("DRP", na=False) & (~es_civil)).sum())
            minseg_mnj_cnt = int(es_civil.sum())

            rows_op.append({
                "CENTRO": centro,
                "OPERATIVO": op_cnt,
                "NO OPERATIVO": noop_cnt,
                "ORDENES A.COMP": acomp_cnt,
                "ORDENES DRP": drp_cnt,
                "MINSEG / MNJ": minseg_mnj_cnt,
                "TOTAL": op_cnt + noop_cnt + acomp_cnt + drp_cnt + minseg_mnj_cnt,
            })

        cols_op_num = ["OPERATIVO", "NO OPERATIVO", "ORDENES A.COMP", "ORDENES DRP", "MINSEG / MNJ", "TOTAL"]
        tot_vert_op = {"CENTRO": "TOTAL VERTICAL"}
        for col_name in cols_op_num:
            tot_vert_op[col_name] = sum(r[col_name] for r in rows_op)
        rows_op.append(tot_vert_op)
        df_op = pd.DataFrame(rows_op)

        instituciones_jub = [e for e in DASH_ESTAMENTOS_JUBILACION if e in estamentos_activos]
        rows_jub = []
        for inst in instituciones_jub:
            sub_i = df_jub_f[df_jub_f["ESTAMENTO_NORM"] == inst]
            fila_j = {"INSTITUCIÓN / ESTAMENTO": inst}
            for centro in centros_activos:
                fila_j[centro] = int((sub_i["CENTRO_NORM"] == centro).sum())
            fila_j["TOTAL"] = sum(fila_j[c] for c in centros_activos)
            rows_jub.append(fila_j)

        tot_vert_jub = {"INSTITUCIÓN / ESTAMENTO": "TOTAL"}
        for col_name in centros_activos + ["TOTAL"]:
            tot_vert_jub[col_name] = sum(r[col_name] for r in rows_jub)
        rows_jub.append(tot_vert_jub)
        df_jub_tabla = pd.DataFrame(rows_jub)

        total_activo = int(tot_vert_dist["TOTAL"])
        operativo_total = int(tot_vert_op["OPERATIVO"])
        no_op_ordenes = int(tot_vert_op["NO OPERATIVO"] + tot_vert_op["ORDENES A.COMP"] + tot_vert_op["ORDENES DRP"])
        uniformados = sum(
            tot_vert_dist.get(e, 0) for e in ("PNP", "SENAN", "SENAFRONT") if e in tot_vert_dist
        )
        personal_civil = int(tot_vert_op["MINSEG / MNJ"])
        total_vac_jubilacion = int(tot_vert_jub["TOTAL"])

        dk1, dk2, dk3, dk4, dk5, dk6 = st.columns(6)
        dk1.metric("Total Efectivo Activo", f"{total_activo:,}")
        dk2.metric("Personal Operativo", f"{operativo_total:,}")
        dk3.metric("No Operativo / Órdenes", f"{no_op_ordenes:,}")
        dk4.metric("Uniformados", f"{uniformados:,}")
        dk5.metric("Personal Civil", f"{personal_civil:,}")
        dk6.metric("Vac. por Jubilación", f"{total_vac_jubilacion:,}")

        st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

        col_d_izq, col_d_der = st.columns([1.15, 1.35])
        with col_d_izq:
            st.markdown("<h3 style='color: #00ffff;'>🏢 Distribución por Centros y Estamentos</h3>", unsafe_allow_html=True)
            st.dataframe(df_dist, use_container_width=True, hide_index=True)

        with col_d_der:
            st.markdown("<h3 style='color: #00ffff;'>⚡ Parte de Operatividad por Centro</h3>", unsafe_allow_html=True)
            st.dataframe(df_op, use_container_width=True, hide_index=True)

        st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

        st.markdown(
            "<h3 style='color: #00ffff;'>🏖️ Vacaciones por Jubilación (Solo Ítem: VACACION POR JUBILACION)</h3>",
            unsafe_allow_html=True,
        )
        st.dataframe(df_jub_tabla, use_container_width=True, hide_index=True)

        st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

        st.markdown("<h3 style='color: #00ffff;'>🎖️ Total de Unidades por Rango y Centros</h3>", unsafe_allow_html=True)
        rows_rango = []
        for rango in DASH_RANGOS_OFICIALES:
            sub_r = df_dash_f[df_dash_f["RANGO_NORM"] == rango]
            fila_r = {"RANGO / CENTRO": rango}
            for centro in centros_activos:
                fila_r[centro] = int((sub_r["CENTRO_NORM"] == centro).sum())
            fila_r["TOTAL"] = sum(fila_r[c] for c in centros_activos)
            rows_rango.append(fila_r)

        tot_vert_rango = {"RANGO / CENTRO": "TOTAL VERTICAL"}
        for col_name in centros_activos + ["TOTAL"]:
            tot_vert_rango[col_name] = sum(r[col_name] for r in rows_rango)
        rows_rango.append(tot_vert_rango)
        df_rango = pd.DataFrame(rows_rango)

        st.dataframe(df_rango, use_container_width=True, hide_index=True)

        pdf_dash_bytes = generar_pdf_dashboard_ejecutivo(
            usuario_emite=st.session_state.get("usuario_actual", "ADMINISTRADOR"),
            timestamp_str=timestamp_actual,
            filtro_txt=(
                f"Centros: {', '.join(centros_sel_dash) if centros_sel_dash else 'TODOS'} | "
                f"Estamentos: {', '.join(estamentos_sel_dash) if estamentos_sel_dash else 'TODOS'}"
            ),
            kpis_dash={
                "activo": f"{total_activo:,}",
                "operativo": f"{operativo_total:,}",
                "no_op_ord": f"{no_op_ordenes:,}",
                "uniformados": f"{uniformados:,}",
                "civil": f"{personal_civil:,}",
                "vac_jub": f"{total_vac_jubilacion:,}",
            },
            df_dist_p=df_dist,
            df_op_p=df_op,
            df_jub_p=df_jub_tabla,
            df_rango_p=df_rango,
        )
        st.download_button(
            label="🖨️ Descargar PDF Dashboard (Efectivo Total)",
            data=pdf_dash_bytes,
            file_name=f"Dashboard_Efectivo_Total_CON_{hoy_pa.strftime('%Y-%m-%d')}.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="dl_pdf_dash_exec",
        )

        st.markdown("</div>", unsafe_allow_html=True)


    # ==========================================
    # MÓDULO 1: NUEVO REGISTRO INDIVIDUAL
    # ==========================================
    elif modulo_activo == "➕ Registro Individual":
        st.markdown(
            "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>➕ NUEVO REGISTRO DE PERSONAL</h1>",
            unsafe_allow_html=True,
        )

        with st.form("form_nuevo_registro_excel", clear_on_submit=True):
            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "📋 1. DATOS PERSONALES",
                "📍 2. FUNCIONES GENERALES",
                "⚡ 3. OPERATIVIDAD",
                "🏡 4. RESIDENCIAL / ACADÉMICO",
                "🎽 5. TALLAS",
            ])

            with tab1:
                st.markdown("<h3 style='color: #00d4ff; margin-bottom: 20px;'>Información Personal</h3>", unsafe_allow_html=True)
                c1, c2, c3, c4, c5 = st.columns(5)
                rango = c1.selectbox("RANGO *", lista_rangos)
                posic = c2.text_input("POSIC")
                placa_metalica = c3.text_input("Nº PLACA METÁLICA")
                nombre = c4.text_input("NOMBRE *")
                apellido = c5.text_input("APELLIDO *")

                c6, c7, c8, c9, c10 = st.columns(5)
                cedula = c6.text_input("Nº CÉDULA *")
                fecha_naci = c7.date_input("FECHA DE NACIMIENTO", value=date(1990, 1, 1), min_value=date(1950, 1, 1), max_value=hoy_pa)
                genero = c8.selectbox("GÉNERO", ["SELECCIONAR", "M", "F"])
                telefono_personal = c9.text_input("TELÉFONO PERSONAL")
                estamento = c10.selectbox("ESTAMENTO", lista_estamentos)

                c11, c12, c13 = st.columns(3)
                num_promocion = c11.text_input("Nº PROMOCIÓN")
                descripcion_promo = c12.text_input("DESCRIPCIÓN PROMOCIÓN")
                fecha_ingreso = c13.date_input("FECHA DE INGRESO", value=date(2015, 1, 1), min_value=date(1980, 1, 1), max_value=hoy_pa)

            with tab2:
                st.markdown("<h3 style='color: #00d4ff; margin-bottom: 20px;'>Funciones y Asignaciones</h3>", unsafe_allow_html=True)
                f1, f2, f3, f4, f5 = st.columns(5)
                res_ogd = f1.text_input("RES. OGD. ASIG. AL CENTRO")
                asig_trasl = f2.text_input("ASIG. TRASLADO")
                direc_depen = f3.text_input("DIREC, DEPEN O A. POLICIALES")
                asignado_centro = f4.selectbox("ASIGNADO A (CENTRO)", lista_centros)
                u_centro_asignado = f5.text_input("U. DEL CENTRO ASIGNADO")

                f6, f7, f8, f9, f10 = st.columns(5)
                departamento = f6.selectbox("DEPARTAMENTO", lista_departamentos)
                turno = f7.selectbox("TURNO", lista_turnos)
                grupo = f8.text_input("GRUPO")
                funcion = f9.text_input("FUNCIÓN")
                estado_status = f10.selectbox("ESTADO O STATUS", lista_estados)

            with tab3:
                st.markdown("<h3 style='color: #00d4ff; margin-bottom: 20px;'>Tipo de Operatividad y Diagnóstico Médico</h3>", unsafe_allow_html=True)
                o1, o2, o3, o4, o5 = st.columns(5)
                operat_no_operat = o1.selectbox("ESTATUS OPERAT.", ["SELECCIONAR", "OPERATIVO", "NO OPERATIVO"])
                perm_temp = o2.selectbox("PERM./TEMP.", ["SELECCIONAR", "PERM", "TEMP"])
                condicion = o3.text_input("CONDICIÓN")
                apto_no_apto = o4.selectbox("APTO - NO APTO", ["SELECCIONAR", "APTO", "NO APTO"])
                nivel_salud = o5.text_input("NIVEL")

                o6, o7, o8, o9, o10 = st.columns(5)
                observacion = o6.text_input("OBSERVACIÓN")
                cert_buena_salud = o7.selectbox("CERT. BUENA SALUD ACT.", lista_select_si_no)
                tiene_diagnostico = o8.checkbox("¿Registrar fechas médicas?")
                fecha_diagnostico = o9.date_input("FECHA DIAGNÓSTICO", value=hoy_pa)
                f_prox_evaluacion = o10.date_input("F. PROX. EVALUACIÓN", value=hoy_pa)

                o11, o12, _ = st.columns([2, 1, 2])
                salud_ocupacional = o11.text_input("SALUD OCUPACIONAL")
                pensionado_opt = o12.selectbox("PENSIONADO", lista_si_no)

            with tab4:
                st.markdown("<h3 style='color: #00d4ff; margin-bottom: 20px;'>Información Residencial, Familiar y Académica</h3>", unsafe_allow_html=True)
                r1, r2, r3, r4, r5 = st.columns(5)
                provincia = r1.selectbox("PROVINCIA", lista_provincias)
                distrito = r2.text_input("DISTRITO")
                corregimiento = r3.text_input("CORREGIMIENTO")
                lugar = r4.text_input("LUGAR")
                tipo_sangre = r5.selectbox("TIPO DE SANGRE", lista_sangre)

                r6, r7, r8, r9, r10 = st.columns(5)
                nombre_familiar = r6.text_input("NOMBRE (EMERGENCIA)")
                parentesco = r7.text_input("PARENTESCO")
                telefono_familiar = r8.text_input("TELÉFONO (EMERGENCIA)")
                estado_civil = r9.selectbox("ESTADO CIVIL", lista_estado_civil)
                donante_sangre = r10.selectbox("DONANTE DE SANGRE", lista_si_no)

                r11, r12, r13, r14 = st.columns(4)
                secundaria = r11.text_input("SECUNDARIA")
                universidad = r12.text_input("UNIVERSIDAD")
                hijos_m = r13.number_input("HIJOS M", min_value=0, step=1)
                hijas_f = r14.number_input("HIJAS F", min_value=0, step=1)

            with tab5:
                st.markdown("<h3 style='color: #00d4ff; margin-bottom: 20px;'>Tallas de Uniforme y Equipamiento</h3>", unsafe_allow_html=True)
                t1, t2, t3, t4, t5 = st.columns(5)
                talla_camisa = t1.text_input("CAMISA")
                talla_pantalon = t2.text_input("PANTALÓN")
                talla_sueter = t3.text_input("SUÉTER")
                talla_botas = t4.text_input("BOTAS")
                talla_zapatos = t5.text_input("ZAPATOS")

                t6, t7, _ = st.columns([1, 1, 3])
                talla_quepi = t6.text_input("QUÉPI")
                talla_correa = t7.text_input("CORREA")

                st.markdown("<hr style='border:1px dashed #00d4ff; margin-top: 30px;'>", unsafe_allow_html=True)
                submitted_excel = st.form_submit_button("💾 Guardar Registro Oficial de Personal", use_container_width=True)

                if submitted_excel:
                    if not nombre.strip() or not apellido.strip() or not cedula.strip() or rango == "SELECCIONAR":
                        st.error("❌ Complete los campos obligatorios de la Pestaña 1 (Rango, Nombre, Apellido y Cédula).")
                    else:
                        try:
                            hoja_bd = obtener_o_crear_worksheet(PESTANA_PERSONAL, COLUMNAS_OFICIALES)
                            siguiente_fila = len(hoja_bd.get_all_values()) + 1
                            f_edad_dyn, f_serv_dyn, f_hijos_dyn = formulas_fila_personal(siguiente_fila)

                            usuario_reg = st.session_state.get("usuario_actual", "DESCONOCIDO")
                            f_diag_str = str(fecha_diagnostico) if tiene_diagnostico else ""
                            f_eval_str = str(f_prox_evaluacion) if tiene_diagnostico else ""

                            nueva_fila = [
                                timestamp_actual,
                                limpiar_valor(usuario_reg),
                                limpiar_valor(rango),
                                limpiar_valor(posic),
                                limpiar_valor(placa_metalica),
                                limpiar_valor(nombre),
                                limpiar_valor(apellido),
                                limpiar_valor(cedula),
                                str(fecha_naci),
                                f_edad_dyn,
                                limpiar_valor(genero),
                                limpiar_valor(telefono_personal),
                                limpiar_valor(estamento),
                                limpiar_valor(num_promocion),
                                limpiar_valor(descripcion_promo),
                                str(fecha_ingreso),
                                f_serv_dyn,
                                limpiar_valor(res_ogd),
                                limpiar_valor(asig_trasl),
                                limpiar_valor(direc_depen),
                                limpiar_valor(asignado_centro),
                                limpiar_valor(u_centro_asignado),
                                limpiar_valor(departamento),
                                limpiar_valor(turno),
                                limpiar_valor(grupo),
                                limpiar_valor(funcion),
                                limpiar_valor(estado_status),
                                limpiar_valor(operat_no_operat),
                                limpiar_valor(perm_temp),
                                limpiar_valor(condicion),
                                limpiar_valor(apto_no_apto),
                                limpiar_valor(nivel_salud),
                                limpiar_valor(observacion),
                                limpiar_valor(cert_buena_salud),
                                f_diag_str,
                                f_eval_str,
                                limpiar_valor(salud_ocupacional),
                                limpiar_valor(pensionado_opt),
                                limpiar_valor(provincia),
                                limpiar_valor(distrito),
                                limpiar_valor(corregimiento),
                                limpiar_valor(lugar),
                                limpiar_valor(tipo_sangre),
                                limpiar_valor(nombre_familiar),
                                limpiar_valor(parentesco),
                                limpiar_valor(telefono_familiar),
                                limpiar_valor(estado_civil),
                                limpiar_valor(donante_sangre),
                                limpiar_valor(secundaria),
                                limpiar_valor(universidad),
                                int(hijos_m) if int(hijos_m) > 0 else "",
                                int(hijas_f) if int(hijas_f) > 0 else "",
                                f_hijos_dyn,
                                limpiar_valor(talla_camisa),
                                limpiar_valor(talla_pantalon),
                                limpiar_valor(talla_sueter),
                                limpiar_valor(talla_botas),
                                limpiar_valor(talla_zapatos),
                                limpiar_valor(talla_quepi),
                                limpiar_valor(talla_correa),
                            ]

                            hoja_bd.append_row(nueva_fila, value_input_option="USER_ENTERED")
                            ordenar_pestana_por_rango(PESTANA_PERSONAL)
                            leer_pestana_df.clear()

                            st.success(f"✔️ El elemento {limpiar_valor(rango)} {limpiar_valor(nombre)} {limpiar_valor(apellido)} con cédula {limpiar_valor(cedula)} ha sido registrado y ordenado jerárquicamente.")
                        except Exception as e:
                            st.error(f"❌ Ocurrió un error al guardar en la base de datos: {e}")

    # ==========================================
    # MÓDULO 2: MOVIMIENTO DINÁMICO DE UNIDADES ENTRE PESTAÑAS
    # ==========================================
    elif modulo_activo == "🔄 Movimiento de Unidades":
        st.markdown(
            "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>🔄 MOVIMIENTO DINÁMICO DE UNIDADES</h1>",
            unsafe_allow_html=True,
        )

        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.write(
            "Mueve unidades entre **`Plan_de_Recojo`**, **`Unidades_Agregadas`** y "
            "**`Vac.Jubilacion_U.Prestados_U.Trasladados`**. Cada vez que ingresa o retorna una unidad a "
            "**`Plan_de_Recojo`** o **`Unidades_Agregadas`**, la hoja se reordena automáticamente por **jerarquía de RANGO + POSIC**."
        )

        m_col1, m_col2 = st.columns(2)
        pestana_origen_sel = m_col1.selectbox(
            "1. Pestaña de Origen (donde está actualmente la unidad):",
            PESTANAS_UNIDADES,
            key="mov_origen",
        )

        destinos_posibles = [p for p in PESTANAS_UNIDADES if p != pestana_origen_sel]
        idx_dest_def = 0
        if pestana_origen_sel != PESTANA_JUB_PRES_TRAS and PESTANA_JUB_PRES_TRAS in destinos_posibles:
            idx_dest_def = destinos_posibles.index(PESTANA_JUB_PRES_TRAS)
        elif PESTANA_PERSONAL in destinos_posibles:
            idx_dest_def = destinos_posibles.index(PESTANA_PERSONAL)

        pestana_destino_sel = m_col2.selectbox(
            "2. Pestaña de Destino (a dónde pasará la unidad):",
            destinos_posibles,
            index=idx_dest_def,
            key="mov_destino",
        )

        df_origen_mov = leer_pestana_df(pestana_origen_sel, COLUMNAS_OFICIALES)

        if df_origen_mov.empty:
            st.warning(f"⚠️ La pestaña **`{pestana_origen_sel}`** no tiene registros disponibles.")
        else:
            filtro_busq_mov = st.text_input(
                "3. Ingresa Posición, Cédula, Nombre o Apellido de la unidad a mover (y presiona Enter):",
                placeholder="Ej.: 28089 o 4-778-277",
                key="mov_buscar",
            ).strip().upper()

            if not filtro_busq_mov:
                st.info(
                    "🔒 Por seguridad no se selecciona ninguna unidad por defecto. "
                    "Escribe la **Posición, Cédula, Nombre o Apellido** para buscar la unidad exacta que deseas mover."
                )
            else:
                mask_m = (
                    df_origen_mov["CEDULA"].str.upper().str.contains(filtro_busq_mov, na=False, regex=False)
                    | df_origen_mov["NOMBRE"].str.upper().str.contains(filtro_busq_mov, na=False, regex=False)
                    | df_origen_mov["APELLIDO"].str.upper().str.contains(filtro_busq_mov, na=False, regex=False)
                    | df_origen_mov["POSIC"].str.upper().str.contains(filtro_busq_mov, na=False, regex=False)
                )
                df_candidatos = df_origen_mov[mask_m]

                if df_candidatos.empty:
                    st.warning("⚠️ No se encontraron unidades con ese criterio en la pestaña de origen seleccionada.")
                else:
                    opciones_indices = [None] + list(df_candidatos.index)
                    unidad_idx = st.selectbox(
                        f"4. Confirma y selecciona la unidad exacta a mover ({len(df_candidatos)} coincidencia(s)):",
                        opciones_indices,
                        index=0,
                        format_func=lambda idx: (
                            "-- Selecciona la unidad exacta a mover --"
                            if idx is None
                            else (
                                f"{df_origen_mov.loc[idx, 'RANGO']} | POSIC: {df_origen_mov.loc[idx, 'POSIC']} | "
                                f"{df_origen_mov.loc[idx, 'NOMBRE']} {df_origen_mov.loc[idx, 'APELLIDO']} | "
                                f"CÉD: {df_origen_mov.loc[idx, 'CEDULA']} | "
                                f"ESTADO: {df_origen_mov.loc[idx, 'ESTADO_STATUS']}"
                            )
                        ),
                        key=f"mov_unidad_sel_{pestana_origen_sel}_{filtro_busq_mov}",
                    )

                    if unidad_idx is not None:
                        fila_sel = df_origen_mov.loc[unidad_idx]
                        st.markdown("**Vista previa de la unidad seleccionada:**")
                        st.dataframe(
                            pd.DataFrame([fila_sel[["RANGO", "POSIC", "NOMBRE", "APELLIDO", "CEDULA", "ESTAMENTO", "ASIGNADO_CENTRO", "DEPARTAMENTO", "ESTADO_STATUS"]]]),
                            use_container_width=True,
                            hide_index=True,
                        )

                        if pestana_destino_sel == PESTANA_JUB_PRES_TRAS:
                            estados_sugeridos = ["VACACION POR JUBILACION", "JUBILADO", "TRASLADADOS", "PRESTADO", "ASIGNADO"]
                        else:
                            estados_sugeridos = ["ACTIVO", "ASIGNADO", "TRASLADADOS", "PRESTADO", "VACACIONES"]

                        d_col1, d_col2, d_col3 = st.columns(3)
                        estado_nuevo = d_col1.selectbox(
                            "5. Nuevo ESTADO_STATUS al mover:",
                            estados_sugeridos,
                            key="mov_nuevo_estado",
                        )
                        respaldo_doc = d_col2.text_input(
                            "Resolución / OGD / Respaldo (opcional):",
                            key="mov_respaldo",
                        )
                        nota_mov = d_col3.text_input(
                            "Motivo / Observación del movimiento (opcional):",
                            key="mov_obs",
                        )

                        if st.button(
                            f"🔄 Mover a {pestana_destino_sel} y quitar de {pestana_origen_sel}",
                            use_container_width=True,
                        ):
                            try:
                                mover_unidad_entre_pestanas(
                                    pestana_origen=pestana_origen_sel,
                                    pestana_destino=pestana_destino_sel,
                                    indice_df_origen=int(unidad_idx),
                                    nuevo_estado_status=estado_nuevo,
                                    usuario_actual=st.session_state.get("usuario_actual", "ADMINISTRADOR"),
                                    timestamp_str=timestamp_actual,
                                    respaldo_mov=respaldo_doc,
                                    obs_adicional=nota_mov,
                                )
                                st.success(
                                    f"✔️ Unidad **{fila_sel['NOMBRE']} {fila_sel['APELLIDO']}** (Cédula: `{fila_sel['CEDULA']}`) "
                                    f"movida de **`{pestana_origen_sel}`** a **`{pestana_destino_sel}`** con estado **`{estado_nuevo}`**."
                                )
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Error al mover la unidad: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

    # ==========================================
    # MÓDULO 3: PERMISOS, INCAPACIDADES, LICENCIAS Y VACACIONES
    # ==========================================
    elif modulo_activo == "🩺 Permisos, Incapacidades, Licencias y Vacaciones":
        st.markdown(
            "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>🩺 CONTROL DE PERMISOS, INCAPACIDADES, LICENCIAS Y VACACIONES</h1>",
            unsafe_allow_html=True,
        )

        if "nov_form_reset" not in st.session_state:
            st.session_state.nov_form_reset = 0
        nov_reset_n = st.session_state.nov_form_reset

        if st.session_state.get("nov_msg_ok"):
            st.success(st.session_state.pop("nov_msg_ok"))

        df_nov_live = leer_pestana_df(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
        if not df_nov_live.empty:
            vigentes_df = df_nov_live[
                df_nov_live["ESTADO_TRAMITE"].str.upper().isin(["VIGENTE", "PRORROGADO"])
            ].copy()

            if not vigentes_df.empty:
                st.markdown('<div class="neon-card">', unsafe_allow_html=True)
                st.markdown(
                    "<h3 style='color: #00ffff; margin-top: 0;'>🔔 ALERTAS AUTOMÁTICAS DE REINCORPORACIÓN Y DÍAS TRANSCURRIDOS</h3>",
                    unsafe_allow_html=True,
                )
                for _, r_v in vigentes_df.iterrows():
                    f_ini_v = parsear_fecha_simple(r_v.get("FECHA_INICIO", ""))
                    f_fin_v = parsear_fecha_simple(r_v.get("FECHA_FIN", ""))
                    msg_alerta = calcular_alerta_reintegro(
                        f_ini_v, f_fin_v, r_v.get("ESTADO_TRAMITE", ""), hoy_pa
                    )
                    etiqueta_unidad = (
                        f"**{r_v.get('ID_NOVEDAD', '')}** | {r_v.get('RANGO', '')} "
                        f"**{r_v.get('NOMBRE', '')} {r_v.get('APELLIDO', '')}** "
                        f"(Céd: `{r_v.get('CEDULA', '')}` · {r_v.get('ASIGNADO_CENTRO', '')}) — "
                        f"**{r_v.get('TIPO_NOVEDAD', '')}**: {msg_alerta}"
                    )
                    if "VENCIDO" in msg_alerta:
                        st.error(f"🚨 {etiqueta_unidad}")
                    elif "PRÓXIMO A REINCORPORAR" in msg_alerta:
                        st.warning(f"⚠️ {etiqueta_unidad}")
                    else:
                        st.info(f"📅 {etiqueta_unidad}")
                st.markdown("</div>", unsafe_allow_html=True)
                st.write("")

        def _opciones_y_indice_nov(lista_base, valor_raw, mapa_norm=None):
            val = limpiar_valor(valor_raw)
            if not val:
                return list(lista_base), 0
            if mapa_norm:
                val = mapa_norm.get(val, val)
            for i_opt, opt in enumerate(lista_base):
                if limpiar_valor(opt) == val:
                    return list(lista_base), i_opt
            lista_ext = [lista_base[0], val] + list(lista_base[1:])
            return lista_ext, 1

        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown(
            "<h3 style='color: #00ffff; margin-top: 0;'>🔎 Buscar Unidad por Posición o Cédula (Autocompletar)</h3>",
            unsafe_allow_html=True,
        )
        busq_nov_auto = st.text_input(
            "Ingresa la POSICIÓN o CÉDULA de la unidad y presiona Enter para cargar sus datos automáticamente:",
            placeholder="Ej.: 28089 o 4-778-277",
            key=f"nov_auto_buscar_{nov_reset_n}",
        ).strip().upper()

        unidad_auto = None
        id_match_nov = "manual"

        if busq_nov_auto:
            frames_busq = []
            for p_src in (PESTANA_PERSONAL, PESTANA_AGREGADAS, PESTANA_JUB_PRES_TRAS):
                df_tmp = leer_pestana_df(p_src, COLUMNAS_OFICIALES)
                if not df_tmp.empty:
                    df_tmp = df_tmp.copy()
                    df_tmp["_ORIGEN_HOJA"] = p_src
                    frames_busq.append(df_tmp)

            if frames_busq:
                df_busq_all = pd.concat(frames_busq, ignore_index=True)
                pos_norm = df_busq_all["POSIC"].apply(limpiar_valor)
                ced_norm = df_busq_all["CEDULA"].apply(limpiar_valor)

                df_hits = df_busq_all[(pos_norm == busq_nov_auto) | (ced_norm == busq_nov_auto)]
                if df_hits.empty:
                    df_hits = df_busq_all[
                        pos_norm.str.contains(busq_nov_auto, na=False, regex=False)
                        | ced_norm.str.contains(busq_nov_auto, na=False, regex=False)
                    ]

                if df_hits.empty:
                    st.warning(
                        f"⚠️ No se encontró ninguna unidad con Posición o Cédula `{busq_nov_auto}` en la base de datos. "
                        "Puedes ingresar los datos manualmente en el formulario."
                    )
                elif len(df_hits) == 1:
                    idx_h = df_hits.index[0]
                    unidad_auto = df_hits.loc[idx_h]
                    id_match_nov = f"{unidad_auto.get('_ORIGEN_HOJA', '')}_{limpiar_valor(unidad_auto.get('CEDULA', ''))}_{limpiar_valor(unidad_auto.get('POSIC', ''))}"
                    st.success(
                        f"✅ Datos cargados automáticamente desde **`{unidad_auto['_ORIGEN_HOJA']}`**: "
                        f"**{unidad_auto.get('RANGO', '')} {unidad_auto.get('NOMBRE', '')} {unidad_auto.get('APELLIDO', '')}** "
                        f"(Posic: `{unidad_auto.get('POSIC', '')}` · Céd: `{unidad_auto.get('CEDULA', '')}`). "
                        "Completa abajo los datos de la novedad."
                    )
                else:
                    idx_h = st.selectbox(
                        f"Se encontraron {len(df_hits)} coincidencias, elige la unidad:",
                        list(df_hits.index),
                        format_func=lambda i: (
                            f"[{df_hits.loc[i, '_ORIGEN_HOJA']}] {df_hits.loc[i, 'RANGO']} | "
                            f"POSIC: {df_hits.loc[i, 'POSIC']} | {df_hits.loc[i, 'NOMBRE']} {df_hits.loc[i, 'APELLIDO']} | "
                            f"CÉD: {df_hits.loc[i, 'CEDULA']}"
                        ),
                        key=f"nov_auto_pick_{busq_nov_auto}_{nov_reset_n}",
                    )
                    unidad_auto = df_hits.loc[idx_h]
                    id_match_nov = f"{unidad_auto.get('_ORIGEN_HOJA', '')}_{limpiar_valor(unidad_auto.get('CEDULA', ''))}_{limpiar_valor(unidad_auto.get('POSIC', ''))}"
                    st.success(
                        f"✅ Datos cargados desde **`{unidad_auto['_ORIGEN_HOJA']}`**: "
                        f"**{unidad_auto.get('RANGO', '')} {unidad_auto.get('NOMBRE', '')} {unidad_auto.get('APELLIDO', '')}**."
                    )
        st.markdown("</div>", unsafe_allow_html=True)
        st.write("")

        mapa_est_nov = {
            "P.N": "P.N", "P.N.": "P.N", "PN": "P.N", "PNP": "P.N",
            "M.N.J": "MNJ", "M.N.J.": "MNJ", "MNJ": "MNJ",
            "SENAN": "SENAN", "SENAFRONT": "SENAFRONT", "MINSEG": "MINSEG",
        }

        val_rango_u = unidad_auto.get("RANGO", "") if unidad_auto is not None else ""
        val_posic_u = limpiar_valor(unidad_auto.get("POSIC", "")) if unidad_auto is not None else ""
        val_nombre_u = limpiar_valor(unidad_auto.get("NOMBRE", "")) if unidad_auto is not None else ""
        val_apellido_u = limpiar_valor(unidad_auto.get("APELLIDO", "")) if unidad_auto is not None else ""
        val_cedula_u = limpiar_valor(unidad_auto.get("CEDULA", "")) if unidad_auto is not None else ""
        val_est_u = unidad_auto.get("ESTAMENTO", "") if unidad_auto is not None else ""
        val_centro_u = unidad_auto.get("ASIGNADO_CENTRO", "") if unidad_auto is not None else ""
        val_depto_u = unidad_auto.get("DEPARTAMENTO", "") if unidad_auto is not None else ""
        val_turno_u = unidad_auto.get("TURNO", "") if unidad_auto is not None else ""
        val_grupo_u = limpiar_valor(unidad_auto.get("GRUPO", "")) if unidad_auto is not None else ""
        val_funcion_u = limpiar_valor(unidad_auto.get("FUNCION", "")) if unidad_auto is not None else ""

        opts_rango_n, idx_rango_n = _opciones_y_indice_nov(lista_rangos, val_rango_u, DASH_MAPA_RANGOS)
        opts_est_n, idx_est_n = _opciones_y_indice_nov(lista_estamentos, val_est_u, mapa_est_nov)
        opts_cen_n, idx_cen_n = _opciones_y_indice_nov(lista_centros, val_centro_u, DASH_MAPA_CENTROS)
        opts_dep_n, idx_dep_n = _opciones_y_indice_nov(lista_departamentos, val_depto_u)
        opts_tur_n, idx_tur_n = _opciones_y_indice_nov(lista_turnos, val_turno_u)

        k_u = f"{id_match_nov}_{nov_reset_n}"

        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='color: #00d4ff;'>1. Identificación de la Unidad (Autorrellenable desde BD)</h3>", unsafe_allow_html=True)
        n1, n2, n3, n4, n5, n6 = st.columns(6)
        nov_rango = n1.selectbox("RANGO *", opts_rango_n, index=idx_rango_n, key=f"nov_rango_{k_u}")
        nov_posic = n2.text_input("POSIC", value=val_posic_u, key=f"nov_posic_{k_u}")
        nov_nombre = n3.text_input("NOMBRE *", value=val_nombre_u, key=f"nov_nombre_{k_u}")
        nov_apellido = n4.text_input("APELLIDO *", value=val_apellido_u, key=f"nov_apellido_{k_u}")
        nov_cedula = n5.text_input("CÉDULA *", value=val_cedula_u, key=f"nov_cedula_{k_u}")
        nov_estamento = n6.selectbox("ESTAMENTO", opts_est_n, index=idx_est_n, key=f"nov_estamento_{k_u}")

        st.markdown("<h3 style='color: #00d4ff;'>2. Ubicación Operativa y Cobertura</h3>", unsafe_allow_html=True)
        u1, u2, u3, u4, u5, u6 = st.columns(6)
        nov_centro = u1.selectbox("ASIGNADO_CENTRO", opts_cen_n, index=idx_cen_n, key=f"nov_centro_{k_u}")
        nov_depto = u2.selectbox("DEPARTAMENTO", opts_dep_n, index=idx_dep_n, key=f"nov_depto_{k_u}")
        nov_turno = u3.selectbox("TURNO", opts_tur_n, index=idx_tur_n, key=f"nov_turno_{k_u}")
        nov_grupo = u4.text_input("GRUPO", value=val_grupo_u, key=f"nov_grupo_{k_u}")
        nov_funcion = u5.text_input("FUNCIÓN", value=val_funcion_u, key=f"nov_funcion_{k_u}")
        nov_impacto = u6.selectbox(
            "IMPACTO_OPERATIVO",
            ["SIN AFECTACIÓN", "CUBIERTO POR GRUPO", "REQUIERE RELEVO", "CRÍTICO EN TURNO"],
            key=f"nov_impacto_{nov_reset_n}",
        )

        st.markdown("<h3 style='color: #00d4ff;'>3. Detalle de Novedad y Respaldo Documental (Ingreso Manual)</h3>", unsafe_allow_html=True)
        d1, d2, d3, d4, d5 = st.columns(5)
        nov_tipo = d1.selectbox(
            "TIPO_NOVEDAD *",
            ["PERMISO", "INCAPACIDAD", "LICENCIA", "VACACIONES", "ATENCIÓN MÉDICA (ATM)", "FALTO SIN MOTIVO (FSM)"],
            key=f"nov_tipo_{nov_reset_n}",
        )
        if nov_tipo == "VACACIONES":
            nov_subtipo = d2.selectbox(
                "SUBTIPO_MOTIVO *",
                lista_subtipos_vacaciones,
                key=f"nov_subtipo_vac_{nov_reset_n}",
            )
        else:
            nov_subtipo = d2.text_input(
                "SUBTIPO_MOTIVO *",
                key=f"nov_subtipo_txt_{nov_reset_n}",
            )
        nov_f_inicio = d3.date_input("FECHA_INICIO *", value=hoy_pa, key=f"nov_fini_{nov_reset_n}")
        nov_f_fin = d4.date_input("FECHA_FIN *", value=hoy_pa, key=f"nov_ffin_{nov_reset_n}")
        nov_estado = d5.selectbox(
            "ESTADO_TRAMITE",
            ["VIGENTE", "FINALIZADO", "PRORROGADO", "ANULADO"],
            key=f"nov_estado_{nov_reset_n}",
        )

        r1, r2, r3, r4 = st.columns(4)
        nov_doc = r1.text_input("NUM_DOCUMENTO_RESPALDO", key=f"nov_doc_{nov_reset_n}")
        nov_entidad = r2.text_input("ENTIDAD_EMISORA", key=f"nov_entidad_{nov_reset_n}")
        nov_autorizado = r3.text_input("AUTORIZADO_POR", key=f"nov_autorizado_{nov_reset_n}")
        nov_obs = r4.text_input("OBSERVACION", key=f"nov_obs_{nov_reset_n}")

        guardar_nov = st.button(
            "💾 Registrar en Permiso,incapacidad,licencia",
            use_container_width=True,
            key=f"btn_guardar_nov_{nov_reset_n}",
        )

        if guardar_nov:
            if not nov_nombre.strip() or not nov_apellido.strip() or not nov_cedula.strip() or nov_rango == "SELECCIONAR":
                st.error("❌ Complete los campos obligatorios: Rango, Nombre, Apellido y Cédula.")
            elif nov_f_fin < nov_f_inicio:
                st.error("❌ La FECHA_FIN no puede ser anterior a la FECHA_INICIO.")
            else:
                try:
                    ws_nov = obtener_o_crear_worksheet(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
                    valores_nov = ws_nov.get_all_values()
                    fila_destino_nov = len(valores_nov) + 1
                    correlativo = siguiente_correlativo_id(valores_nov, f"NOV-{hoy_pa.year}")
                    id_nov = f"NOV-{hoy_pa.year}-{correlativo:03d}"

                    f_tot_nov, f_rest_nov, f_alerta_nov = formulas_fila_novedad(fila_destino_nov)
                    alerta_live = calcular_alerta_reintegro(nov_f_inicio, nov_f_fin, nov_estado, hoy_pa)
                    usuario_reg = st.session_state.get("usuario_actual", "ADMINISTRADOR")

                    fila_nov = [
                        id_nov,
                        timestamp_actual,
                        limpiar_valor(usuario_reg),
                        limpiar_valor(nov_rango),
                        limpiar_valor(nov_posic),
                        limpiar_valor(nov_nombre),
                        limpiar_valor(nov_apellido),
                        limpiar_valor(nov_cedula),
                        limpiar_valor(nov_estamento),
                        limpiar_valor(nov_centro),
                        limpiar_valor(nov_depto),
                        limpiar_valor(nov_turno),
                        limpiar_valor(nov_grupo),
                        limpiar_valor(nov_funcion),
                        limpiar_valor(nov_impacto),
                        limpiar_valor(nov_tipo),
                        limpiar_valor(nov_subtipo),
                        str(nov_f_inicio),
                        str(nov_f_fin),
                        f_tot_nov,
                        f_rest_nov,
                        limpiar_valor(nov_estado),
                        f_alerta_nov,
                        limpiar_valor(nov_doc),
                        limpiar_valor(nov_entidad),
                        limpiar_valor(nov_autorizado),
                        limpiar_valor(nov_obs),
                    ]

                    ws_nov.append_row(fila_nov, value_input_option="USER_ENTERED")
                    cruces_pd = sincronizar_novedad_en_parte_diario(
                        nov_cedula,
                        nov_posic,
                        str(nov_f_inicio),
                        str(nov_f_fin),
                        nov_tipo,
                        nov_subtipo,
                        nov_doc,
                        id_nov,
                        nov_estado,
                    )
                    leer_pestana_df.clear()
                    st.session_state.nov_msg_ok = (
                        f"✔️ Registro **{id_nov}** ({limpiar_valor(nov_tipo)} · {limpiar_valor(nov_subtipo)}) "
                        f"guardado en **`{PESTANA_NOVEDADES}`**. Estado automático: **{alerta_live}** "
                        f"({cruces_pd} cruce(s) en Parte Diario)"
                    )
                    st.session_state.nov_form_reset += 1
                    st.rerun()
                except Exception as e:
                    st.error(f"❌ Error al guardar en `{PESTANA_NOVEDADES}`: {e}")

        st.markdown("</div>", unsafe_allow_html=True)

        # ==========================================
    # MÓDULO 4: PARTE DIARIO DE PERSONAL (MOTOR HÍBRIDO + PDF EJECUTIVO NUMÉRICO Y FALTOS)
    # ==========================================
    elif modulo_activo == "📋 Parte Diario de Personal":
        col_pt1, col_pt2 = st.columns([5, 1])
        with col_pt1:
            st.markdown(
                "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>📋 PARTE DIARIO DE PERSONAL Y CONTROL DE TURNO</h1>",
                unsafe_allow_html=True,
            )
        with col_pt2:
            st.write("")
            if st.button("🔄 Sincronizar", use_container_width=True, key="btn_sync_parte"):
                leer_parte_diario_df.clear()
                leer_pestana_df.clear()
                st.rerun()

        tab_pd_registro, tab_pd_tablero, tab_pd_formato = st.tabs([
            "⚡ 1. REGISTRO INTELIGENTE DE GUARDIA (1 DÍA O CICLO DE VARIOS DÍAS)",
            "📊 2. TABLERO NACIONAL Y AJUSTE PUNTUAL DE DÍA",
            "🖨️ 3. FORMATO CENTRO (PDF / EXCEL)",
        ])

        df_rec_act = leer_pestana_df(PESTANA_PERSONAL, COLUMNAS_OFICIALES).copy()
        if not df_rec_act.empty:
            df_rec_act["_ORIGEN"] = PESTANA_PERSONAL
        df_agr_act = leer_pestana_df(PESTANA_AGREGADAS, COLUMNAS_OFICIALES).copy()
        if not df_agr_act.empty:
            df_agr_act["_ORIGEN"] = PESTANA_AGREGADAS

        df_activos_maestro = pd.concat([df_rec_act, df_agr_act], ignore_index=True)
        if not df_activos_maestro.empty:
            df_activos_maestro["_CENTRO_NORM"] = df_activos_maestro["ASIGNADO_CENTRO"].apply(normalizar_centro_parte)
            df_activos_maestro["_GRUPO_NORM"] = df_activos_maestro["GRUPO"].apply(limpiar_valor)
            df_activos_maestro["_REGIMEN_NORM"] = df_activos_maestro["TURNO"].apply(limpiar_valor)

        df_novedades_cruce = leer_pestana_df(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)

        with tab_pd_registro:
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown(
                "<h3 style='color: #00ffff; margin-top: 0;'>1. Parámetros del Turno y Ciclo de Guardia</h3>",
                unsafe_allow_html=True,
            )

            p1, p2, p3, p4, p5 = st.columns([1.0, 1.3, 0.95, 1.05, 1.3])
            pd_centro = p1.selectbox("Centro Operativo *", lista_centros_8, key="pd_centro_sel")
            pd_turno = p2.selectbox("Turno de Servicio *", lista_turnos_parte, key="pd_turno_sel")

            grupos_disponibles = ["TODOS"]
            if not df_activos_maestro.empty:
                sub_cen = df_activos_maestro[df_activos_maestro["_CENTRO_NORM"] == pd_centro]
                grps = sorted([g for g in sub_cen["_GRUPO_NORM"].unique() if g != ""])
                grupos_disponibles = ["TODOS"] + grps

            pd_grupo = p3.selectbox("Grupo de Turno *", grupos_disponibles, key="pd_grupo_sel")

            regimenes_disponibles = ["TODOS"]
            if not df_activos_maestro.empty:
                sub_grp = df_activos_maestro[df_activos_maestro["_CENTRO_NORM"] == pd_centro]
                if pd_grupo != "TODOS":
                    sub_grp = sub_grp[sub_grp["_GRUPO_NORM"] == pd_grupo]
                regs = sorted([r for r in sub_grp["_REGIMEN_NORM"].unique() if r != ""])
                regimenes_disponibles = ["TODOS"] + regs

            pd_regimen = p4.selectbox("Turno (4X4 / 5X2):", regimenes_disponibles, key="pd_regimen_sel")
            pd_fase_relevo = p5.selectbox(
                "Fase de Relevo / Turno:",
                [
                    "ENTRANTE (DÍA 1 DE TURNO)",
                    "CONTINUIDAD DE TURNO (DÍA INTERMEDIO)",
                    "AMANECIENDO / SALIENTE (ENTREGA DE TURNO)",
                ],
                key="pd_fase_sel",
            )

            d1, d2, d3, d4 = st.columns(4)
            pd_fecha_ini = d1.date_input("Fecha Inicio del Parte *", value=hoy_pa, key="pd_f_ini")
            pd_dias_ciclo = d2.number_input(
                "Días consecutivos a proyectar (ej. 1 o 5 días):",
                min_value=1,
                max_value=15,
                value=1,
                step=1,
                key="pd_dias_ciclo",
            )
            pd_fecha_fin = pd_fecha_ini + timedelta(days=int(pd_dias_ciclo) - 1)
            d3.text_input(
                "Fecha Fin del Ciclo (calculada):",
                value=pd_fecha_fin.strftime("%Y-%m-%d"),
                disabled=True,
            )
            pd_grupo_saliente = d4.text_input(
                "Grupo Saliente / Amaneciendo (opcional):",
                key="pd_grp_saliente",
            )

            if df_activos_maestro.empty:
                st.warning("⚠️ No hay registros activos cargados en `Plan_de_Recojo` ni `Unidades_Agregadas`.")
            else:
                df_guardia = df_activos_maestro[df_activos_maestro["_CENTRO_NORM"] == pd_centro].copy()
                if pd_grupo != "TODOS":
                    df_guardia = df_guardia[df_guardia["_GRUPO_NORM"] == pd_grupo]
                if pd_regimen != "TODOS":
                    if "_REGIMEN_NORM" in df_guardia.columns:
                        df_guardia = df_guardia[df_guardia["_REGIMEN_NORM"] == pd_regimen]
                    elif "TURNO" in df_guardia.columns:
                        df_guardia = df_guardia[df_guardia["TURNO"].apply(limpiar_valor) == limpiar_valor(pd_regimen)]

                df_apoyo_pool = df_activos_maestro[
                    (df_activos_maestro["_CENTRO_NORM"] == pd_centro)
                    & (~df_activos_maestro.index.isin(df_guardia.index))
                ]
                if not df_apoyo_pool.empty:
                    apoyo_indices = st.multiselect(
                        "➕ Sumar unidades de apoyo temporal al turno (opcional):",
                        options=list(df_apoyo_pool.index),
                        format_func=lambda i: (
                            f"{df_activos_maestro.loc[i, 'RANGO']} {df_activos_maestro.loc[i, 'NOMBRE']} "
                            f"{df_activos_maestro.loc[i, 'APELLIDO']} (POSIC: {df_activos_maestro.loc[i, 'POSIC']} · "
                            f"GRUPO: {df_activos_maestro.loc[i, 'GRUPO']} · "
                            f"TURNO: {df_activos_maestro.loc[i, 'TURNO']})"
                        ),
                        key="pd_apoyo_extra",
                    )
                    if apoyo_indices:
                        df_guardia = pd.concat(
                            [df_guardia, df_activos_maestro.loc[apoyo_indices]],
                            ignore_index=False,
                        )
                if df_guardia.empty:
                    st.info(
                        f"No se encontraron unidades activas en **{pd_centro}** para el grupo **{pd_grupo}**. "
                        "Prueba seleccionando `TODOS` en Grupo de Guardia."
                    )
                else:
                    filas_editor = []
                    for _, u_row in df_guardia.iterrows():
                        nov_hit = buscar_novedad_activa_unidad(
                            df_novedades_cruce,
                            u_row.get("CEDULA", ""),
                            u_row.get("POSIC", ""),
                            pd_fecha_ini,
                        )
                        asist_def = "FALTO" if nov_hit else "PRESENTE"
                        motivo_def = nov_hit["motivo_falta"] if nov_hit else "N/A"
                        cruce_def = nov_hit["tipo_cruce"] if nov_hit else ""
                        doc_def = nov_hit["doc"] if nov_hit else ""
                        obs_def = nov_hit["obs"] if nov_hit else ""

                        filas_editor.append({
                            "INCLUIR": True,
                            "RANGO": limpiar_valor(u_row.get("RANGO", "")),
                            "POSIC": limpiar_valor(u_row.get("POSIC", "")),
                            "NOMBRE": limpiar_valor(u_row.get("NOMBRE", "")),
                            "APELLIDO": limpiar_valor(u_row.get("APELLIDO", "")),
                            "CEDULA": limpiar_valor(u_row.get("CEDULA", "")),
                            "ESTAMENTO": limpiar_valor(u_row.get("ESTAMENTO", "")),
                            "REGIMEN_TURNO": limpiar_valor(u_row.get("TURNO", "")) or (pd_regimen if pd_regimen != "TODOS" else ""),
                            "DEPARTAMENTO": limpiar_valor(u_row.get("DEPARTAMENTO", "")),
                            "ORIGEN_BASE": u_row.get("_ORIGEN", PESTANA_PERSONAL),
                            "ASISTENCIA_TURNO": asist_def,
                            "MOTIVO_FALTA": motivo_def,
                            "TIPO_NOVEDAD_CRUCE": cruce_def,
                            "DOCUMENTO_RESPALDO": doc_def,
                            "OBSERVACION": obs_def,
                        })

                    df_ed_base = pd.DataFrame(filas_editor)
                    n_cruzados = int((df_ed_base["ASISTENCIA_TURNO"] == "FALTO").sum())
                    st.markdown(
                        f"**Unidades cargadas para {pd_centro} ({pd_grupo}):** `{len(df_ed_base)}` unidades · "
                        f"**Faltos detectados automáticamente por Permiso/Incapacidad/Vacaciones vigente:** `{n_cruzados}`"
                    )

                    editor_key = f"ed_parte_{pd_centro}_{pd_grupo}_{pd_fecha_ini}"
                    df_editado = st.data_editor(
                        df_ed_base,
                        use_container_width=True,
                        hide_index=True,
                        height=420,
                        key=editor_key,
                        column_config={
                            "INCLUIR": st.column_config.CheckboxColumn("En Turno", default=True),
                            "RANGO": st.column_config.TextColumn("Rango", disabled=True),
                            "POSIC": st.column_config.TextColumn("Posic.", disabled=True),
                            "NOMBRE": st.column_config.TextColumn("Nombre", disabled=True),
                            "APELLIDO": st.column_config.TextColumn("Apellido", disabled=True),
                            "CEDULA": st.column_config.TextColumn("Cédula", disabled=True),
                            "ESTAMENTO": st.column_config.TextColumn("Estamento", disabled=True),
                            "DEPARTAMENTO": st.column_config.TextColumn("Departamento"),
                            "ORIGEN_BASE": st.column_config.TextColumn("Origen", disabled=True),
                            "ASISTENCIA_TURNO": st.column_config.SelectboxColumn(
                                "Asistencia *",
                                options=["PRESENTE", "FALTO"],
                                required=True,
                            ),
                            "MOTIVO_FALTA": st.column_config.SelectboxColumn(
                                "Motivo Falto",
                                options=lista_motivos_falta,
                                required=True,
                            ),
                            "TIPO_NOVEDAD_CRUCE": st.column_config.TextColumn("Detalle Novedad"),
                            "DOCUMENTO_RESPALDO": st.column_config.TextColumn("Doc. Respaldo"),
                            "OBSERVACION": st.column_config.TextColumn("Observación"),
                        },
                    )

                    df_confirmados = df_editado[df_editado["INCLUIR"] == True].copy()
                    tot_prog = len(df_confirmados)
                    tot_pres = int((df_confirmados["ASISTENCIA_TURNO"] == "PRESENTE").sum())
                    tot_falt = int((df_confirmados["ASISTENCIA_TURNO"] == "FALTO").sum())
                    pct_cob = (tot_pres / tot_prog * 100.0) if tot_prog > 0 else 0.0

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Efectivo Programado / Día", f"{tot_prog}")
                    m2.metric("Presentes en Puesto", f"{tot_pres}")
                    m3.metric("Faltos de Servicio", f"{tot_falt}")
                    m4.metric("% Cobertura Estimada", f"{pct_cob:.1f}%")

                    btn_lbl = (
                        f"💾 Guardar Parte Diario ({pd_fecha_ini.strftime('%Y-%m-%d')})"
                        if int(pd_dias_ciclo) == 1
                        else f"💾 Proyectar y Guardar Ciclo Completo ({int(pd_dias_ciclo)} días: {pd_fecha_ini} al {pd_fecha_fin})"
                    )

                    if st.button(btn_lbl, use_container_width=True, key="btn_guardar_parte_diario"):
                        if df_confirmados.empty:
                            st.error("❌ Debes mantener al menos una unidad marcada en 'En Turno'.")
                        else:
                            try:
                                usuario_reg = limpiar_valor(st.session_state.get("usuario_actual", "ADMINISTRADOR"))
                                grupo_etiqueta = (
                                    "" if pd_grupo == "TODOS"
                                    else str(pd_grupo).replace("GRUPO ", "").strip()
                                )
                                filas_batch = []
                                sec_counter = 1

                                for d_offset in range(int(pd_dias_ciclo)):
                                    fecha_dia = pd_fecha_ini + timedelta(days=d_offset)
                                    fecha_dia_str = fecha_dia.strftime("%Y-%m-%d")
                                    etiqueta_dia = (
                                        f"DÍA {d_offset + 1}/{int(pd_dias_ciclo)} · {pd_fase_relevo}"
                                        if int(pd_dias_ciclo) > 1
                                        else pd_fase_relevo
                                    )
                                    if limpiar_valor(pd_grupo_saliente):
                                        etiqueta_dia = f"{etiqueta_dia} · RELEVA A {limpiar_valor(pd_grupo_saliente)}"

                                    for _, r_u in df_confirmados.iterrows():
                                        asist_u = limpiar_valor(r_u["ASISTENCIA_TURNO"]) or "PRESENTE"
                                        motivo_u = limpiar_valor(r_u["MOTIVO_FALTA"]) or ("N/A" if asist_u == "PRESENTE" else "FSM")
                                        cruce_u = limpiar_valor(r_u["TIPO_NOVEDAD_CRUCE"])
                                        doc_u = limpiar_valor(r_u["DOCUMENTO_RESPALDO"])
                                        obs_u = limpiar_valor(r_u["OBSERVACION"])

                                        if d_offset > 0:
                                            nov_dia = buscar_novedad_activa_unidad(
                                                df_novedades_cruce,
                                                r_u["CEDULA"],
                                                r_u["POSIC"],
                                                fecha_dia,
                                            )
                                            if nov_dia:
                                                asist_u = "FALTO"
                                                motivo_u = nov_dia["motivo_falta"]
                                                cruce_u = nov_dia["tipo_cruce"]
                                                doc_u = nov_dia["doc"]
                                                obs_u = nov_dia["obs"]
                                            elif "CRUZADO AUTOMÁTICAMENTE" in obs_u:
                                                asist_u = "PRESENTE"
                                                motivo_u = "N/A"
                                                cruce_u = ""
                                                doc_u = ""
                                                obs_u = "REINCORPORADO AUTOMÁTICAMENTE AL VENCER NOVEDAD"

                                        if asist_u == "PRESENTE":
                                            motivo_u = "N/A"

                                        obs_final = f"{etiqueta_dia} | {obs_u}" if obs_u else etiqueta_dia
                                        id_reg = f"PD-{fecha_dia.strftime('%Y%m%d')}-{pd_centro}-{sec_counter:03d}"
                                        sec_counter += 1
                                        regimen_u = (
                                            limpiar_valor(r_u.get("REGIMEN_TURNO", ""))
                                            or (pd_regimen if pd_regimen != "TODOS" else "")
                                        )

                                        filas_batch.append([
                                            id_reg,
                                            fecha_dia_str,
                                            hora_actual_pa,
                                            usuario_reg,
                                            pd_centro,
                                            pd_turno,
                                            grupo_etiqueta,
                                            regimen_u,
                                            limpiar_valor(r_u["DEPARTAMENTO"]),
                                            limpiar_valor(r_u["RANGO"]),
                                            limpiar_valor(r_u["POSIC"]),
                                            limpiar_valor(r_u["NOMBRE"]),
                                            limpiar_valor(r_u["APELLIDO"]),
                                            limpiar_valor(r_u["CEDULA"]),
                                            limpiar_valor(r_u["ESTAMENTO"]),
                                            str(r_u["ORIGEN_BASE"]),
                                            asist_u,
                                            motivo_u,
                                            cruce_u,
                                            doc_u,
                                            obs_final,
                                        ])

                                insertadas, omitidas = guardar_lote_parte_diario(filas_batch)
                                if insertadas > 0:
                                    msg_ok = (
                                        f"✔️ Se guardaron **{insertadas}** registros en **`{PESTANA_PARTE_DIARIO}`** "
                                        f"para **{pd_centro}** ({pd_fecha_ini} al {pd_fecha_fin})."
                                    )
                                    if omitidas > 0:
                                        msg_ok += f" ({omitidas} registros ya existentes fueron omitidos para evitar duplicados)."
                                    st.success(msg_ok)
                                else:
                                    st.warning("⚠️ Todos los registros seleccionados ya estaban reportados para esa fecha, centro y turno.")
                            except Exception as e_pd:
                                st.error(f"❌ Error al guardar el Parte Diario: {e_pd}")

            st.markdown("</div>", unsafe_allow_html=True)

        with tab_pd_tablero:
            df_pd_hist = leer_parte_diario_df()
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)

            if df_pd_hist.empty:
                st.info(f"La pestaña **`{PESTANA_PARTE_DIARIO}`** aún no tiene registros cargados.")
            else:
                fechas_disp = sorted([f for f in df_pd_hist["FECHA_PARTE"].unique() if str(f).strip() != ""], reverse=True)
                f_c1, f_c2, f_c3 = st.columns([1, 1, 2])
                fecha_vista = f_c1.selectbox("📅 Fecha de Corte (Parte):", fechas_disp, key="pd_vista_fecha")
                centro_vista = f_c2.selectbox("🏢 Filtrar Centro (Detalle):", ["TODOS"] + lista_centros_8, key="pd_vista_centro")
                busq_pd_vista = f_c3.text_input("🔎 Buscar unidad (Nombre, Apellido, Posic. o Cédula):", key="pd_vista_busq").strip().upper()

                df_dia = df_pd_hist[df_pd_hist["FECHA_PARTE"] == fecha_vista].copy()

                df_nov_tablero = leer_pestana_df(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
                df_dia, pendientes_sync_hoja = aplicar_cruce_novedades_parte_dia(
                    df_dia, df_nov_tablero, fecha_vista
                )

                if pendientes_sync_hoja:
                    c_av_nov, c_btn_nov = st.columns([3.5, 1.5])
                    c_av_nov.info(
                        f"🔄 Se detectaron **{len(pendientes_sync_hoja)}** unidad(es) con novedad vigente en "
                        f"`Permiso,incapacidad,licencia` para el **`{fecha_vista}`**. El tablero ya refleja el cruce en vivo."
                    )
                    if c_btn_nov.button(
                        "💾 Guardar Cruce en Hoja",
                        use_container_width=True,
                        key=f"btn_persist_cruce_pd_{fecha_vista}",
                    ):
                        try:
                            for r_sh, f_20 in pendientes_sync_hoja:
                                actualizar_fila_parte_diario(r_sh, f_20)
                            st.success(f"✔️ Cruce guardado en `{PESTANA_PARTE_DIARIO}` para `{fecha_vista}`.")
                            st.rerun()
                        except Exception as e_cr:
                            st.error(f"❌ Error al guardar el cruce en la hoja: {e_cr}")

                df_dia["_EST_NORM"] = df_dia["ESTAMENTO"].apply(
                    lambda x: DASH_MAPA_ESTAMENTOS.get(_dash_norm_txt(x), _dash_norm_txt(x))
                )
                df_dia["_CENTRO_UP"] = df_dia["CENTRO"].apply(_dash_norm_txt)
                df_dia["_TURNO_UP"] = df_dia["TURNO"].apply(_dash_norm_txt)
                df_dia["_ASIST_UP"] = df_dia["ASISTENCIA_TURNO"].apply(_dash_norm_txt)
                df_dia["_MOTIVO_UP"] = df_dia["MOTIVO_FALTA"].apply(_dash_norm_txt)

                tot_d = len(df_dia)
                pres_d = int((df_dia["_ASIST_UP"] == "PRESENTE").sum())
                falt_d = int((df_dia["_ASIST_UP"] == "FALTO").sum())
                cob_d = (pres_d / tot_d * 100.0) if tot_d > 0 else 0.0
                centros_rep = int(df_dia[df_dia["_CENTRO_UP"].isin(lista_centros_8)]["_CENTRO_UP"].nunique())

                k1, k2, k3, k4, k5, k6 = st.columns(6)
                k1.metric("Fecha de Corte", f"{fecha_vista}")
                k2.metric("Efectivo Programado", f"{tot_d}")
                k3.metric("Presentes en Puesto", f"{pres_d}")
                k4.metric("Faltos de Servicio", f"{falt_d}")
                k5.metric("% Cobertura Nacional", f"{cob_d:.1f}%")
                k6.metric("Centros Reportados", f"{centros_rep} / 8")

                st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

                df_jpt_tablero = leer_pestana_df(PESTANA_JUB_PRES_TRAS, COLUMNAS_OFICIALES)
                tot_amanecidos_nac = 0
                tot_franco_nac = 0
                tot_efectivo_nac = 0
                tot_pres_dia_nac = 0

                resumen_centros = []
                for c_nom in lista_centros_8:
                    sub_c = df_dia[df_dia["_CENTRO_UP"] == c_nom]
                    calc_c = calcular_parte_dinamico_centro(
                        centro_sel=c_nom,
                        fecha_corte_str=fecha_vista,
                        df_maestro_c=df_activos_maestro,
                        df_dia_c=df_dia,
                        df_nov_c=df_nov_tablero,
                        df_jpt_c=df_jpt_tablero,
                    )
                    ef_real = calc_c["tot_efectivo"]
                    pr_dia = calc_c["tot_presente"]
                    am_c = calc_c["tot_amanecidos"]
                    fr_c = calc_c["tot_franco"]
                    nov_c = calc_c["tot_novedades"]

                    tot_efectivo_nac += ef_real
                    tot_pres_dia_nac += pr_dia
                    tot_amanecidos_nac += am_c
                    tot_franco_nac += fr_c

                    resumen_centros.append({
                        "CENTRO": c_nom,
                        "EFECTIVO": ef_real,
                        "PRESENTE (DIU/ADM)": pr_dia,
                        "AMANECIDOS (18-06)": am_c,
                        "FRANCO GRUPO": fr_c,
                        "NOVEDADES / FALTOS": nov_c,
                        "PROGRAMADO": len(sub_c),
                        "% COBERTURA": f"{(pr_dia / ef_real * 100.0):.1f}%" if ef_real > 0 else "0.0%",
                        "ESTATUS REPORTE": "REPORTADO" if len(sub_c) > 0 else "PENDIENTE",
                    })

                resumen_centros.append({
                    "CENTRO": "TOTAL NACIONAL" if len(lista_centros_8) > 1 else f"TOTAL {lista_centros_8[0]}",
                    "EFECTIVO": tot_efectivo_nac,
                    "PRESENTE (DIU/ADM)": tot_pres_dia_nac,
                    "AMANECIDOS (18-06)": tot_amanecidos_nac,
                    "FRANCO GRUPO": tot_franco_nac,
                    "NOVEDADES / FALTOS": sum(r["NOVEDADES / FALTOS"] for r in resumen_centros),
                    "PROGRAMADO": tot_d,
                    "% COBERTURA": f"{(tot_pres_dia_nac / tot_efectivo_nac * 100.0):.1f}%" if tot_efectivo_nac > 0 else "0.0%",
                    "ESTATUS REPORTE": f"{centros_rep} / {len(lista_centros_8)}",
                })
                df_c1_pdf = pd.DataFrame(resumen_centros)

                df_faltos_dia = df_dia[df_dia["_ASIST_UP"] == "FALTO"]
                motivos_eval = [m for m in lista_motivos_falta if m != "N/A"]
                if "FSM" not in [m.upper() for m in motivos_eval]:
                    motivos_eval.append("FSM")

                tot_ausencias_din = falt_d + tot_amanecidos_nac + tot_franco_nac
                rows_motivos = [
                    {
                        "MOTIVO DE AUSENCIA": "AMANECIDOS (TURNO 18:00-06:00)",
                        "CANTIDAD": tot_amanecidos_nac,
                        "% FALTOS": f"{(tot_amanecidos_nac / tot_ausencias_din * 100.0):.1f}%" if tot_ausencias_din > 0 else "0.0%",
                    },
                    {
                        "MOTIVO DE AUSENCIA": "FRANCO GRUPO (PERSONAL LIBRE)",
                        "CANTIDAD": tot_franco_nac,
                        "% FALTOS": f"{(tot_franco_nac / tot_ausencias_din * 100.0):.1f}%" if tot_ausencias_din > 0 else "0.0%",
                    },
                ]
                for mot in motivos_eval:
                    cnt_m = int((df_faltos_dia["_MOTIVO_UP"] == mot.upper()).sum())
                    pct_m = (cnt_m / tot_ausencias_din * 100.0) if tot_ausencias_din > 0 else 0.0
                    lbl_mot = "FSM (FALTO SIN MOTIVO)" if mot.upper() == "FSM" else mot
                    rows_motivos.append({
                        "MOTIVO DE AUSENCIA": lbl_mot,
                        "CANTIDAD": cnt_m,
                        "% FALTOS": f"{pct_m:.1f}%",
                    })
                tot_mot_cnt = sum(r["CANTIDAD"] for r in rows_motivos)
                rows_motivos.append({
                    "MOTIVO DE AUSENCIA": "TOTAL NO PRESENTES",
                    "CANTIDAD": tot_mot_cnt,
                    "% FALTOS": "100.0%" if tot_mot_cnt > 0 else "0.0%",
                })
                df_c2_pdf = pd.DataFrame(rows_motivos)

                col_pd_izq, col_pd_der = st.columns([1.85, 1])
                with col_pd_izq:
                    st.markdown(
                        "<h3 style='color: #00ffff;'>📋 1. Consolidado del Parte Diario por Centro, Estamento y Cobertura</h3>",
                        unsafe_allow_html=True,
                    )
                    st.dataframe(df_c1_pdf, use_container_width=True, hide_index=True)

                with col_pd_der:
                    st.markdown(
                        "<h3 style='color: #00ffff;'>🚨 2. Desglose de Faltos por Motivo</h3>",
                        unsafe_allow_html=True,
                    )
                    st.dataframe(df_c2_pdf, use_container_width=True, hide_index=True)

                st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

                rows_turnos = []
                for t_nom in lista_turnos_parte:
                    sub_t = df_dia[df_dia["_TURNO_UP"] == t_nom]
                    fila_t = {"TURNO DE SERVICIO": t_nom}
                    for c_nom in lista_centros_8:
                        fila_t[c_nom] = int((sub_t["_CENTRO_UP"] == c_nom).sum())
                    prog_t = len(sub_t)
                    pres_t = int((sub_t["_ASIST_UP"] == "PRESENTE").sum())
                    falt_t = int((sub_t["_ASIST_UP"] == "FALTO").sum())
                    fila_t["PROGRAMADO"] = prog_t
                    fila_t["PRESENTES"] = pres_t
                    fila_t["FALTOS"] = falt_t
                    fila_t["% COBERTURA"] = f"{(pres_t / prog_t * 100.0):.1f}%" if prog_t > 0 else "0.0%"
                    rows_turnos.append(fila_t)

                tot_turno = {"TURNO DE SERVICIO": "TOTAL GENERAL"}
                for c_nom in lista_centros_8:
                    tot_turno[c_nom] = sum(r[c_nom] for r in rows_turnos)
                prog_t_tot = sum(r["PROGRAMADO"] for r in rows_turnos)
                pres_t_tot = sum(r["PRESENTES"] for r in rows_turnos)
                falt_t_tot = sum(r["FALTOS"] for r in rows_turnos)
                tot_turno["PROGRAMADO"] = prog_t_tot
                tot_turno["PRESENTES"] = pres_t_tot
                tot_turno["FALTOS"] = falt_t_tot
                tot_turno["% COBERTURA"] = f"{(pres_t_tot / prog_t_tot * 100.0):.1f}%" if prog_t_tot > 0 else "0.0%"
                rows_turnos.append(tot_turno)
                df_c3_pdf = pd.DataFrame(rows_turnos)

                st.markdown(
                    "<h3 style='color: #00ffff;'>🕒 3. Distribución de Efectivo Programado por Turno de Servicio y Centro</h3>",
                    unsafe_allow_html=True,
                )
                st.dataframe(df_c3_pdf, use_container_width=True, hide_index=True)

                st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

                df_faltos_pdf_src = df_faltos_dia.copy()
                if centro_vista != "TODOS":
                    df_faltos_pdf_src = df_faltos_pdf_src[df_faltos_pdf_src["_CENTRO_UP"] == centro_vista]

                rows_faltos_pdf = []
                for _, rf in df_faltos_pdf_src.iterrows():
                    mot_f_txt = str(rf.get("MOTIVO_FALTA", "")).strip()
                    if mot_f_txt.upper() == "FSM":
                        mot_f_txt = "FSM (FALTO SIN MOTIVO)"
                    nov_cruce_txt = str(rf.get("TIPO_NOVEDAD_CRUCE", "")).strip()
                    doc_resp_txt = str(rf.get("DOCUMENTO_RESPALDO", "")).strip()
                    respaldo_comb = (
                        " · ".join([x for x in (nov_cruce_txt, f"DOC: {doc_resp_txt}" if doc_resp_txt else "") if x])
                        or "SIN RESPALDO"
                    )
                    rows_faltos_pdf.append({
                        "CENTRO": str(rf.get("CENTRO", "")).strip(),
                        "GRUPO": str(rf.get("GRUPO_GUARDIA", "")).strip(),
                        "RANGO": str(rf.get("RANGO", "")).strip(),
                        "NOMBRE Y APELLIDO": f"{str(rf.get('NOMBRE', '')).strip()} {str(rf.get('APELLIDO', '')).strip()}".strip(),
                        "CÉDULA": str(rf.get("CEDULA", "")).strip(),
                        "DEPARTAMENTO": str(rf.get("DEPARTAMENTO", "")).strip(),
                        "MOTIVO FALTO": mot_f_txt,
                        "NOVEDAD / DOCUMENTO RESPALDO": respaldo_comb,
                    })
                df_c4_faltos_pdf = pd.DataFrame(rows_faltos_pdf)

                pdf_parte_bytes = generar_pdf_parte_diario_ejecutivo(
                    fecha_corte=fecha_vista,
                    filtro_txt=f"Centro: {centro_vista}",
                    usuario_emite=st.session_state.get("usuario_actual", "ADMINISTRADOR"),
                    timestamp_str=timestamp_actual,
                    kpis_dict={
                        "programado": tot_d,
                        "presentes": pres_d,
                        "faltos": falt_d,
                        "cobertura": f"{cob_d:.1f}%",
                        "centros_rep": f"{centros_rep} / 8",
                    },
                    df_c1_centros=df_c1_pdf,
                    df_c2_motivos=df_c2_pdf,
                    df_c3_turnos=df_c3_pdf,
                    df_c4_faltos=df_c4_faltos_pdf,
                )

                df_det = df_dia.copy()
                if centro_vista != "TODOS":
                    df_det = df_det[df_det["_CENTRO_UP"] == centro_vista]
                if busq_pd_vista:
                    mask_pd = (
                        df_det["NOMBRE"].str.upper().str.contains(busq_pd_vista, na=False)
                        | df_det["APELLIDO"].str.upper().str.contains(busq_pd_vista, na=False)
                        | df_det["POSIC"].str.upper().str.contains(busq_pd_vista, na=False)
                        | df_det["CEDULA"].str.upper().str.contains(busq_pd_vista, na=False)
                    )
                    df_det = df_det[mask_pd]

                cols_mostrar_pd = [c for c in COLUMNAS_PARTE_DIARIO if c in df_det.columns]
                c_inf_pd, c_pdf_pd, c_dl_pd = st.columns([2.8, 1.1, 1.1])
                c_inf_pd.markdown(f"**Detalle nominal del día `{fecha_vista}`:** `{len(df_det)}` registros")
                c_pdf_pd.download_button(
                    label="🖨️ PDF Parte (Numérico + Faltos)",
                    data=pdf_parte_bytes,
                    file_name=f"Parte_Ejecutivo_CON_{fecha_vista}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="dl_pdf_parte_dia",
                )
                c_dl_pd.download_button(
                    label="📥 Descargar Excel",
                    data=convertir_df_a_excel(df_det[cols_mostrar_pd], f"Parte_{fecha_vista}"),
                    file_name=f"Parte_Diario_{fecha_vista}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    key="dl_parte_dia",
                )
                st.dataframe(df_det[cols_mostrar_pd], use_container_width=True, height=380)

                if busq_pd_vista != "" and not df_det.empty:
                    st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)
                    st.markdown("<h3 style='color: #00ffff;'>✏️ AJUSTE PUNTUAL DE ASISTENCIA / NOVEDAD DEL DÍA</h3>", unsafe_allow_html=True)
                    idx_pd_sel = st.selectbox(
                        "Selecciona el registro del día a actualizar:",
                        list(df_det.index),
                        format_func=lambda idx: (
                            f"{df_det.loc[idx, 'ID_REGISTRO']} | {df_det.loc[idx, 'CENTRO']} | "
                            f"{df_det.loc[idx, 'RANGO']} {df_det.loc[idx, 'NOMBRE']} {df_det.loc[idx, 'APELLIDO']} "
                            f"({df_det.loc[idx, 'ASISTENCIA_TURNO']})"
                        ),
                        key=f"sel_ajuste_pd_{fecha_vista}_{busq_pd_vista}",
                    )
                    reg_pd = df_det.loc[idx_pd_sel]
                    with st.form(f"form_ajuste_pd_{idx_pd_sel}_{busq_pd_vista}"):
                        a1, a2, a3, a4 = st.columns(4)
                        aj_asist = a1.selectbox(
                            "ASISTENCIA_TURNO",
                            ["PRESENTE", "FALTO"],
                            index=0 if str(reg_pd["ASISTENCIA_TURNO"]).upper() == "PRESENTE" else 1,
                        )
                        mot_act = str(reg_pd["MOTIVO_FALTA"]).upper()
                        aj_motivo = a2.selectbox(
                            "MOTIVO_FALTO",
                            lista_motivos_falta,
                            index=lista_motivos_falta.index(mot_act) if mot_act in lista_motivos_falta else 0,
                        )
                        aj_doc = a3.text_input("DOCUMENTO_RESPALDO", value=str(reg_pd["DOCUMENTO_RESPALDO"]))
                        aj_obs = a4.text_input("OBSERVACION", value=str(reg_pd["OBSERVACION"]))

                        if st.form_submit_button("💾 Actualizar Registro del Día", use_container_width=True):
                            try:
                                fila_act_21 = [str(reg_pd[c]) for c in COLUMNAS_PARTE_DIARIO]
                                fila_act_21[2] = hora_actual_pa
                                fila_act_21[3] = limpiar_valor(st.session_state.get("usuario_actual", "ADMINISTRADOR"))
                                fila_act_21[16] = aj_asist
                                fila_act_21[17] = "N/A" if aj_asist == "PRESENTE" else aj_motivo
                                fila_act_21[19] = limpiar_valor(aj_doc)
                                fila_act_21[20] = limpiar_valor(aj_obs)
                                actualizar_fila_parte_diario(int(reg_pd["_ROW_SHEET"]), fila_act_21)
                                st.success("✔️ Registro del Parte Diario actualizado.")
                                st.rerun()
                            except Exception as e_aj:
                                st.error(f"❌ Error al actualizar: {e_aj}")

            st.markdown("</div>", unsafe_allow_html=True)

        with tab_pd_formato:
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown(
                "<h3 style='color: #00ffff; margin-top: 0;'>🖨️ Emisión del Parte por Centro (PDF y Excel Oficial)</h3>",
                unsafe_allow_html=True,
            )
            df_pd_fmt = leer_parte_diario_df()
            fechas_fmt = (
                sorted([f for f in df_pd_fmt["FECHA_PARTE"].unique() if str(f).strip() != ""], reverse=True)
                if not df_pd_fmt.empty
                else [hoy_pa.strftime("%Y-%m-%d")]
            )
            usuario_fmt = str(st.session_state.get("usuario_actual", "")).strip().upper()
            centro_fijo_inv = CENTRO_POR_USUARIO.get(usuario_fmt) if not es_admin else None

            fc1, fc2 = st.columns(2)
            fecha_fmt_sel = fc1.selectbox("Fecha de Corte:", fechas_fmt, key="pd_fmt_fecha")
            if centro_fijo_inv and centro_fijo_inv in lista_centros_8:
                centro_fmt_sel = fc2.selectbox(
                    "Centro Operativo:",
                    [centro_fijo_inv],
                    disabled=True,
                    key="pd_fmt_centro_lock",
                )
            else:
                centro_fmt_sel = fc2.selectbox("Centro Operativo:", lista_centros_8, key="pd_fmt_centro")

            df_m_rec_f = leer_pestana_df(PESTANA_PERSONAL, COLUMNAS_OFICIALES)
            df_m_agr_f = leer_pestana_df(PESTANA_AGREGADAS, COLUMNAS_OFICIALES)
            frames_mf = [d for d in (df_m_rec_f, df_m_agr_f) if d is not None and not d.empty]
            df_maestro_fmt = pd.concat(frames_mf, ignore_index=True) if frames_mf else pd.DataFrame()
            if not df_maestro_fmt.empty and "ASIGNADO_CENTRO" in df_maestro_fmt.columns:
                df_maestro_fmt["_CEN_8"] = df_maestro_fmt["ASIGNADO_CENTRO"].apply(
                    lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
                )

            df_dia_fmt = (
                df_pd_fmt[df_pd_fmt["FECHA_PARTE"] == fecha_fmt_sel].copy()
                if not df_pd_fmt.empty
                else pd.DataFrame()
            )
            if not df_dia_fmt.empty:
                df_dia_fmt["_CENTRO_UP"] = df_dia_fmt["CENTRO"].apply(
                    lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
                )

            df_nov_fmt = leer_pestana_df(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
            df_jpt_fmt = leer_pestana_df(PESTANA_JUB_PRES_TRAS, COLUMNAS_OFICIALES)

            xlsx_parte_centro = generar_excel_parte_formato_centro(
                centro_sel=centro_fmt_sel,
                fecha_corte_str=fecha_fmt_sel,
                df_maestro_c=df_maestro_fmt,
                df_dia_c=df_dia_fmt,
                df_nov_c=df_nov_fmt,
                df_jpt_c=df_jpt_fmt,
            )
            pdf_parte_centro = generar_pdf_parte_formato_centro(
                centro_sel=centro_fmt_sel,
                fecha_corte_str=fecha_fmt_sel,
                df_maestro_c=df_maestro_fmt,
                df_dia_c=df_dia_fmt,
                df_nov_c=df_nov_fmt,
                df_jpt_c=df_jpt_fmt,
                usuario_emite=st.session_state.get("usuario_actual", "ADMINISTRADOR"),
                timestamp_str=timestamp_actual,
            )

            btn_pdf, btn_xls = st.columns(2)
            btn_pdf.download_button(
                label=f"📄 Descargar PDF Oficial {centro_fmt_sel} ({fecha_fmt_sel})",
                data=pdf_parte_centro,
                file_name=f"PARTE_{fecha_fmt_sel}_{centro_fmt_sel}.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="dl_parte_formato_centro_pdf",
            )
            btn_xls.download_button(
                label=f"⬇️ Descargar Excel Oficial {centro_fmt_sel} ({fecha_fmt_sel}) .xlsx",
                data=xlsx_parte_centro,
                file_name=f"PARTE_{fecha_fmt_sel}_{centro_fmt_sel}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                key="dl_parte_formato_centro_xlsx",
            )

            calc_prev = calcular_parte_dinamico_centro(
                centro_sel=centro_fmt_sel,
                fecha_corte_str=fecha_fmt_sel,
                df_maestro_c=df_maestro_fmt,
                df_dia_c=df_dia_fmt,
                df_nov_c=df_nov_fmt,
                df_jpt_c=df_jpt_fmt,
            )
            cen_u_prev = calc_prev["cen_u"]
            fecha_dt_prev = calc_prev["fecha_dt"]
            est_cols_prev = calc_prev["est_cols"]
            m_prev = calc_prev["m_sub"]
            p_prev = calc_prev["p_sub"]
            ef_p = calc_prev["ef_est"]
            pr_p = calc_prev["pr_est"]

            def _est_p(v):
                raw = _dash_norm_txt(v)
                return DASH_MAPA_ESTAMENTOS.get(raw, raw)

            df_prev_num = pd.DataFrame([
                {"RUBRO": "EFECTIVO", "PN": ef_p["PNP"], "FRONT": ef_p["SENAFRONT"], "SENAN": ef_p["SENAN"], "MNJ": ef_p["MNJ"], "MINSEG": ef_p["MINSEG"], "TOTAL": sum(ef_p.values())},
                {"RUBRO": "PRESENTE", "PN": pr_p["PNP"], "FRONT": pr_p["SENAFRONT"], "SENAN": pr_p["SENAN"], "MNJ": pr_p["MNJ"], "MINSEG": pr_p["MINSEG"], "TOTAL": sum(pr_p.values())},
                {"RUBRO": "FALTOS", "PN": max(0, ef_p["PNP"] - pr_p["PNP"]), "FRONT": max(0, ef_p["SENAFRONT"] - pr_p["SENAFRONT"]), "SENAN": max(0, ef_p["SENAN"] - pr_p["SENAN"]), "MNJ": max(0, ef_p["MNJ"] - pr_p["MNJ"]), "MINSEG": max(0, ef_p["MINSEG"] - pr_p["MINSEG"]), "TOTAL": max(0, sum(ef_p.values()) - sum(pr_p.values()))},
            ])

            rows_prev_est = []
            for num_s, est_s in calc_prev["estatus_filas"]:
                c_e = calc_prev["conteo_est"][est_s]
                rows_prev_est.append({
                    "N°": num_s,
                    "ESTATUS": est_s,
                    "PN": c_e["PNP"],
                    "FRONT": c_e["SENAFRONT"],
                    "SENAN": c_e["SENAN"],
                    "MNJ": c_e["MNJ"],
                    "MINSEG": c_e["MINSEG"],
                    "TOTAL": sum(c_e.values()),
                })
            rows_prev_est.append({
                "N°": "",
                "ESTATUS": "TOTAL",
                "PN": sum(r["PN"] for r in rows_prev_est),
                "FRONT": sum(r["FRONT"] for r in rows_prev_est),
                "SENAN": sum(r["SENAN"] for r in rows_prev_est),
                "MNJ": sum(r["MNJ"] for r in rows_prev_est),
                "MINSEG": sum(r["MINSEG"] for r in rows_prev_est),
                "TOTAL": sum(r["TOTAL"] for r in rows_prev_est),
            })

            st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)
            st.markdown(f"<h4 style='color: #00ffff;'>1. PARTE NUMÉRICO — {cen_u_prev} ({fecha_fmt_sel})</h4>", unsafe_allow_html=True)
            st.dataframe(df_prev_num, use_container_width=True, hide_index=True)

            st.markdown(f"<h4 style='color: #00ffff;'>1B. DESGLOSE DINÁMICO (AMANECIDOS: {calc_prev['tot_amanecidos']} · FRANCO GRUPO: {calc_prev['tot_franco']})</h4>", unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(rows_prev_est), use_container_width=True, hide_index=True)

            filas_prev_faltos = []
            vistos_prev = set()
            if df_nov_fmt is not None and not df_nov_fmt.empty:
                for _, rn in df_nov_fmt.iterrows():
                    if limpiar_valor(rn.get("ESTADO_TRAMITE", "")) not in ("VIGENTE", "PRORROGADO"):
                        continue
                    cen_n = DASH_MAPA_CENTROS.get(_dash_norm_txt(rn.get("ASIGNADO_CENTRO", "")), _dash_norm_txt(rn.get("ASIGNADO_CENTRO", "")))
                    if cen_n != cen_u_prev:
                        continue
                    fi = parsear_fecha_simple(rn.get("FECHA_INICIO", ""))
                    ff = parsear_fecha_simple(rn.get("FECHA_FIN", ""))
                    if not (fi and ff and fi <= fecha_dt_prev <= ff):
                        continue
                    ced = limpiar_valor(rn.get("CEDULA", ""))
                    pos = limpiar_valor(rn.get("POSIC", ""))
                    clave = ced or pos or f"{rn.get('NOMBRE','')}_{rn.get('APELLIDO','')}"
                    if clave in vistos_prev:
                        continue
                    vistos_prev.add(clave)
                    filas_prev_faltos.append({
                        "CATEGORÍA": limpiar_valor(rn.get("TIPO_NOVEDAD", "")),
                        "SUBTIPO": limpiar_valor(rn.get("SUBTIPO_MOTIVO", "")),
                        "RANGO": limpiar_valor(rn.get("RANGO", "")),
                        "POS.": pos,
                        "NOMBRE": f"{limpiar_valor(rn.get('NOMBRE', ''))} {limpiar_valor(rn.get('APELLIDO', ''))}".strip(),
                        "INSTITUCION": _est_p(rn.get("ESTAMENTO", "")),
                        "VIGENCIA": f"{fi} a {ff}",
                        "ORIGEN": "NOVEDAD VIGENTE",
                    })
            if not p_prev.empty:
                for _, rf in p_prev[p_prev["ASISTENCIA_TURNO"].apply(_dash_norm_txt) == "FALTO"].iterrows():
                    ced = limpiar_valor(rf.get("CEDULA", ""))
                    pos = limpiar_valor(rf.get("POSIC", ""))
                    clave = ced or pos or f"{rf.get('NOMBRE','')}_{rf.get('APELLIDO','')}"
                    if clave in vistos_prev:
                        continue
                    vistos_prev.add(clave)
                    filas_prev_faltos.append({
                        "CATEGORÍA": limpiar_valor(rf.get("MOTIVO_FALTA", "")),
                        "SUBTIPO": limpiar_valor(rf.get("TIPO_NOVEDAD_CRUCE", "")),
                        "RANGO": limpiar_valor(rf.get("RANGO", "")),
                        "POS.": pos,
                        "NOMBRE": f"{limpiar_valor(rf.get('NOMBRE', ''))} {limpiar_valor(rf.get('APELLIDO', ''))}".strip(),
                        "INSTITUCION": _est_p(rf.get("ESTAMENTO", "")),
                        "VIGENCIA": fecha_fmt_sel,
                        "ORIGEN": "PARTE DIARIO",
                    })

            st.markdown(f"<h4 style='color: #00ffff;'>2. FALTOS DE SERVICIO / NOVEDADES VIGENTES ({len(filas_prev_faltos)})</h4>", unsafe_allow_html=True)
            if filas_prev_faltos:
                st.dataframe(pd.DataFrame(filas_prev_faltos), use_container_width=True, hide_index=True)
            else:
                st.info("Sin faltos ni novedades vigentes para este centro y fecha.")

            with st.expander("3. P DE FUNCIONES (Detalle por turno cargado en el parte)"):
                if p_prev.empty:
                    st.caption("No hay registros cargados en Parte_Diario_Personal para este centro y fecha.")
                else:
                    cols_p_show = [c for c in ["TURNO", "GRUPO_GUARDIA", "DEPARTAMENTO", "RANGO", "POSIC", "NOMBRE", "APELLIDO", "ASISTENCIA_TURNO", "MOTIVO_FALTA"] if c in p_prev.columns]
                    st.dataframe(p_prev[cols_p_show], use_container_width=True, hide_index=True)

            encargado_prev_txt = obtener_encargado_centro(m_prev if not m_prev.empty else df_maestro_fmt, cen_u_prev)
            st.markdown(
                f"<div style='margin-top:18px; text-align:center; color:#e2e8f0;'>"
                f"<div>________________________________________</div>"
                f"<strong>{_pdf_cell_str(encargado_prev_txt)}</strong>"
                f"</div>",
                unsafe_allow_html=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

        # ==========================================
    # MÓDULO 5: CONSULTA Y EDICIÓN DE BASES DE DATOS
    # ==========================================
    elif modulo_activo == "📊 Consulta de Bases de Datos":
        col_tit, col_btn = st.columns([5, 1])
        with col_tit:
            st.markdown(
                "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>📊 CONSULTA Y EDICIÓN DE BASES DE DATOS</h1>",
                unsafe_allow_html=True,
            )
        with col_btn:
            st.write("")
            if st.button("🔄 Actualizar Datos", use_container_width=True):
                leer_pestana_df.clear()
                st.rerun()

        tab_bd_personal, tab_bd_novedades, tab_bd_sanciones, tab_bd_control_15d = st.tabs([
            "🗂️ 1. BASE DE DATOS DE PERSONAL (3 PESTAÑAS)",
            "🩺 2. PERMISOS, INCAPACIDADES, LICENCIAS Y VACACIONES",
            "⚖️ 3. SANCIONES Y EXPEDIENTE",
            "📊 4. CONTROL 15D, INCAPACIDADES Y ARRESTOS",
        ])

        with tab_bd_personal:
            sub_tab_1, sub_tab_2, sub_tab_3 = st.tabs([
                "👮 Plan_de_Recojo",
                "⚓ Unidades_Agregadas",
                "📋 Vac.Jubilacion_U.Prestados_U.Trasladados",
            ])

            COLS_RESUMEN_EJECUTIVO = [
                "RANGO", "POSIC", "NOMBRE", "APELLIDO", "CEDULA", "ESTAMENTO",
                "ASIGNADO_CENTRO", "DEPARTAMENTO", "TURNO", "GRUPO",
                "ESTADO_STATUS", "OPERAT_NO_OPERAT", "APTO_NO_APTO", "ANOS_SERVICIOS",
            ]

            def _opciones_filtro(df_src, col_n):
                if col_n not in df_src.columns:
                    return ["TODOS"]
                vals = sorted({str(x).strip() for x in df_src[col_n].dropna().unique() if str(x).strip() != ""})
                return ["TODOS"] + vals

            def renderizar_visor_y_editor_personal(nombre_hoja, key_prefix):
                df_p = leer_pestana_df(nombre_hoja, COLUMNAS_OFICIALES)
                if df_p.empty:
                    st.info(f"La pestaña **{nombre_hoja}** aún no tiene registros.")
                    return

                st.markdown('<div class="neon-card">', unsafe_allow_html=True)

                f1, f2, f3, f4 = st.columns([2, 1, 1, 1])
                busqueda = f1.text_input(
                    "🔎 Buscar por Nombre, Apellido, Posición o Cédula (presiona Enter para editar):",
                    key=f"{key_prefix}_busq",
                ).strip().upper()
                filtro_est = f2.selectbox("Estamento:", _opciones_filtro(df_p, "ESTAMENTO"), key=f"{key_prefix}_est")
                filtro_cen = f3.selectbox("Centro:", _opciones_filtro(df_p, "ASIGNADO_CENTRO"), key=f"{key_prefix}_cen")
                filtro_sta = f4.selectbox("Estado / Status:", _opciones_filtro(df_p, "ESTADO_STATUS"), key=f"{key_prefix}_sta")

                o1, o2, o3, o4, o5 = st.columns(5)
                filtro_op = o1.selectbox("Operatividad:", _opciones_filtro(df_p, "OPERAT_NO_OPERAT"), key=f"{key_prefix}_op")
                filtro_dep = o2.selectbox("Departamento:", _opciones_filtro(df_p, "DEPARTAMENTO"), key=f"{key_prefix}_dep")
                filtro_ran = o3.selectbox("Rango:", _opciones_filtro(df_p, "RANGO"), key=f"{key_prefix}_ran")
                filtro_tur = o4.selectbox("Turno:", _opciones_filtro(df_p, "TURNO"), key=f"{key_prefix}_tur")
                filtro_grp = o5.selectbox("Grupo:", _opciones_filtro(df_p, "GRUPO"), key=f"{key_prefix}_grp")

                with st.expander("🎛️ Filtros Avanzados y Columnas de Descarga (Opcional)", expanded=False):
                    av1, av2, av3, av4, av5 = st.columns(5)
                    filtro_apto = av1.selectbox("Condición Médica:", _opciones_filtro(df_p, "APTO_NO_APTO"), key=f"{key_prefix}_apto")
                    filtro_gen = av2.selectbox("Género:", _opciones_filtro(df_p, "GENERO"), key=f"{key_prefix}_gen")
                    filtro_prov = av3.selectbox("Provincia:", _opciones_filtro(df_p, "PROVINCIA"), key=f"{key_prefix}_prov")
                    filtro_pens = av4.selectbox("Pensionado:", _opciones_filtro(df_p, "PENSIONADO"), key=f"{key_prefix}_pens")
                    filtro_min_anios = av5.number_input(
                        "Años Servicio (mín.):",
                        min_value=0,
                        max_value=50,
                        value=0,
                        step=1,
                        help="Deja en 0 para ver todos. Ej.: 25 para listar unidades próximas a jubilación.",
                        key=f"{key_prefix}_min_anios",
                    )

                    st.markdown("<hr style='border:1px dashed #00d4ff; margin: 10px 0;'>", unsafe_allow_html=True)

                    cols_ya_arriba = {
                        "ESTAMENTO", "ASIGNADO_CENTRO", "ESTADO_STATUS",
                        "OPERAT_NO_OPERAT", "DEPARTAMENTO", "RANGO", "TURNO", "GRUPO",
                        "APTO_NO_APTO", "GENERO", "PROVINCIA", "PENSIONADO",
                    }
                    cols_extra_disp = [c for c in df_p.columns if c not in cols_ya_arriba]
                    cols_extra_sel = st.multiselect(
                        "🔍 Filtros adicionales (elige cualquiera de las demás columnas de las 60):",
                        options=cols_extra_disp,
                        default=[],
                        placeholder="Clic para agregar filtros (ej.: TIPO_SANGRE, TALLA_BOTAS, DISTRITO, EDAD, FUNCION...)",
                        key=f"{key_prefix}_cols_extra_sel",
                    )

                    filtros_extra_activos = {}
                    if cols_extra_sel:
                        grid_ex = st.columns(3)
                        for idx_ex, col_ex in enumerate(cols_extra_sel):
                            serie_ex = df_p[col_ex].fillna("").astype(str).str.strip()
                            vals_unicos = sorted([v for v in serie_ex.unique() if v != ""])
                            tiene_vacios = bool((serie_ex == "").any())
                            with grid_ex[idx_ex % 3]:
                                if len(vals_unicos) <= 50:
                                    opciones_ex = (["(VACÍO)"] if tiene_vacios else []) + vals_unicos
                                    sel_ex = st.multiselect(
                                        f"Filtrar {col_ex}:",
                                        options=opciones_ex,
                                        default=[],
                                        placeholder="Todos...",
                                        key=f"{key_prefix}_fextra_ms_{col_ex}",
                                    )
                                    if sel_ex:
                                        filtros_extra_activos[col_ex] = ("multiselect", sel_ex)
                                else:
                                    txt_ex = st.text_input(
                                        f"Filtrar {col_ex} (texto o VACIO):",
                                        key=f"{key_prefix}_fextra_txt_{col_ex}",
                                    ).strip().upper()
                                    if txt_ex:
                                        filtros_extra_activos[col_ex] = ("text", txt_ex)

                    st.markdown("<hr style='border:1px dashed #00d4ff; margin: 10px 0;'>", unsafe_allow_html=True)

                    modo_cols = st.radio(
                        "📋 Columnas a incluir en la tabla y en la descarga Excel de esta consulta:",
                        [
                            "Todas las columnas (60)",
                            "Resumen Ejecutivo (14 columnas clave)",
                            "Elegir columnas manualmente",
                        ],
                        horizontal=True,
                        key=f"{key_prefix}_modo_cols",
                    )
                    cols_disponibles = list(df_p.columns)
                    cols_resumen_disp = [c for c in COLS_RESUMEN_EJECUTIVO if c in cols_disponibles]
                    if modo_cols == "Resumen Ejecutivo (14 columnas clave)":
                        cols_export = list(dict.fromkeys((cols_resumen_disp or cols_disponibles) + cols_extra_sel))
                    elif modo_cols == "Elegir columnas manualmente":
                        cols_export = st.multiselect(
                            "Selecciona las columnas exactas a mostrar y descargar:",
                            options=cols_disponibles,
                            default=list(dict.fromkeys((cols_resumen_disp or cols_disponibles[:10]) + cols_extra_sel)),
                            key=f"{key_prefix}_cols_custom",
                        )
                        if not cols_export:
                            cols_export = cols_disponibles
                    else:
                        cols_export = cols_disponibles

                df_filtrado = df_p.copy()
                if busqueda:
                    mask_b = (
                        df_filtrado["CEDULA"].str.upper().str.contains(busqueda, na=False)
                        | df_filtrado["NOMBRE"].str.upper().str.contains(busqueda, na=False)
                        | df_filtrado["APELLIDO"].str.upper().str.contains(busqueda, na=False)
                        | df_filtrado["POSIC"].str.upper().str.contains(busqueda, na=False)
                    )
                    df_filtrado = df_filtrado[mask_b]

                filtros_exactos = [
                    ("ESTAMENTO", filtro_est),
                    ("ASIGNADO_CENTRO", filtro_cen),
                    ("ESTADO_STATUS", filtro_sta),
                    ("OPERAT_NO_OPERAT", filtro_op),
                    ("DEPARTAMENTO", filtro_dep),
                    ("RANGO", filtro_ran),
                    ("TURNO", filtro_tur),
                    ("GRUPO", filtro_grp),
                    ("APTO_NO_APTO", filtro_apto),
                    ("GENERO", filtro_gen),
                    ("PROVINCIA", filtro_prov),
                    ("PENSIONADO", filtro_pens),
                ]
                for col_f, val_f in filtros_exactos:
                    if val_f != "TODOS" and col_f in df_filtrado.columns:
                        df_filtrado = df_filtrado[df_filtrado[col_f].astype(str).str.strip() == val_f]

                if filtro_min_anios > 0 and "ANOS_SERVICIOS" in df_filtrado.columns:
                    anios_num = pd.to_numeric(df_filtrado["ANOS_SERVICIOS"], errors="coerce")
                    df_filtrado = df_filtrado[anios_num >= filtro_min_anios]

                for col_ex, (tipo_f, val_f) in filtros_extra_activos.items():
                    if col_ex not in df_filtrado.columns:
                        continue
                    serie_f = df_filtrado[col_ex].fillna("").astype(str).str.strip()
                    if tipo_f == "multiselect":
                        incluir_vacios = "(VACÍO)" in val_f
                        valores_reales = [v for v in val_f if v != "(VACÍO)"]
                        mask_ex = serie_f.isin(valores_reales)
                        if incluir_vacios:
                            mask_ex = mask_ex | (serie_f == "")
                        df_filtrado = df_filtrado[mask_ex]
                    else:
                        if val_f in ("VACIO", "VACÍO", "(VACÍO)"):
                            df_filtrado = df_filtrado[serie_f == ""]
                        else:
                            df_filtrado = df_filtrado[serie_f.str.upper().str.contains(val_f, na=False, regex=False)]

                df_exportar = df_filtrado[cols_export]

                c_info, c_dl = st.columns([3.5, 1.5])
                c_info.markdown(
                    f"**Pestaña:** `{nombre_hoja}` · **Consulta filtrada:** `{len(df_filtrado)}` de `{len(df_p)}` registros · "
                    f"**Columnas:** `{len(cols_export)}`"
                )
                c_dl.download_button(
                    label=f"📥 Descargar Consulta ({len(df_exportar)} reg.)",
                    data=convertir_df_a_excel(df_exportar, nombre_hoja),
                    file_name=f"Consulta_{nombre_hoja}_{hoy_pa.strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    disabled=df_exportar.empty,
                    key=f"{key_prefix}_dl",
                )

                st.dataframe(df_exportar, use_container_width=True, height=440)

                if busqueda != "":
                    st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)
                    st.markdown(
                        "<h3 style='color: #00ffff;'>✏️ EDITAR FICHA COMPLETA DE LA UNIDAD (60 CAMPOS)</h3>",
                        unsafe_allow_html=True,
                    )
                    if df_filtrado.empty:
                        st.warning("⚠️ No se encontró ninguna unidad con esa consulta para editar.")
                    else:
                        indices_disp = list(df_filtrado.index)
                        idx_sel_ed = st.selectbox(
                            "Selecciona la unidad a editar:",
                            indices_disp,
                            format_func=lambda idx: (
                                f"{df_p.loc[idx, 'RANGO']} | POSIC: {df_p.loc[idx, 'POSIC']} | "
                                f"{df_p.loc[idx, 'NOMBRE']} {df_p.loc[idx, 'APELLIDO']} | "
                                f"CÉD: {df_p.loc[idx, 'CEDULA']}"
                            ),
                            key=f"{key_prefix}_ed_sel_{busqueda}",
                        )

                        fila_ed = df_p.loc[idx_sel_ed]
                        form_key = f"form_editar_full_{key_prefix}_{idx_sel_ed}_{busqueda}"
                        with st.form(form_key):
                            st.markdown("#### 1. Datos Personales y de Servicio")
                            e1, e2, e3, e4, e5 = st.columns(5)
                            ed_rango = e1.text_input("RANGO", value=str(fila_ed.get("RANGO", "")))
                            ed_posic = e2.text_input("POSIC", value=str(fila_ed.get("POSIC", "")))
                            ed_placa = e3.text_input("PLACA_METALICA", value=str(fila_ed.get("PLACA_METALICA", "")))
                            ed_nombre = e4.text_input("NOMBRE", value=str(fila_ed.get("NOMBRE", "")))
                            ed_apellido = e5.text_input("APELLIDO", value=str(fila_ed.get("APELLIDO", "")))

                            e6, e7, e8, e9, e10 = st.columns(5)
                            ed_cedula = e6.text_input("CEDULA", value=str(fila_ed.get("CEDULA", "")))
                            ed_fnac = e7.text_input("FECHA_NACIMIENTO (YYYY-MM-DD)", value=str(fila_ed.get("FECHA_NACIMIENTO", "")))
                            ed_genero = e8.text_input("GENERO", value=str(fila_ed.get("GENERO", "")))
                            ed_tel = e9.text_input("TELEFONO_PERSONAL", value=str(fila_ed.get("TELEFONO_PERSONAL", "")))
                            ed_est = e10.text_input("ESTAMENTO", value=str(fila_ed.get("ESTAMENTO", "")))

                            e11, e12, e13 = st.columns(3)
                            ed_num_promo = e11.text_input("NUM_PROMOCION", value=str(fila_ed.get("NUM_PROMOCION", "")))
                            ed_desc_promo = e12.text_input("DESCRIPCION_PROMOCION", value=str(fila_ed.get("DESCRIPCION_PROMOCION", "")))
                            ed_fing = e13.text_input("FECHA_INGRESO (YYYY-MM-DD)", value=str(fila_ed.get("FECHA_INGRESO", "")))

                            st.markdown("#### 2. Funciones y Asignaciones")
                            f1, f2, f3, f4, f5 = st.columns(5)
                            ed_res = f1.text_input("RES_OGD_ASIG", value=str(fila_ed.get("RES_OGD_ASIG", "")))
                            ed_asig_tr = f2.text_input("ASIG_TRASLADO", value=str(fila_ed.get("ASIG_TRASLADO", "")))
                            ed_direc = f3.text_input("DIREC_DEPEN", value=str(fila_ed.get("DIREC_DEPEN", "")))
                            ed_centro = f4.text_input("ASIGNADO_CENTRO", value=str(fila_ed.get("ASIGNADO_CENTRO", "")))
                            ed_ucentro = f5.text_input("U_CENTRO_ASIGNADO", value=str(fila_ed.get("U_CENTRO_ASIGNADO", "")))

                            f6, f7, f8, f9, f10 = st.columns(5)
                            ed_depto = f6.text_input("DEPARTAMENTO", value=str(fila_ed.get("DEPARTAMENTO", "")))
                            ed_turno = f7.text_input("TURNO", value=str(fila_ed.get("TURNO", "")))
                            ed_grupo = f8.text_input("GRUPO", value=str(fila_ed.get("GRUPO", "")))
                            ed_func = f9.text_input("FUNCION", value=str(fila_ed.get("FUNCION", "")))
                            ed_status = f10.text_input("ESTADO_STATUS", value=str(fila_ed.get("ESTADO_STATUS", "")))

                            st.markdown("#### 3. Operatividad y Salud")
                            s1, s2, s3, s4, s5 = st.columns(5)
                            ed_op = s1.text_input("OPERAT_NO_OPERAT", value=str(fila_ed.get("OPERAT_NO_OPERAT", "")))
                            ed_perm_temp = s2.text_input("PERM_TEMP", value=str(fila_ed.get("PERM_TEMP", "")))
                            ed_cond = s3.text_input("CONDICION", value=str(fila_ed.get("CONDICION", "")))
                            ed_apto = s4.text_input("APTO_NO_APTO", value=str(fila_ed.get("APTO_NO_APTO", "")))
                            ed_niv_salud = s5.text_input("NIVEL_SALUD", value=str(fila_ed.get("NIVEL_SALUD", "")))

                            s6, s7, s8, s9, s10 = st.columns(5)
                            ed_obs = s6.text_input("OBSERVACION", value=str(fila_ed.get("OBSERVACION", "")))
                            ed_cert = s7.text_input("CERT_BUENA_SALUD", value=str(fila_ed.get("CERT_BUENA_SALUD", "")))
                            ed_fdiag = s8.text_input("FECHA_DIAGNOSTICO", value=str(fila_ed.get("FECHA_DIAGNOSTICO", "")))
                            ed_feval = s9.text_input("F_PROX_EVALUACION", value=str(fila_ed.get("F_PROX_EVALUACION", "")))
                            ed_salud_oc = s10.text_input("SALUD_OCUPACIONAL", value=str(fila_ed.get("SALUD_OCUPACIONAL", "")))

                            s11, _ = st.columns([1, 4])
                            ed_pens = s11.text_input("PENSIONADO", value=str(fila_ed.get("PENSIONADO", "")))

                            st.markdown("#### 4. Residencia, Emergencia, Familia y Estudios")
                            g1, g2, g3, g4, g5 = st.columns(5)
                            ed_prov = g1.text_input("PROVINCIA", value=str(fila_ed.get("PROVINCIA", "")))
                            ed_dist = g2.text_input("DISTRITO", value=str(fila_ed.get("DISTRITO", "")))
                            ed_corr = g3.text_input("CORREGIMIENTO", value=str(fila_ed.get("CORREGIMIENTO", "")))
                            ed_lug = g4.text_input("LUGAR", value=str(fila_ed.get("LUGAR", "")))
                            ed_sangre = g5.text_input("TIPO_SANGRE", value=str(fila_ed.get("TIPO_SANGRE", "")))

                            g6, g7, g8, g9, g10 = st.columns(5)
                            ed_nom_em = g6.text_input("NOMBRE_EMERGENCIA", value=str(fila_ed.get("NOMBRE_EMERGENCIA", "")))
                            ed_par_em = g7.text_input("PARENTESCO", value=str(fila_ed.get("PARENTESCO", "")))
                            ed_tel_em = g8.text_input("TELEFONO_EMERGENCIA", value=str(fila_ed.get("TELEFONO_EMERGENCIA", "")))
                            ed_ecivil = g9.text_input("ESTADO_CIVIL", value=str(fila_ed.get("ESTADO_CIVIL", "")))
                            ed_donante = g10.text_input("DONANTE_SANGRE", value=str(fila_ed.get("DONANTE_SANGRE", "")))

                            g11, g12, g13, g14 = st.columns(4)
                            ed_sec = g11.text_input("SECUNDARIA", value=str(fila_ed.get("SECUNDARIA", "")))
                            ed_univ = g12.text_input("UNIVERSIDAD", value=str(fila_ed.get("UNIVERSIDAD", "")))
                            ed_hm = g13.text_input("HIJOS_M", value=str(fila_ed.get("HIJOS_M", "")))
                            ed_hf = g14.text_input("HIJAS_F", value=str(fila_ed.get("HIJAS_F", "")))

                            st.markdown("#### 5. Tallas de Uniforme y Equipamiento")
                            t1, t2, t3, t4, t5, t6, t7 = st.columns(7)
                            ed_tcam = t1.text_input("TALLA_CAMISA", value=str(fila_ed.get("TALLA_CAMISA", "")))
                            ed_tpan = t2.text_input("TALLA_PANTALON", value=str(fila_ed.get("TALLA_PANTALON", "")))
                            ed_tsue = t3.text_input("TALLA_SUETER", value=str(fila_ed.get("TALLA_SUETER", "")))
                            ed_tbot = t4.text_input("TALLA_BOTAS", value=str(fila_ed.get("TALLA_BOTAS", "")))
                            ed_tzap = t5.text_input("TALLA_ZAPATOS", value=str(fila_ed.get("TALLA_ZAPATOS", "")))
                            ed_tque = t6.text_input("TALLA_QUEPI", value=str(fila_ed.get("TALLA_QUEPI", "")))
                            ed_tcor = t7.text_input("TALLA_CORREA", value=str(fila_ed.get("TALLA_CORREA", "")))

                            guardar_ed = st.form_submit_button(
                                f"💾 Guardar Cambios Completos en {nombre_hoja}",
                                use_container_width=True,
                            )

                            if guardar_ed:
                                try:
                                    cambios = {
                                        "RANGO": limpiar_valor(ed_rango),
                                        "POSIC": limpiar_valor(ed_posic),
                                        "PLACA_METALICA": limpiar_valor(ed_placa),
                                        "NOMBRE": limpiar_valor(ed_nombre),
                                        "APELLIDO": limpiar_valor(ed_apellido),
                                        "CEDULA": limpiar_valor(ed_cedula),
                                        "FECHA_NACIMIENTO": limpiar_valor(ed_fnac),
                                        "GENERO": limpiar_valor(ed_genero),
                                        "TELEFONO_PERSONAL": limpiar_valor(ed_tel),
                                        "ESTAMENTO": limpiar_valor(ed_est),
                                        "NUM_PROMOCION": limpiar_valor(ed_num_promo),
                                        "DESCRIPCION_PROMOCION": limpiar_valor(ed_desc_promo),
                                        "FECHA_INGRESO": limpiar_valor(ed_fing),
                                        "RES_OGD_ASIG": limpiar_valor(ed_res),
                                        "ASIG_TRASLADO": limpiar_valor(ed_asig_tr),
                                        "DIREC_DEPEN": limpiar_valor(ed_direc),
                                        "ASIGNADO_CENTRO": limpiar_valor(ed_centro),
                                        "U_CENTRO_ASIGNADO": limpiar_valor(ed_ucentro),
                                        "DEPARTAMENTO": limpiar_valor(ed_depto),
                                        "TURNO": limpiar_valor(ed_turno),
                                        "GRUPO": limpiar_valor(ed_grupo),
                                        "FUNCION": limpiar_valor(ed_func),
                                        "ESTADO_STATUS": limpiar_valor(ed_status),
                                        "OPERAT_NO_OPERAT": limpiar_valor(ed_op),
                                        "PERM_TEMP": limpiar_valor(ed_perm_temp),
                                        "CONDICION": limpiar_valor(ed_cond),
                                        "APTO_NO_APTO": limpiar_valor(ed_apto),
                                        "NIVEL_SALUD": limpiar_valor(ed_niv_salud),
                                        "OBSERVACION": limpiar_valor(ed_obs),
                                        "CERT_BUENA_SALUD": limpiar_valor(ed_cert),
                                        "FECHA_DIAGNOSTICO": limpiar_valor(ed_fdiag),
                                        "F_PROX_EVALUACION": limpiar_valor(ed_feval),
                                        "SALUD_OCUPACIONAL": limpiar_valor(ed_salud_oc),
                                        "PENSIONADO": limpiar_valor(ed_pens),
                                        "PROVINCIA": limpiar_valor(ed_prov),
                                        "DISTRITO": limpiar_valor(ed_dist),
                                        "CORREGIMIENTO": limpiar_valor(ed_corr),
                                        "LUGAR": limpiar_valor(ed_lug),
                                        "TIPO_SANGRE": limpiar_valor(ed_sangre),
                                        "NOMBRE_EMERGENCIA": limpiar_valor(ed_nom_em),
                                        "PARENTESCO": limpiar_valor(ed_par_em),
                                        "TELEFONO_EMERGENCIA": limpiar_valor(ed_tel_em),
                                        "ESTADO_CIVIL": limpiar_valor(ed_ecivil),
                                        "DONANTE_SANGRE": limpiar_valor(ed_donante),
                                        "SECUNDARIA": limpiar_valor(ed_sec),
                                        "UNIVERSIDAD": limpiar_valor(ed_univ),
                                        "HIJOS_M": limpiar_valor(ed_hm),
                                        "HIJAS_F": limpiar_valor(ed_hf),
                                        "TALLA_CAMISA": limpiar_valor(ed_tcam),
                                        "TALLA_PANTALON": limpiar_valor(ed_tpan),
                                        "TALLA_SUETER": limpiar_valor(ed_tsue),
                                        "TALLA_BOTAS": limpiar_valor(ed_tbot),
                                        "TALLA_ZAPATOS": limpiar_valor(ed_tzap),
                                        "TALLA_QUEPI": limpiar_valor(ed_tque),
                                        "TALLA_CORREA": limpiar_valor(ed_tcor),
                                    }
                                    actualizar_fila_personal(
                                        nombre_pestana=nombre_hoja,
                                        indice_df=int(idx_sel_ed),
                                        datos_actualizados=cambios,
                                        usuario_actual=st.session_state.get("usuario_actual", "ADMINISTRADOR"),
                                        timestamp_str=timestamp_actual,
                                    )
                                    st.success(f"✔️ Ficha completa actualizada en **`{nombre_hoja}`** para **{limpiar_valor(ed_nombre)} {limpiar_valor(ed_apellido)}**.")
                                    st.rerun()
                                except Exception as e_err:
                                    st.error(f"❌ Error al actualizar el registro: {e_err}")

                st.markdown("</div>", unsafe_allow_html=True)

            with sub_tab_1:
                renderizar_visor_y_editor_personal("Plan_de_Recojo", "bd_recojo")
            with sub_tab_2:
                renderizar_visor_y_editor_personal("Unidades_Agregadas", "bd_agregadas")
            with sub_tab_3:
                renderizar_visor_y_editor_personal("Vac.Jubilacion_U.Prestados_U.Trasladados", "bd_vac_jub")

        with tab_bd_novedades:
            df_nov_bd = leer_pestana_df(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)

            if df_nov_bd.empty:
                st.info(
                    f"La pestaña **`{PESTANA_NOVEDADES}`** aún no tiene registros cargados. "
                    "Puedes registrarlos desde el módulo **🩺 Permisos, Incapacidades, Licencias y Vacaciones**."
                )
            else:
                fn1, fn2, fn3, fn4, fn5 = st.columns([2, 1, 1, 1, 1])
                busq_nov = fn1.text_input(
                    "🔎 Buscar por Cédula, Nombre, Apellido, Posic. o ID:",
                    key="nov_bd_busq",
                ).strip().upper()

                tipos_disp = ["TODOS"] + sorted([str(x).strip() for x in df_nov_bd["TIPO_NOVEDAD"].unique() if str(x).strip() != ""])
                f_nov_tipo = fn2.selectbox("Tipo de Novedad:", tipos_disp, key="nov_bd_tipo")

                cens_disp = ["TODOS"] + sorted([str(x).strip() for x in df_nov_bd["ASIGNADO_CENTRO"].unique() if str(x).strip() != ""])
                f_nov_cen = fn3.selectbox("Centro:", cens_disp, key="nov_bd_cen")

                ests_disp = ["TODOS"] + sorted([str(x).strip() for x in df_nov_bd["ESTADO_TRAMITE"].unique() if str(x).strip() != ""])
                f_nov_est = fn4.selectbox("Estado Trámite:", ests_disp, key="nov_bd_est")

                imps_disp = ["TODOS"] + sorted([str(x).strip() for x in df_nov_bd["IMPACTO_OPERATIVO"].unique() if str(x).strip() != ""])
                f_nov_imp = fn5.selectbox("Impacto Operativo:", imps_disp, key="nov_bd_imp")

                df_nov_filt = df_nov_bd.copy()
                if busq_nov:
                    mask_n = (
                        df_nov_filt["CEDULA"].str.upper().str.contains(busq_nov, na=False, regex=False)
                        | df_nov_filt["NOMBRE"].str.upper().str.contains(busq_nov, na=False, regex=False)
                        | df_nov_filt["APELLIDO"].str.upper().str.contains(busq_nov, na=False, regex=False)
                        | df_nov_filt["POSIC"].str.upper().str.contains(busq_nov, na=False, regex=False)
                        | df_nov_filt["ID_NOVEDAD"].str.upper().str.contains(busq_nov, na=False, regex=False)
                    )
                    df_nov_filt = df_nov_filt[mask_n]
                if f_nov_tipo != "TODOS":
                    df_nov_filt = df_nov_filt[df_nov_filt["TIPO_NOVEDAD"].astype(str).str.strip() == f_nov_tipo]
                if f_nov_cen != "TODOS":
                    df_nov_filt = df_nov_filt[df_nov_filt["ASIGNADO_CENTRO"].astype(str).str.strip() == f_nov_cen]
                if f_nov_est != "TODOS":
                    df_nov_filt = df_nov_filt[df_nov_filt["ESTADO_TRAMITE"].astype(str).str.strip() == f_nov_est]
                if f_nov_imp != "TODOS":
                    df_nov_filt = df_nov_filt[df_nov_filt["IMPACTO_OPERATIVO"].astype(str).str.strip() == f_nov_imp]

                cn_info, cn_dl = st.columns([3.5, 1.5])
                cn_info.markdown(
                    f"**Pestaña:** `{PESTANA_NOVEDADES}` · **Consulta filtrada:** `{len(df_nov_filt)}` de `{len(df_nov_bd)}` registros (27 columnas)"
                )
                cn_dl.download_button(
                    label=f"📥 Descargar Consulta ({len(df_nov_filt)} reg.)",
                    data=convertir_df_a_excel(df_nov_filt, "Novedades_RRHH"),
                    file_name=f"Consulta_Novedades_RRHH_{hoy_pa.strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    disabled=df_nov_filt.empty,
                    key="nov_bd_dl",
                )

                st.dataframe(df_nov_filt, use_container_width=True, height=520)

            st.markdown("</div>", unsafe_allow_html=True)

        with tab_bd_sanciones:
            df_san_bd = leer_pestana_df(PESTANA_SANCIONES, COLUMNAS_SANCIONES)
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)

            if df_san_bd.empty:
                st.info(
                    f"La pestaña **`{PESTANA_SANCIONES}`** aún no tiene registros cargados. "
                    "Puedes agregarlos desde el módulo **⚖️ Sanciones y Expediente**."
                )
            else:
                fs1, fs2, fs3, fs4, fs5 = st.columns([2, 1, 1, 1, 1])
                busq_san = fs1.text_input(
                    "🔎 Buscar por Cédula, Nombre, Apellido, Posic., ID o Resolución:",
                    key="san_bd_busq",
                ).strip().upper()

                cats_s_disp = ["TODOS"] + sorted([str(x).strip() for x in df_san_bd["CATEGORIA_DOC"].unique() if str(x).strip() != ""])
                f_san_cat = fs2.selectbox("Categoría:", cats_s_disp, key="san_bd_cat")

                grav_s_disp = ["TODOS"] + sorted([str(x).strip() for x in df_san_bd["GRAVEDAD"].unique() if str(x).strip() != ""])
                f_san_grav = fs3.selectbox("Gravedad:", grav_s_disp, key="san_bd_grav")

                cen_s_disp = ["TODOS"] + sorted([str(x).strip() for x in df_san_bd["ASIGNADO_CENTRO"].unique() if str(x).strip() != ""])
                f_san_cen = fs4.selectbox("Centro:", cen_s_disp, key="san_bd_cen")

                est_s_disp = ["TODOS"] + sorted([str(x).strip() for x in df_san_bd["ESTADO_EXPEDIENTE"].unique() if str(x).strip() != ""])
                f_san_est = fs5.selectbox("Estado:", est_s_disp, key="san_bd_est")

                df_san_filt = df_san_bd.copy()
                if busq_san:
                    mask_s = (
                        df_san_filt["CEDULA"].str.upper().str.contains(busq_san, na=False, regex=False)
                        | df_san_filt["NOMBRE"].str.upper().str.contains(busq_san, na=False, regex=False)
                        | df_san_filt["APELLIDO"].str.upper().str.contains(busq_san, na=False, regex=False)
                        | df_san_filt["POSIC"].str.upper().str.contains(busq_san, na=False, regex=False)
                        | df_san_filt["ID_EXPEDIENTE"].str.upper().str.contains(busq_san, na=False, regex=False)
                        | df_san_filt["NUM_RESOLUCION_EXP"].str.upper().str.contains(busq_san, na=False, regex=False)
                    )
                    df_san_filt = df_san_filt[mask_s]
                if f_san_cat != "TODOS":
                    df_san_filt = df_san_filt[df_san_filt["CATEGORIA_DOC"].astype(str).str.strip() == f_san_cat]
                if f_san_grav != "TODOS":
                    df_san_filt = df_san_filt[df_san_filt["GRAVEDAD"].astype(str).str.strip() == f_san_grav]
                if f_san_cen != "TODOS":
                    df_san_filt = df_san_filt[df_san_filt["ASIGNADO_CENTRO"].astype(str).str.strip() == f_san_cen]
                if f_san_est != "TODOS":
                    df_san_filt = df_san_filt[df_san_filt["ESTADO_EXPEDIENTE"].astype(str).str.strip() == f_san_est]

                cs_info, cs_dl = st.columns([3.5, 1.5])
                cs_info.markdown(
                    f"**Pestaña:** `{PESTANA_SANCIONES}` · **Consulta filtrada:** `{len(df_san_filt)}` de `{len(df_san_bd)}` registros (24 columnas)"
                )
                cs_dl.download_button(
                    label=f"📥 Descargar Consulta ({len(df_san_filt)} reg.)",
                    data=convertir_df_a_excel(df_san_filt, "Sanciones_y_Expediente"),
                    file_name=f"Consulta_Sanciones_Expediente_{hoy_pa.strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    disabled=df_san_filt.empty,
                    key="san_bd_dl",
                )

                st.dataframe(
                    df_san_filt,
                    use_container_width=True,
                    height=520,
                    column_config={
                        "ENLACE_DOCUMENTO_DRIVE": st.column_config.LinkColumn("Documento Drive", display_text="📎 Abrir respaldo")
                    },
                )

            st.markdown("</div>", unsafe_allow_html=True)

        with tab_bd_control_15d:
            df_nov_c15 = leer_pestana_df(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
            df_san_c15 = leer_pestana_df(PESTANA_SANCIONES, COLUMNAS_SANCIONES)

            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.info(
                "⚠️ **NOTIFICACIÓN DE CONTROL LEGAL (15 DÍAS PERMISO):** "
                "Unidades con **10–14 días** entran en alerta preventiva; **≥15 días** requieren revisión de RR. HH."
            )

            c15_1, c15_2, c15_3, c15_4 = st.columns([1.2, 1.2, 1.2, 1.4])
            periodo_15d = c15_1.selectbox(
                "Rango de Fecha / Período:",
                ["Año actual", "Últimos 6 meses", "Últimos 12 meses", "Todo el historial"],
                key="c15_periodo",
            )

            if centro_fijo_sesion:
                centro_15d = c15_2.selectbox(
                    "Centro:",
                    [centro_fijo_sesion],
                    disabled=True,
                    key="c15_centro_lock",
                )
            else:
                centro_15d = c15_2.selectbox(
                    "Centro:",
                    ["TODOS"] + lista_centros_8,
                    key="c15_centro",
                )

            alerta_15d = c15_3.selectbox(
                "Filtrar por Alerta:",
                ["TODAS", "EXCEDIDO / EN TOPE", "POR VENCER", "DENTRO DE LEY"],
                key="c15_alerta",
            )
            busq_15d = c15_4.text_input(
                "Buscar unidad (Cédula, Nombre, Posición):",
                key="c15_busq",
            ).strip().upper()

            f_desde_15d = None
            if periodo_15d == "Año actual":
                f_desde_15d = date(hoy_pa.year, 1, 1)
            elif periodo_15d == "Últimos 6 meses":
                f_desde_15d = hoy_pa - timedelta(days=183)
            elif periodo_15d == "Últimos 12 meses":
                f_desde_15d = hoy_pa - timedelta(days=365)

            df_res_15d = construir_cuadro_estadistico_15d(
                df_nov=df_nov_c15,
                df_san=df_san_c15,
                fecha_desde=f_desde_15d,
                fecha_hasta=hoy_pa,
                centro_filtro=centro_15d,
            )

            if df_res_15d.empty:
                st.info("No hay permisos, incapacidades ni arrestos acumulados para el período y centro seleccionados.")
            else:
                df_vis_15d = df_res_15d.copy()
                if alerta_15d != "TODAS":
                    df_vis_15d = df_vis_15d[
                        df_vis_15d["ALERTA 15D"].str.upper().str.contains(alerta_15d, na=False, regex=False)
                    ]
                if busq_15d:
                    m15 = (
                        df_vis_15d["ID / POSIC"].str.upper().str.contains(busq_15d, na=False, regex=False)
                        | df_vis_15d["NOMBRE Y APELLIDO"].str.upper().str.contains(busq_15d, na=False, regex=False)
                        | df_vis_15d["CÉDULA"].str.upper().str.contains(busq_15d, na=False, regex=False)
                    )
                    df_vis_15d = df_vis_15d[m15]

                tot_perm_d = int(df_vis_15d["DÍAS PERMISO (ACUM.)"].sum())
                cnt_exced = int(df_vis_15d["ALERTA 15D"].str.contains("EXCEDIDO", na=False).sum())
                cnt_por_v = int(df_vis_15d["ALERTA 15D"].str.contains("POR VENCER", na=False).sum())
                tot_arr_casos = int(df_vis_15d["ARRESTOS (CASOS / DÍAS)"].apply(lambda x: int(str(x).split("/")[0].strip())).sum())
                tot_arr_dias = int(df_vis_15d["ARRESTOS (CASOS / DÍAS)"].apply(lambda x: int(str(x).split("/")[1].strip())).sum())

                k15_1, k15_2, k15_3, k15_4 = st.columns(4)
                k15_1.metric("Total Días Permiso", f"{tot_perm_d:,}")
                k15_2.metric("Excedidos / Tope (≥15d)", f"{cnt_exced}")
                k15_3.metric("Por Vencer (10-14d)", f"{cnt_por_v}")
                k15_4.metric("Arrestos (Casos / Días)", f"{tot_arr_casos} / {tot_arr_dias}")

                c15_dl1, c15_dl2 = st.columns([3.5, 1.5])
                c15_dl1.markdown(f"**Unidades listadas:** `{len(df_vis_15d)}` · **Alcance:** `{centro_fijo_sesion or centro_15d}`")
                c15_dl2.download_button(
                    label="📥 Descargar Reporte Excel",
                    data=convertir_df_a_excel(df_vis_15d, "Control_15d_Arrestos"),
                    file_name=f"Control_15d_Arrestos_{hoy_pa.strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True,
                    key="dl_c15_xlsx",
                )

                st.dataframe(df_vis_15d, use_container_width=True, hide_index=True, height=440)

            st.markdown("</div>", unsafe_allow_html=True)
        
    # ==========================================
    # MÓDULO 5B: SANCIONES, ARRESTOS Y EXPEDIENTE DOCUMENTAL
    # ==========================================
    elif modulo_activo == "⚖️ Sanciones y Expediente":
        col_sn1, col_sn2 = st.columns([5, 1])
        with col_sn1:
            st.markdown(
                "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>⚖️ SANCIONES, ARRESTOS Y EXPEDIENTE DOCUMENTAL</h1>",
                unsafe_allow_html=True,
            )
        with col_sn2:
            st.write("")
            if st.button("🔄 Actualizar", use_container_width=True, key="btn_sync_sanciones"):
                leer_pestana_df.clear()
                st.rerun()

        if "san_form_reset" not in st.session_state:
            st.session_state.san_form_reset = 0
        san_reset_n = st.session_state.san_form_reset

        if st.session_state.get("san_msg_ok"):
            st.success(st.session_state.pop("san_msg_ok"))

        lista_categorias_exp = [
            "ARRESTO",
            "SANCIÓN / AMONESTACIÓN",
            "MEMORANDO",
            "FELICITACIÓN",
            "DOCUMENTO VARIOS",
            "EVALUACIÓN / INFORME",
        ]
        lista_gravedad_exp = ["N/A", "LEVE", "GRAVE", "GRAVÍSIMA"]
        lista_estados_exp = [
            "EN TRÁMITE",
            "EN CUMPLIMIENTO",
            "CUMPLIDO",
            "APELADO",
            "ARCHIVADO",
            "ANULADO",
        ]

        tab_san_dash, tab_san_reg = st.tabs([
            "📊 1. MINI-DASHBOARD DISCIPLINARIO Y ACTUALIZACIÓN",
            "📝 2. REGISTRAR SANCIÓN, ARRESTO O DOCUMENTO",
        ])

        with tab_san_dash:
            df_san_live = leer_pestana_df(PESTANA_SANCIONES, COLUMNAS_SANCIONES)
            st.markdown('<div class="neon-card">', unsafe_allow_html=True)

            if df_san_live.empty:
                st.info(f"Aún no hay expedientes registrados en **`{PESTANA_SANCIONES}`**. Usa la pestaña 2 para cargar el primero.")
            else:
                df_s = df_san_live.copy()
                df_s["_CAT"] = df_s["CATEGORIA_DOC"].apply(_dash_norm_txt)
                df_s["_EST"] = df_s["ESTADO_EXPEDIENTE"].apply(_dash_norm_txt)
                df_s["_CEN"] = df_s["ASIGNADO_CENTRO"].apply(
                    lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
                )
                df_s["_DIAS"] = pd.to_numeric(df_s["DIAS_SANCION_ARRESTO"], errors="coerce").fillna(0).astype(int)

                tot_exp = len(df_s)
                act_sanc = int(
                    (df_s["_CAT"].isin(["ARRESTO", "SANCIÓN / AMONESTACIÓN"]) & df_s["_EST"].isin(["EN TRÁMITE", "EN CUMPLIMIENTO"])).sum()
                )
                tot_dias_arr = int(df_s["_DIAS"].sum())
                tot_felic = int((df_s["_CAT"] == "FELICITACIÓN").sum())
                tot_docs_drv = int(df_s["ENLACE_DOCUMENTO_DRIVE"].astype(str).str.startswith("http").sum())

                sk1, sk2, sk3, sk4, sk5 = st.columns(5)
                sk1.metric("Total Expedientes", f"{tot_exp}")
                sk2.metric("Sanciones / Arrestos Activos", f"{act_sanc}")
                sk3.metric("Total Días Arresto/Sanción", f"{tot_dias_arr}")
                sk4.metric("Felicitaciones / Méritos", f"{tot_felic}")
                sk5.metric("Con Respaldo Drive", f"{tot_docs_drv}")

                st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

                rows_cat_s = []
                for cat_n in lista_categorias_exp:
                    sub_cat = df_s[df_s["_CAT"] == cat_n]
                    cnt_c = len(sub_cat)
                    rows_cat_s.append({
                        "CATEGORÍA": cat_n,
                        "REGISTROS": cnt_c,
                        "DÍAS ACUM.": int(sub_cat["_DIAS"].sum()),
                        "EN TRÁMITE / CUMPL.": int(sub_cat["_EST"].isin(["EN TRÁMITE", "EN CUMPLIMIENTO"]).sum()),
                        "CUMPLIDO / ARCH.": int(sub_cat["_EST"].isin(["CUMPLIDO", "ARCHIVADO"]).sum()),
                        "% DEL TOTAL": f"{(cnt_c / tot_exp * 100.0):.1f}%" if tot_exp > 0 else "0.0%",
                    })

                rows_cen_s = []
                for cen_n in lista_centros_8:
                    sub_ce = df_s[df_s["_CEN"] == cen_n]
                    rows_cen_s.append({
                        "CENTRO": cen_n,
                        "ARRESTO": int((sub_ce["_CAT"] == "ARRESTO").sum()),
                        "SANCIÓN": int((sub_ce["_CAT"] == "SANCIÓN / AMONESTACIÓN").sum()),
                        "MEMORANDO": int((sub_ce["_CAT"] == "MEMORANDO").sum()),
                        "FELICITACIÓN": int((sub_ce["_CAT"] == "FELICITACIÓN").sum()),
                        "DOCS VARIOS": int((sub_ce["_CAT"] == "DOCUMENTO VARIOS").sum()),
                        "EVALUACIÓN": int((sub_ce["_CAT"] == "EVALUACIÓN / INFORME").sum()),
                        "TOTAL": len(sub_ce),
                    })

                cs_izq, cs_der = st.columns([1.05, 1.35])
                with cs_izq:
                    st.markdown("<h3 style='color: #00ffff;'>📋 1. Resumen por Categoría</h3>", unsafe_allow_html=True)
                    st.dataframe(pd.DataFrame(rows_cat_s), use_container_width=True, hide_index=True)
                with cs_der:
                    st.markdown("<h3 style='color: #00ffff;'>🏢 2. Expedientes por Centro Operativo</h3>", unsafe_allow_html=True)
                    st.dataframe(pd.DataFrame(rows_cen_s), use_container_width=True, hide_index=True)

                st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)
                st.markdown("<h3 style='color: #00ffff;'>✏️ Actualizar Estado o Agregar Enlace Drive</h3>", unsafe_allow_html=True)

                idx_exp_upd = st.selectbox(
                    "Selecciona el expediente a actualizar:",
                    list(df_san_live.index),
                    format_func=lambda i: (
                        f"{df_san_live.loc[i, 'ID_EXPEDIENTE']} | {df_san_live.loc[i, 'CATEGORIA_DOC']} | "
                        f"{df_san_live.loc[i, 'RANGO']} {df_san_live.loc[i, 'NOMBRE']} {df_san_live.loc[i, 'APELLIDO']} "
                        f"({df_san_live.loc[i, 'ESTADO_EXPEDIENTE']})"
                    ),
                    key="san_upd_sel",
                )
                reg_exp_u = df_san_live.loc[idx_exp_upd]
                with st.form(f"form_upd_exp_{idx_exp_upd}"):
                    u_e1, u_e2, u_e3 = st.columns([1, 1.5, 1.5])
                    est_act_e = str(reg_exp_u.get("ESTADO_EXPEDIENTE", "")).upper()
                    upd_est = u_e1.selectbox(
                        "Nuevo ESTADO_EXPEDIENTE",
                        lista_estados_exp,
                        index=lista_estados_exp.index(est_act_e) if est_act_e in lista_estados_exp else 0,
                    )
                    upd_link = u_e2.text_input("ENLACE_DOCUMENTO_DRIVE", value=str(reg_exp_u.get("ENLACE_DOCUMENTO_DRIVE", "")))
                    upd_nota = u_e3.text_input("Nota adicional de seguimiento (opcional)")

                    if st.form_submit_button("💾 Guardar Actualización del Expediente", use_container_width=True):
                        try:
                            actualizar_fila_sancion(
                                indice_df=int(idx_exp_upd),
                                nuevo_estado=upd_est,
                                nuevo_enlace=upd_link,
                                nota_extra=upd_nota,
                                usuario_actual=st.session_state.get("usuario_actual", "ADMINISTRADOR"),
                                timestamp_str=timestamp_actual,
                            )
                            st.success(f"✔️ Expediente **{reg_exp_u['ID_EXPEDIENTE']}** actualizado a **{upd_est}**.")
                            st.rerun()
                        except Exception as e_uexp:
                            st.error(f"❌ Error al actualizar el expediente: {e_uexp}")

            st.markdown("</div>", unsafe_allow_html=True)

        with tab_san_reg:
            def _opciones_y_indice_san(lista_base, valor_raw, mapa_norm=None):
                val = limpiar_valor(valor_raw)
                if not val:
                    return list(lista_base), 0
                if mapa_norm:
                    val = mapa_norm.get(val, val)
                for i_opt, opt in enumerate(lista_base):
                    if limpiar_valor(opt) == val:
                        return list(lista_base), i_opt
                return [lista_base[0], val] + list(lista_base[1:]), 1

            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown(
                "<h3 style='color: #00ffff; margin-top: 0;'>🔎 Buscar Unidad por Posición o Cédula (Autocompletar)</h3>",
                unsafe_allow_html=True,
            )
            busq_san_auto = st.text_input(
                "Ingresa la POSICIÓN o CÉDULA de la unidad y presiona Enter:",
                placeholder="Ej.: 28089 o 4-778-277",
                key=f"san_auto_buscar_{san_reset_n}",
            ).strip().upper()

            unidad_san = None
            id_match_san = "manual"

            if busq_san_auto:
                frames_s = []
                for p_src in (PESTANA_PERSONAL, PESTANA_AGREGADAS, PESTANA_JUB_PRES_TRAS):
                    df_tmp_s = leer_pestana_df(p_src, COLUMNAS_OFICIALES)
                    if not df_tmp_s.empty:
                        df_tmp_s = df_tmp_s.copy()
                        df_tmp_s["_ORIGEN_HOJA"] = p_src
                        frames_s.append(df_tmp_s)

                if frames_s:
                    df_busq_s = pd.concat(frames_s, ignore_index=True)
                    pos_s = df_busq_s["POSIC"].apply(limpiar_valor)
                    ced_s = df_busq_s["CEDULA"].apply(limpiar_valor)

                    df_hits_s = df_busq_s[(pos_s == busq_san_auto) | (ced_s == busq_san_auto)]
                    if df_hits_s.empty:
                        df_hits_s = df_busq_s[
                            pos_s.str.contains(busq_san_auto, na=False, regex=False)
                            | ced_s.str.contains(busq_san_auto, na=False, regex=False)
                        ]

                    if df_hits_s.empty:
                        st.warning(f"⚠️ No se encontró unidad con `{busq_san_auto}`. Puedes llenar los campos manualmente.")
                    elif len(df_hits_s) == 1:
                        unidad_san = df_hits_s.iloc[0]
                        id_match_san = f"{unidad_san.get('_ORIGEN_HOJA', '')}_{limpiar_valor(unidad_san.get('CEDULA', ''))}_{limpiar_valor(unidad_san.get('POSIC', ''))}"
                        st.success(
                            f"✅ Unidad cargada desde **`{unidad_san['_ORIGEN_HOJA']}`**: "
                            f"**{unidad_san.get('RANGO', '')} {unidad_san.get('NOMBRE', '')} {unidad_san.get('APELLIDO', '')}**."
                        )
                    else:
                        idx_hs = st.selectbox(
                            f"Se encontraron {len(df_hits_s)} coincidencias, selecciona la unidad:",
                            list(df_hits_s.index),
                            format_func=lambda i: (
                                f"[{df_hits_s.loc[i, '_ORIGEN_HOJA']}] {df_hits_s.loc[i, 'RANGO']} | "
                                f"POSIC: {df_hits_s.loc[i, 'POSIC']} | {df_hits_s.loc[i, 'NOMBRE']} {df_hits_s.loc[i, 'APELLIDO']} | "
                                f"CÉD: {df_hits_s.loc[i, 'CEDULA']}"
                            ),
                            key=f"san_auto_pick_{busq_san_auto}_{san_reset_n}",
                        )
                        unidad_san = df_hits_s.loc[idx_hs]
                        id_match_san = f"{unidad_san.get('_ORIGEN_HOJA', '')}_{limpiar_valor(unidad_san.get('CEDULA', ''))}_{limpiar_valor(unidad_san.get('POSIC', ''))}"
            st.markdown("</div>", unsafe_allow_html=True)
            st.write("")

            mapa_est_san = {
                "P.N": "P.N", "P.N.": "P.N", "PN": "P.N", "PNP": "P.N",
                "M.N.J": "MNJ", "M.N.J.": "MNJ", "MNJ": "MNJ",
                "SENAN": "SENAN", "SENAFRONT": "SENAFRONT", "MINSEG": "MINSEG",
            }
            s_rango_v = unidad_san.get("RANGO", "") if unidad_san is not None else ""
            s_posic_v = limpiar_valor(unidad_san.get("POSIC", "")) if unidad_san is not None else ""
            s_nom_v = limpiar_valor(unidad_san.get("NOMBRE", "")) if unidad_san is not None else ""
            s_ape_v = limpiar_valor(unidad_san.get("APELLIDO", "")) if unidad_san is not None else ""
            s_ced_v = limpiar_valor(unidad_san.get("CEDULA", "")) if unidad_san is not None else ""
            s_est_v = unidad_san.get("ESTAMENTO", "") if unidad_san is not None else ""
            s_cen_v = unidad_san.get("ASIGNADO_CENTRO", "") if unidad_san is not None else ""
            s_dep_v = unidad_san.get("DEPARTAMENTO", "") if unidad_san is not None else ""
            s_tur_v = unidad_san.get("TURNO", "") if unidad_san is not None else ""
            s_grp_v = limpiar_valor(unidad_san.get("GRUPO", "")) if unidad_san is not None else ""

            o_ran_s, i_ran_s = _opciones_y_indice_san(lista_rangos, s_rango_v, DASH_MAPA_RANGOS)
            o_est_s, i_est_s = _opciones_y_indice_san(lista_estamentos, s_est_v, mapa_est_san)
            o_cen_s, i_cen_s = _opciones_y_indice_san(lista_centros, s_cen_v, DASH_MAPA_CENTROS)
            o_dep_s, i_dep_s = _opciones_y_indice_san(lista_departamentos, s_dep_v)
            o_tur_s, i_tur_s = _opciones_y_indice_san(lista_turnos, s_tur_v)
            ks = f"{id_match_san}_{san_reset_n}"

            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='color: #00d4ff;'>1. Identificación y Ubicación (Autorrellenable)</h3>", unsafe_allow_html=True)
            c1, c2, c3, c4, c5 = st.columns(5)
            san_rango = c1.selectbox("RANGO *", o_ran_s, index=i_ran_s, key=f"san_rango_{ks}")
            san_posic = c2.text_input("POSIC", value=s_posic_v, key=f"san_posic_{ks}")
            san_nombre = c3.text_input("NOMBRE *", value=s_nom_v, key=f"san_nombre_{ks}")
            san_apellido = c4.text_input("APELLIDO *", value=s_ape_v, key=f"san_apellido_{ks}")
            san_cedula = c5.text_input("CÉDULA *", value=s_ced_v, key=f"san_cedula_{ks}")

            c6, c7, c8, c9, c10 = st.columns(5)
            san_estamento = c6.selectbox("ESTAMENTO", o_est_s, index=i_est_s, key=f"san_est_{ks}")
            san_centro = c7.selectbox("ASIGNADO_CENTRO", o_cen_s, index=i_cen_s, key=f"san_cen_{ks}")
            san_depto = c8.selectbox("DEPARTAMENTO", o_dep_s, index=i_dep_s, key=f"san_dep_{ks}")
            san_turno = c9.selectbox("TURNO", o_tur_s, index=i_tur_s, key=f"san_tur_{ks}")
            san_grupo = c10.text_input("GRUPO", value=s_grp_v, key=f"san_grp_{ks}")

            st.markdown("<h3 style='color: #00d4ff;'>2. Detalle de la Sanción, Arresto o Documento</h3>", unsafe_allow_html=True)
            d1, d2, d3, d4 = st.columns(4)
            san_cat = d1.selectbox("CATEGORIA_DOC *", lista_categorias_exp, key=f"san_cat_{san_reset_n}")
            san_grav = d2.selectbox("GRAVEDAD", lista_gravedad_exp, key=f"san_grav_{san_reset_n}")
            san_dias = d3.number_input("DIAS_SANCION_ARRESTO", min_value=0, max_value=365, value=0, step=1, key=f"san_dias_{san_reset_n}")
            san_estado = d4.selectbox("ESTADO_EXPEDIENTE", lista_estados_exp, key=f"san_estado_{san_reset_n}")

            f1, f2, f3, f4 = st.columns(4)
            san_f_hecho = f1.date_input("FECHA_HECHO_EMISION *", value=hoy_pa, key=f"san_fhecho_{san_reset_n}")
            usa_fechas_cump = f2.checkbox(
                "¿Registrar fechas de cumplimiento?",
                value=(san_cat in ("ARRESTO", "SANCIÓN / AMONESTACIÓN")),
                key=f"san_chk_cump_{san_reset_n}",
            )
            san_f_ini = f3.date_input("FECHA_INICIO_CUMPLIMIENTO", value=hoy_pa, disabled=not usa_fechas_cump, key=f"san_fini_{san_reset_n}")
            san_f_fin = f4.date_input("FECHA_FIN_CUMPLIMIENTO", value=hoy_pa, disabled=not usa_fechas_cump, key=f"san_ffin_{san_reset_n}")

            r1, r2 = st.columns(2)
            san_resol = r1.text_input("NUM_RESOLUCION_EXP", placeholder="Ej.: RES-DISC-041-2026", key=f"san_resol_{san_reset_n}")
            san_autoridad = r2.text_input("AUTORIDAD_QUE_IMPONE", placeholder="Ej.: DIRECCIÓN CON-C5 / DRP", key=f"san_aut_{san_reset_n}")
            san_motivo = st.text_area("RESUMEN_MOTIVO_ARTICULO *", height=85, key=f"san_motivo_{san_reset_n}")

            st.markdown("<h3 style='color: #00d4ff;'>3. Respaldo Digital (Google Drive)</h3>", unsafe_allow_html=True)
            dr1, dr2 = st.columns([1.4, 1.6])
            san_archivo = dr1.file_uploader(
                "📎 Adjuntar PDF o foto (carpeta 'Expedientes_CON_RRHH'):",
                type=["pdf", "png", "jpg", "jpeg"],
                key=f"san_file_{san_reset_n}",
            )
            san_enlace = dr2.text_input(
                "ENLACE_DOCUMENTO_DRIVE (o pega el enlace directo de Drive):",
                placeholder="https://drive.google.com/file/d/...",
                key=f"san_enlace_{san_reset_n}",
            )

            if st.button("💾 Guardar en Sanciones_y_Expediente", use_container_width=True, key=f"btn_guardar_san_{san_reset_n}"):
                if not san_nombre.strip() or not san_apellido.strip() or not san_cedula.strip() or san_rango == "SELECCIONAR":
                    st.error("❌ Completa Rango, Nombre, Apellido y Cédula.")
                elif not san_motivo.strip():
                    st.error("❌ Ingresa el resumen del motivo, artículo o contenido del documento.")
                elif usa_fechas_cump and san_f_fin < san_f_ini:
                    st.error("❌ La fecha fin de cumplimiento no puede ser anterior a la fecha inicio.")
                else:
                    try:
                        ws_san = obtener_o_crear_worksheet(PESTANA_SANCIONES, COLUMNAS_SANCIONES)
                        valores_san = ws_san.get_all_values()
                        correlativo_s = siguiente_correlativo_id(valores_san, f"EXP-{hoy_pa.year}")
                        id_exp = f"EXP-{hoy_pa.year}-{correlativo_s:03d}"

                        enlace_final = san_enlace.strip()
                        aviso_drive = ""
                        if san_archivo is not None and not enlace_final:
                            try:
                                ext_arch = san_archivo.name.split(".")[-1].lower()
                                nom_drive = f"{id_exp}_{limpiar_valor(san_posic) or limpiar_valor(san_cedula)}.{ext_arch}"
                                enlace_final = subir_respaldo_expediente_drive(san_archivo, nom_drive)
                            except Exception as e_drv:
                                aviso_drive = f" (Aviso Drive: {e_drv})"

                        fila_san = [
                            id_exp, timestamp_actual,
                            limpiar_valor(st.session_state.get("usuario_actual", "ADMINISTRADOR")),
                            limpiar_valor(san_rango), limpiar_valor(san_posic),
                            limpiar_valor(san_nombre), limpiar_valor(san_apellido),
                            limpiar_valor(san_cedula), limpiar_valor(san_estamento),
                            limpiar_valor(san_centro), limpiar_valor(san_depto),
                            limpiar_valor(san_turno), limpiar_valor(san_grupo),
                            limpiar_valor(san_cat), limpiar_valor(san_grav), int(san_dias),
                            str(san_f_hecho),
                            str(san_f_ini) if usa_fechas_cump else "",
                            str(san_f_fin) if usa_fechas_cump else "",
                            limpiar_valor(san_resol), limpiar_valor(san_autoridad),
                            limpiar_valor(san_estado), limpiar_valor(san_motivo), enlace_final,
                        ]
                        ws_san.append_row(fila_san, value_input_option="USER_ENTERED")
                        leer_pestana_df.clear()
                        st.session_state.san_msg_ok = f"✔️ Expediente **{id_exp}** guardado en **`{PESTANA_SANCIONES}`**.{aviso_drive}"
                        st.session_state.san_form_reset += 1
                        st.rerun()
                    except Exception as e_san:
                        st.error(f"❌ Error al guardar en `{PESTANA_SANCIONES}`: {e_san}")

            st.markdown("</div>", unsafe_allow_html=True)

    # ==========================================
    # MÓDULO 5C: HOJA MECANIZADA INTEGRAL DE PERSONAL
    # ==========================================
    elif modulo_activo == "🪪 Hoja Mecanizada":
        col_hm1, col_hm2 = st.columns([5, 1])
        with col_hm1:
            st.markdown(
                "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>🪪 HOJA MECANIZADA INTEGRAL DE PERSONAL</h1>",
                unsafe_allow_html=True,
            )
        with col_hm2:
            st.write("")
            if st.button("🔄 Actualizar", use_container_width=True, key="btn_sync_hm"):
                leer_pestana_df.clear()
                st.rerun()

        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.caption(
            "Genera la ficha integral oficial con los **60 campos completos** de la unidad, "
            "cruzada automáticamente con sus **Permisos/Incapacidades/Licencias/Vacaciones** y su **Cuadro Disciplinario/Sanciones**."
        )

        hb1, hb2 = st.columns([2, 1.3])
        busq_hm = hb1.text_input(
            "🔎 Ingresa Posición, Cédula, Nombre o Apellido de la unidad (y presiona Enter):",
            placeholder="Ej.: 28089 o 4-778-277",
            key="hm_buscar",
        ).strip().upper()
        foto_hm = hb2.file_uploader(
            "📷 Foto carnet de la unidad (opcional):",
            type=["png", "jpg", "jpeg"],
            key="hm_foto_up",
        )

        if not busq_hm:
            st.info("Escribe la **Posición, Cédula, Nombre o Apellido** de la unidad para generar su Hoja Mecanizada.")
        else:
            frames_hm = []
            for p_src in (PESTANA_PERSONAL, PESTANA_AGREGADAS, PESTANA_JUB_PRES_TRAS):
                df_tmp_hm = leer_pestana_df(p_src, COLUMNAS_OFICIALES)
                if not df_tmp_hm.empty:
                    df_tmp_hm = df_tmp_hm.copy()
                    df_tmp_hm["_ORIGEN_HOJA"] = p_src
                    frames_hm.append(df_tmp_hm)

            if not frames_hm:
                st.warning("⚠️ No hay datos cargados en las pestañas de personal.")
            else:
                df_all_hm = pd.concat(frames_hm, ignore_index=True)
                mask_hm = (
                    df_all_hm["POSIC"].apply(limpiar_valor).str.contains(busq_hm, na=False, regex=False)
                    | df_all_hm["CEDULA"].apply(limpiar_valor).str.contains(busq_hm, na=False, regex=False)
                    | df_all_hm["NOMBRE"].apply(limpiar_valor).str.contains(busq_hm, na=False, regex=False)
                    | df_all_hm["APELLIDO"].apply(limpiar_valor).str.contains(busq_hm, na=False, regex=False)
                )
                df_hits_hm = df_all_hm[mask_hm]

                if df_hits_hm.empty:
                    st.warning(f"⚠️ No se encontró ninguna unidad con el criterio `{busq_hm}`.")
                else:
                    idx_hm = st.selectbox(
                        f"Selecciona la unidad ({len(df_hits_hm)} coincidencia(s)):",
                        list(df_hits_hm.index),
                        format_func=lambda i: (
                            f"[{df_hits_hm.loc[i, '_ORIGEN_HOJA']}] {df_hits_hm.loc[i, 'RANGO']} | "
                            f"POSIC: {df_hits_hm.loc[i, 'POSIC']} | {df_hits_hm.loc[i, 'NOMBRE']} {df_hits_hm.loc[i, 'APELLIDO']} | "
                            f"CÉD: {df_hits_hm.loc[i, 'CEDULA']}"
                        ),
                        key=f"hm_sel_{busq_hm}",
                    )
                    u_sel = df_hits_hm.loc[idx_hm]
                    ced_hm = limpiar_valor(u_sel.get("CEDULA", ""))
                    pos_hm = limpiar_valor(u_sel.get("POSIC", ""))
                    orig_hm = str(u_sel.get("_ORIGEN_HOJA", ""))

                    df_nov_all = leer_pestana_df(PESTANA_NOVEDADES, COLUMNAS_NOVEDADES)
                    if not df_nov_all.empty:
                        m_nv = (
                            (df_nov_all["CEDULA"].apply(limpiar_valor) == ced_hm) if ced_hm else False
                        ) | (
                            (df_nov_all["POSIC"].apply(limpiar_valor) == pos_hm) if pos_hm else False
                        )
                        df_nov_u = df_nov_all[m_nv].copy()
                    else:
                        df_nov_u = pd.DataFrame(columns=COLUMNAS_NOVEDADES)

                    df_san_all = leer_pestana_df(PESTANA_SANCIONES, COLUMNAS_SANCIONES)
                    if not df_san_all.empty:
                        m_sn = (
                            (df_san_all["CEDULA"].apply(limpiar_valor) == ced_hm) if ced_hm else False
                        ) | (
                            (df_san_all["POSIC"].apply(limpiar_valor) == pos_hm) if pos_hm else False
                        )
                        df_san_u = df_san_all[m_sn].copy()
                    else:
                        df_san_u = pd.DataFrame(columns=COLUMNAS_SANCIONES)

                    foto_b64_str = base64.b64encode(foto_hm.getvalue()).decode() if foto_hm is not None else ""
                    foto_mime_str = (foto_hm.type or "image/png") if foto_hm is not None else "image/png"
                    usr_emite = st.session_state.get("usuario_actual", "ADMINISTRADOR")

                    html_doc = generar_html_hoja_mecanizada(
                        u_sel.to_dict(), orig_hm, df_nov_u, df_san_u, usr_emite, timestamp_actual, foto_b64_str, foto_mime_str
                    )
                    xlsx_doc = generar_excel_hoja_mecanizada(
                        u_sel.to_dict(), orig_hm, df_nov_u, df_san_u, usr_emite, timestamp_actual
                    )

                    base_fname = f"Hoja_Mecanizada_{pos_hm or ced_hm}_{limpiar_valor(u_sel.get('APELLIDO', '')).replace(' ', '_')}_{hoy_pa.strftime('%Y%m%d')}"
                    bd1, bd2 = st.columns(2)
                    bd1.download_button(
                        "📥 Descargar Hoja Mecanizada (HTML / Imprimir a PDF)",
                        data=html_doc.encode("utf-8"),
                        file_name=f"{base_fname}.html",
                        mime="text/html",
                        use_container_width=True,
                        key=f"hm_dl_html_{idx_hm}",
                    )
                    bd2.download_button(
                        "📥 Descargar Hoja Mecanizada (Excel Oficial .xlsx)",
                        data=xlsx_doc,
                        file_name=f"{base_fname}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True,
                        key=f"hm_dl_xlsx_{idx_hm}",
                    )

                    st.caption("💡 Haz clic en **🖨️ Imprimir / Guardar en PDF** dentro de la vista previa para imprimir directo o guardar como PDF oficial en tamaño Carta.")
                    components.html(html_doc, height=960, scrolling=True)

        st.markdown("</div>", unsafe_allow_html=True)

    # ==========================================
    # MÓDULO 6: CHAT INSTITUCIONAL EN VIVO
    # ==========================================
    elif modulo_activo == "💬 Chat Institucional":
        col_ch1, col_ch2 = st.columns([5, 1])
        with col_ch1:
            st.markdown(
                "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>💬 CHAT INSTITUCIONAL EN VIVO — CON-C5</h1>",
                unsafe_allow_html=True,
            )
        with col_ch2:
            st.write("")
            if st.button("🔄 Actualizar Chat", use_container_width=True, key="btn_sync_chat"):
                leer_chat_df.clear()
                st.rerun()

        st.markdown('<div class="neon-card">', unsafe_allow_html=True)
        st.caption(
            "Sala compartida en tiempo real para todos los usuarios conectados. "
            "Los mensajes se sincronizan automáticamente cada 10 segundos y quedan guardados en **`Chat_Institucional`**."
        )

        cf_c1, cf_c2, cf_c3 = st.columns([1.2, 1, 2])
        filtro_periodo_chat = cf_c1.selectbox(
            "📅 Mostrar mensajes:",
            ["Solo hoy", "Últimos 3 días", "Últimos 7 días", "Todo el historial"],
            index=0,
            key="chat_filtro_periodo",
        )
        filtro_prio_chat = cf_c2.selectbox(
            "🏷️ Prioridad:",
            ["TODOS", "NORMAL", "URGENTE"],
            index=0,
            key="chat_filtro_prio",
        )
        busq_chat = cf_c3.text_input(
            "🔎 Buscar en el chat (usuario o palabra clave):",
            key="chat_busqueda",
        ).strip().upper()

        usuario_sesion_chat = limpiar_valor(st.session_state.get("usuario_actual", "USUARIO"))

        def _renderizar_historial_chat():
            df_c = leer_chat_df()
            if df_c.empty:
                st.info("💬 Aún no hay mensajes en la sala. Escribe el primer mensaje abajo.")
                return

            df_ver = df_c.copy()
            hoy_dt_pa = datetime.now(pytz.timezone("America/Panama")).date()
            if filtro_periodo_chat == "Solo hoy":
                df_ver = df_ver[df_ver["TIMESTAMP"].astype(str).str.startswith(hoy_dt_pa.strftime("%Y-%m-%d"))]
            elif filtro_periodo_chat == "Últimos 3 días":
                limite_str = (hoy_dt_pa - timedelta(days=2)).strftime("%Y-%m-%d")
                df_ver = df_ver[df_ver["TIMESTAMP"].astype(str).str.slice(0, 10) >= limite_str]
            elif filtro_periodo_chat == "Últimos 7 días":
                limite_str = (hoy_dt_pa - timedelta(days=6)).strftime("%Y-%m-%d")
                df_ver = df_ver[df_ver["TIMESTAMP"].astype(str).str.slice(0, 10) >= limite_str]

            if filtro_prio_chat != "TODOS":
                df_ver = df_ver[df_ver["PRIORIDAD"].astype(str).str.upper() == filtro_prio_chat]

            if busq_chat:
                mask_ch = (
                    df_ver["USUARIO"].astype(str).str.upper().str.contains(busq_chat, na=False, regex=False)
                    | df_ver["MENSAJE"].astype(str).str.upper().str.contains(busq_chat, na=False, regex=False)
                )
                df_ver = df_ver[mask_ch]

            if df_ver.empty:
                st.info("No hay mensajes que coincidan con el filtro seleccionado.")
                return

            df_ver = df_ver.tail(100)
            bloques_html = []
            for _, row_m in df_ver.iterrows():
                ts_m = html.escape(str(row_m.get("TIMESTAMP", "")))
                usr_m = html.escape(str(row_m.get("USUARIO", "")))
                prio_m = str(row_m.get("PRIORIDAD", "NORMAL")).strip().upper()
                msg_m = html.escape(str(row_m.get("MENSAJE", ""))).replace("\n", "<br>")

                es_mio = limpiar_valor(row_m.get("USUARIO", "")) == usuario_sesion_chat
                es_urg = prio_m == "URGENTE"

                if es_urg:
                    borde = "#ff4b4b"
                    fondo = "rgba(120, 20, 30, 0.55)"
                    badge = "<span style='background:#ff4b4b;color:#fff;padding:2px 7px;border-radius:6px;font-size:11px;font-weight:bold;margin-left:6px;'>🚨 URGENTE</span>"
                elif es_mio:
                    borde = "#00d4ff"
                    fondo = "rgba(0, 140, 180, 0.30)"
                    badge = ""
                else:
                    borde = "#3a6ea5"
                    fondo = "rgba(25, 35, 55, 0.78)"
                    badge = ""

                margen_lado = "margin-left: 12%;" if es_mio else "margin-right: 12%;"
                bloques_html.append(
                    f"<div style='{margen_lado} background:{fondo}; border-left:4px solid {borde}; "
                    f"border-radius:10px; padding:10px 14px; margin-bottom:10px;'>"
                    f"<div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>"
                    f"<span style='color:#00ffff; font-weight:bold; font-size:13px;'>👤 {usr_m}{badge}</span>"
                    f"<span style='color:#b8d8e8; font-size:11px;'>🕒 {ts_m}</span>"
                    f"</div>"
                    f"<div style='color:#ffffff; font-size:14px; line-height:1.45;'>{msg_m}</div>"
                    f"</div>"
                )

            st.markdown(
                f"<div style='max-height:420px; overflow-y:auto; padding:12px; "
                f"background:rgba(5,10,20,0.65); border:1px solid #00d4ff; border-radius:12px;'>"
                f"{''.join(bloques_html)}</div>",
                unsafe_allow_html=True,
            )

        _frag_chat = getattr(st, "fragment", getattr(st, "experimental_fragment", None))
        if _frag_chat is not None:
            @_frag_chat(run_every=10)
            def _panel_chat_en_vivo():
                _renderizar_historial_chat()

            _panel_chat_en_vivo()
        else:
            _renderizar_historial_chat()

        st.markdown("<hr style='border:1px dashed #00d4ff;'>", unsafe_allow_html=True)

        with st.form("form_enviar_mensaje_chat", clear_on_submit=True):
            ec1, ec2 = st.columns([1, 4])
            prio_envio = ec1.selectbox("Prioridad:", ["NORMAL", "URGENTE"], index=0)
            texto_envio = ec2.text_input(
                f"Escribe tu mensaje como {usuario_sesion_chat}:",
                placeholder="Ej.: Confirmado relevo del Grupo B en CON sin novedades...",
            )
            btn_enviar_chat = st.form_submit_button("📨 Enviar Mensaje a Todos los Conectados", use_container_width=True)

            if btn_enviar_chat:
                if not texto_envio.strip():
                    st.warning("⚠️ Escribe un mensaje antes de enviarlo.")
                else:
                    try:
                        ts_envio = datetime.now(tz_pa).strftime("%Y-%m-%d %H:%M:%S")
                        enviar_mensaje_chat(
                            usuario=usuario_sesion_chat,
                            prioridad=prio_envio,
                            mensaje=texto_envio,
                            timestamp_str=ts_envio,
                        )
                        st.rerun()
                    except Exception as e_chat:
                        st.error(f"❌ Error al enviar el mensaje: {e_chat}")

        st.markdown("</div>", unsafe_allow_html=True)

    # ==========================================
    # MÓDULO 7: MÓDULO DE OPERACIÓN (EXCLUSIVO ADMINISTRADOR)
    # ==========================================
    elif modulo_activo == "🛠️ Módulo de Operación":
        if not es_admin:
            st.error("⛔ Acceso restringido: este módulo es exclusivo para usuarios **ADMINISTRADOR**.")
        else:
            col_op1, col_op2 = st.columns([5, 1])
            with col_op1:
                st.markdown(
                    "<h1 style='color: #00d4ff; text-shadow: 0 0 12px #00d4ff;'>🛠️ MÓDULO DE OPERACIÓN — CUADRO EXCEL EDITABLE</h1>",
                    unsafe_allow_html=True,
                )
            with col_op2:
                st.write("")
                if st.button("🔄 Recargar Hojas", use_container_width=True, key="btn_sync_mod_op"):
                    leer_pestana_df.clear()
                    st.rerun()

            st.markdown('<div class="neon-card">', unsafe_allow_html=True)
            st.caption(
                "Edita directamente cualquier celda en el cuadro tipo Excel para **`Plan_de_Recojo`** o **`Unidades_Agregadas`**. "
                "Al guardar, se actualizan las filas en Google Sheets, se recalculan fórmulas y se reordena por jerarquía de RANGO + POSIC."
            )

            op_c1, op_c2, op_c3 = st.columns([1.4, 1.4, 2.2])
            hoja_op_sel = op_c1.selectbox(
                "Selecciona la base de datos:",
                [PESTANA_PERSONAL, PESTANA_AGREGADAS],
                key="op_excel_hoja_sel",
            )
            filtro_centro_op = op_c2.selectbox(
                "Filtrar por Centro:",
                ["TODOS"] + lista_centros_8,
                key="op_excel_centro_f",
            )
            busq_op_excel = op_c3.text_input(
                "🔎 Filtrar filas por Nombre, Apellido, Cédula o Posición:",
                key="op_excel_busq",
            ).strip().upper()

            df_op_base = leer_pestana_df(hoja_op_sel, COLUMNAS_OFICIALES).copy()

            if df_op_base.empty:
                st.warning(f"⚠️ La pestaña **`{hoja_op_sel}`** no tiene registros.")
            else:
                for col_o in COLUMNAS_OFICIALES:
                    if col_o not in df_op_base.columns:
                        df_op_base[col_o] = ""
                df_op_base = df_op_base[COLUMNAS_OFICIALES].astype(str)

                mask_op = pd.Series([True] * len(df_op_base), index=df_op_base.index)
                if filtro_centro_op != "TODOS":
                    centros_fila = df_op_base["ASIGNADO_CENTRO"].apply(
                        lambda x: DASH_MAPA_CENTROS.get(_dash_norm_txt(x), _dash_norm_txt(x).replace("/", ""))
                    )
                    mask_op = mask_op & (centros_fila == filtro_centro_op)

                if busq_op_excel:
                    mask_txt = (
                        df_op_base["CEDULA"].str.upper().str.contains(busq_op_excel, na=False, regex=False)
                        | df_op_base["NOMBRE"].str.upper().str.contains(busq_op_excel, na=False, regex=False)
                        | df_op_base["APELLIDO"].str.upper().str.contains(busq_op_excel, na=False, regex=False)
                        | df_op_base["POSIC"].str.upper().str.contains(busq_op_excel, na=False, regex=False)
                    )
                    mask_op = mask_op & mask_txt

                df_op_visible = df_op_base[mask_op].copy()
                st.markdown(
                    f"**Hoja activa:** `{hoja_op_sel}` · **Filas visibles en cuadro:** `{len(df_op_visible)}` de `{len(df_op_base)}` · "
                    f"**Columnas editables:** `{len(COLUMNAS_OFICIALES)}`"
                )

                editor_op_key = f"grid_excel_op_{hoja_op_sel}_{filtro_centro_op}_{busq_op_excel}"
                df_op_editado = st.data_editor(
                    df_op_visible,
                    use_container_width=True,
                    hide_index=False,
                    num_rows="dynamic",
                    height=520,
                    key=editor_op_key,
                )

                if st.button(
                    f"💾 Guardar Cambios del Cuadro Excel en {hoja_op_sel}",
                    use_container_width=True,
                    key="btn_guardar_grid_op",
                ):
                    try:
                        df_final_guardar = df_op_base.copy()
                        indices_existentes = [i for i in df_op_editado.index if i in df_final_guardar.index]
                        for idx_row in indices_existentes:
                            for col_c in COLUMNAS_OFICIALES:
                                df_final_guardar.loc[idx_row, col_c] = df_op_editado.loc[idx_row, col_c]

                        indices_nuevos = [i for i in df_op_editado.index if i not in df_final_guardar.index]
                        if indices_nuevos:
                            df_final_guardar = pd.concat(
                                [df_final_guardar, df_op_editado.loc[indices_nuevos, COLUMNAS_OFICIALES]],
                                ignore_index=True,
                            )

                        guardar_cambios_lote_personal(
                            nombre_pestana=hoja_op_sel,
                            df_original_base=df_op_base,
                            df_editado_completo=df_final_guardar,
                            usuario_actual=st.session_state.get("usuario_actual", "ADMINISTRADOR"),
                            timestamp_str=timestamp_actual,
                        )
                        st.success(f"✔️ Cambios guardados y sincronizados en **`{hoja_op_sel}`**.")
                        st.rerun()
                    except Exception as e_gop:
                        st.error(f"❌ Error al guardar los cambios del cuadro Excel: {e_gop}")

            st.markdown("</div>", unsafe_allow_html=True)
