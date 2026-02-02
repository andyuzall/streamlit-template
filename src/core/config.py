import os
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class DatabaseConfig:
    """    
    Esta clase gestiona todos los parámetros de configuración relacionados con la base de datos,
    cargando valores desde variables de entorno con valores sensibles por defecto
    para entornos de desarrollo.
    
    Atributos:
        HOST (str): Nombre del servidor de la base de datos 
        NAME (str): Nombre de la base de datos 
        USER (str): Nombre de usuario de la base de datos
        PASSWORD (str): Contraseña de la base de datos
        PORT (str): Puerto de la base de datos
    """
    
    HOST: str = os.getenv('DB_HOST', 'example_host')
    NAME: str = os.getenv('DB_NAME', 'example_db')
    USER: str = os.getenv('DB_USER', 'example_user')
    PASSWORD: str = os.getenv('DB_PASSWORD', 'password')
    PORT: str = os.getenv('DB_PORT', 'example_port')
    
    @classmethod
    def get_connection_params(cls) -> Dict[str, str]:
        return {
            'host': cls.HOST,
            'database': cls.NAME,
            'user': cls.USER,
            'password': cls.PASSWORD,
            'port': cls.PORT
        }

class AppConfig:
    # Configuracion de la aplicacion
    APP_NAME: str = "Template de aplicacion"
    APP_ICON: str = "⚽"
    LAYOUT: str = "wide"
    SIDEBAR_STATE: str = "expanded"
   
    # Configuracion del entorno
    ENV: str = os.getenv('APP_ENV', 'development')
    DEBUG: bool = os.getenv('DEBUG', 'false').lower() == 'true'
    SECRET_KEY: str = os.getenv('APP_SECRET_KEY', 'default-secret-key')
    
    # Configuracion de logging
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    
    # Configuracion de sesiones
    SESSION_TIMEOUT: int = 3600  # 1 hora en segundos
    
class UIConfig:
    # Rutas de las imagenes, se agregan segun el uso
    LOGO_PATH: str = "images/logotipo.png"
    
    # Colores de la aplicacion
    PRIMARY_COLOR: str = "#1f77b4"
    SECONDARY_COLOR: str = "#ff7f0e"
    SUCCESS_COLOR: str = "#2ca02c"
    ERROR_COLOR: str = "#d62728"
    
    # Configuracion del layout
    SIDEBAR_WIDTH: int = 300
    MAIN_CONTENT_PADDING: str = "2rem"


# Instancia global de configuración
config = {
    'database': DatabaseConfig,
    'app': AppConfig,
    'ui': UIConfig
}


def get_config(section: str = None) -> Any:
    if section:
        return config.get(section)
    return config


def validate_config() -> bool:
    """
    Sin validacion por ser template, al conectarla a una BD se deven vlaidar las configuraciones.
    """
    return True