"""
Constantes e configurações centralizadas do sistema
"""

# Configurações de UI
UI_WIDTH = 70
UI_SEPARATOR = "=" * UI_WIDTH
UI_LINE = "─" * UI_WIDTH

# Comandos do sistema
EXIT_COMMANDS = ['sair', 'exit', 'quit', 'q']
HELP_COMMANDS = ['ajuda', 'help', 'h', '?']

# Marcas de veículos suportadas
VEHICLE_BRANDS = [
    'chevrolet', 'volkswagen', 'fiat', 'ford', 'toyota', 
    'honda', 'hyundai', 'nissan', 'renault', 'jeep', 
    'volvo', 'scania', 'mercedes', 'mercedes-benz'
]

# Tipos de combustível
FUEL_TYPES = {
    'flex': ['flex', 'flexível'],
    'diesel': ['diesel', 'óleo diesel'],
    'gasolina': ['gasolina'],
    'etanol': ['etanol', 'álcool', 'alcool'],
    'híbrido': ['híbrido', 'hibrido', 'hybrid'],
    'elétrico': ['elétrico', 'eletrico', 'electric']
}

# Palavras-chave para detecção de atraso
DELAY_KEYWORDS = ['atraso', 'atrasado', 'inadimplente', 'vencido']

# Tipos de veículo
VEHICLE_TYPE_LIGHT = ['leve', 'leves']
VEHICLE_TYPE_HEAVY = ['pesado', 'pesados']

# Padrões regex para extração de quantidade
QUANTITY_PATTERNS = [
    r'(\d+)\s*(?:item|itens|registro|registros|contrato|contratos|massa|massas)',
    r'(?:massa|massas)\s+de\s+(\d+)',
    r'(\d+)\s+(?:do|de|da)',
    r'limite\s+(\d+)',
    r'top\s+(\d+)',
    r'primeiros?\s+(\d+)',
    r'últimos?\s+(\d+)'
]

# Caminhos de arquivos
DATA_DIR = 'data'
MAPPING_FILE = 'mapeamento_termos.json'
CONTRACTS_FILE = 'dados_carros_cdc.json'
DATABASE_FILE = 'database.json'

# Status de resposta
STATUS_SUCCESS = "success"
STATUS_NOT_FOUND = "not_found"
STATUS_ERROR = "error"

# Fontes de dados
SOURCE_CONTRACTS = "CONTRATOS_CDC"
SOURCE_LOCAL_DB = "LOCAL_DB"
SOURCE_NOT_FOUND = "NOT_FOUND"

# Configurações padrão
DEFAULT_PROJECT_ID = "seu-projeto"
DEFAULT_LOCATION = "us-central1"
