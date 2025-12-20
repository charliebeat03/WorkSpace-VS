# config.py - Configuraciones de la aplicación
import os
from pathlib import Path

# Rutas
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / 'data'
DB_PATH = DATA_DIR / 'inventario.db'

# Configuración de la aplicación
APP_NAME = "Control de Producción y Ventas"
APP_VERSION = "1.0.0"

# Crear directorios si no existen
os.makedirs(DATA_DIR, exist_ok=True)

# Configuración de la base de datos
DATABASE_CONFIG = {
    'db_path': str(DB_PATH),
    'timeout': 30,
}