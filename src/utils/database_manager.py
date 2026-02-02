import psycopg2
import psycopg2.extras
from typing import Dict, List, Any, Optional, Tuple
import logging
from contextlib import contextmanager
from core.config import get_config


class DatabaseManager:
    def __init__(self, db_config: Optional[Dict[str, str]] = None):
        # Aceptar un raw dict o cargar desde el helper de core config
        if db_config is not None:
            self.db_config = db_config
        else:
            try:
                db_section = get_config('database')
                if hasattr(db_section, 'get_connection_params'):
                    self.db_config = db_section.get_connection_params()
                else:
                    self.db_config = {
                        'host': getattr(db_section, 'HOST', 'template_host'),
                        'database': getattr(db_section, 'NAME', 'template_db'),
                        'user': getattr(db_section, 'USER', 'template_user'),
                        'password': getattr(db_section, 'PASSWORD', 'password'),
                        'port': getattr(db_section, 'PORT', 'template_port'),
                    }
            except Exception:
                self.db_config = {
                    'host': 'template_host',
                    'database': 'template_db',
                    'user': 'template_user',
                    'password': 'password',
                    'port': 'template_port',
                }
        self.logger = logging.getLogger(self.__class__.__name__)
        self._connection_pool = None
    
    def get_connection(self) -> psycopg2.extensions.connection:
        try:
            connection = psycopg2.connect(
                host=self.db_config['host'],
                database=self.db_config['database'],
                user=self.db_config['user'],
                password=self.db_config['password'],
                port=self.db_config['port']
            )
            return connection
        except Exception as e:
            self.logger.error(f"Error conectando a la base de datos: {e}")
            raise
    
    @contextmanager
    def get_cursor(self, commit: bool = True):
        connection = None
        cursor = None
        try:
            connection = self.get_connection()
            cursor = connection.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            yield cursor
            
            if commit:
                connection.commit()
                
        except Exception as e:
            if connection:
                connection.rollback()
            self.logger.error(f"Error en la operación de la base de datos: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def execute_query(self, query: str, params: Optional[Tuple] = None) -> List[Dict[str, Any]]:
        try:
            with self.get_cursor(commit=False) as cursor:
                cursor.execute(query, params)
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            self.logger.error(f"Error ejecutando la consulta: {e}")
            raise
    
    def execute_batch(self, query: str, params_list: List[Tuple]) -> int:
        try:
            with self.get_cursor(commit=True) as cursor:
                psycopg2.extras.execute_batch(cursor, query, params_list)
                return cursor.rowcount
        except Exception as e:
            self.logger.error(f"Error executing batch operation: {e}")
            raise
    
    def check_connection(self) -> bool:
        try:
            with self.get_cursor(commit=False) as cursor:
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            self.logger.error(f"Error al verificar la conexion a la base de datos: {e}")
            return False
    
    def get_table_info(self, table_name: str) -> List[Dict[str, Any]]:
        try:
            query = """
                SELECT column_name, data_type, is_nullable, column_default
                FROM information_schema.columns
                WHERE table_name = %s
                ORDER BY ordinal_position
            """
            return self.execute_query(query, (table_name,))
        except Exception as e:
            self.logger.error(f"Error al obtener la informacion de la tabla {table_name}: {e}")
            return []
    
    def table_exists(self, table_name: str) -> bool:
        try:
            query = """
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = %s
                )
            """
            result = self.execute_query(query, (table_name,))
            return result[0]['exists'] if result else False
        except Exception as e:
            self.logger.error(f"Error al verificar la existencia de la tabla {table_name}: {e}")
            return False
    
    def initialize_database(self) -> bool:
        try:
            # Verificar conexion
            if not self.check_connection():
                self.logger.error("Error al conectar a la base de datos")
                return False

            # Asegurar que la tabla de usuarios tiene las columnas requeridas (maneja esquemas heredados)
            if not self.ensure_users_schema():
                self.logger.error("Error al asegurar el esquema de la tabla de usuarios")
                return False
            
            self.logger.info("Base de datos inicializada correctamente")
            return True
            
        except Exception as e:
            self.logger.error(f"Error al inicializar la base de datos: {e}")
            return False