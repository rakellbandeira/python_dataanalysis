APP_TITLE = "Market Issues Analysis Dashboard"
APP_ICON = ""
PAGE_ICON = "📱"

#Csv requirements
REQUIRED_COLUMNS = [
    'title',
    'description',
    'model',
    'postingDate',
    'numberOfComments',
    'feature'
]

#Keyword mapping to automt.classify by issue type
ISSUE_KEYWORDS = {
    "Bateria": ["bateria", "descarrega", "carga", "energia", "battery"],
    "WiFi": ["wifi", "wireless", "conectar", "sinal", "disconnecting", "connection"],
    "Bluetooth": ["bluetooth", "wireless", "pairing"],
    "Software": ["software", "update", "atualizacao", "bugado", "travado", "update", "lag"],
    "Display": ["display", "tela", "crack", "verde", "linha", "lcd", "screen", "broken"],
    "Camera": ["camera", "câmera", "foto", "foco", "desfocando", "photo", "lens"],
    "Audio": ["som", "audio", "speaker", "som baixo", "sound", "mute"],
    "NFC": ["nfc", "near field"],
    "Sensor": ["sensor", "proximidade", "proximity"],
    "Aquecimento": ["aquecimento", "quente", "heating", "hot", "temperature"],
    "Atendimento": ["atendimento", "suporte", "support", "customer service"],
    "Touchscreen": ["touchscreen", "toque", "responde", "touch", "responsive"],
    "Botoes": ["botoes", "botão", "button"],
    "Power": ["power", "liga", "desliga", "turn on"],
}



#Interface variables
COLORS = {
    'primary': '#1f77b4',
    'secondary': '#ff7f0e',
    'success': '#2ca02c',
    'danger': '#d62728',
    'info': '#17a2b8'
}

DEFAULT_TABLE_ROWS = 20 
MAX_TABLE_ROWS = 1000   
MAX_CHART_ITEMS = 15


#Caching
CACHE_TTL = 3600


#Date format
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
DISPLAY_DATE_FORMAT = "%d/%m/%Y"