import psycopg2
import psycopg2.extras
from typing import Optional, List, Dict, Any, Tuple, Union
import logging
from abc import ABC, abstractmethod
from contextlib import contextmanager
from core.config import get_config


class DatabaseConnection:
    _instance: Optional['DatabaseConnection'] = None
    _connection: Optional[psycopg2.extensions.connection] = None
    
    def __new__(cls) -> 'DatabaseConnection':
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
        return cls._instance
    
    def __init__(self) -> None:
        """
        Initialize the database connection manager.
        
        Sets up logging and loads database configuration from environment variables.
        """
        if not hasattr(self, 'initialized'):
            self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
            self.config: Any = get_config('database')
            self.initialized: bool = True
    
    def connect(self) -> Optional[psycopg2.extensions.connection]:
        """
        Establish a connection to the PostgreSQL database.
        
        Creates a new database connection using the configuration parameters.
        Handles connection errors and logs appropriate messages.
        
        Returns:
            Optional[psycopg2.extensions.connection]: Database connection object or None if failed
            
        Raises:
            psycopg2.Error: If database connection fails
            
        Example:
            ```python
            db = DatabaseConnection()
            conn = db.connect()
            if conn:
                print("Connected successfully")
            ```
        """
        try:
            if self._connection is None or self._connection.closed:
                # Get connection parameters from config
                conn_params = self.config.get_connection_params()
                self._connection = psycopg2.connect(
                    **conn_params,
                    cursor_factory=psycopg2.extras.RealDictCursor
                )
                self.logger.info("Database connection established successfully")
            
            return self._connection
            
        except psycopg2.Error as e:
            self.logger.error(f"Database connection error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error during database connection: {e}")
            return None
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for database connections with automatic cleanup.
        
        Provides a database connection within a context manager that automatically
        handles connection cleanup and error handling.
        
        Yields:
            psycopg2.extensions.connection: Database connection object
            
        Raises:
            Exception: If connection cannot be established
            
        Example:
            ```python
            db = DatabaseConnection()
            with db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
            ```
        """
        connection = self.connect()
        if connection is None:
            raise Exception("Could not establish database connection")
        
        try:
            yield connection
        except Exception as e:
            connection.rollback()
            self.logger.error(f"Database operation error: {e}")
            raise
        finally:
            # Don't close the connection here as it's managed by the singleton
            pass
    
    def close(self) -> None:
        """
        Close the database connection.
        
        Safely closes the active database connection and logs the operation.
        """
        if self._connection and not self._connection.closed:
            self._connection.close()
            self.logger.info("Database connection closed")
    
    def check_connection(self) -> bool:
        """
        Check if the database connection is active and healthy.
        
        Tests the database connection by executing a simple query.
        
        Returns:
            bool: True if connection is healthy, False otherwise
            
        Example:
            ```python
            db = DatabaseConnection()
            if db.check_connection():
                print("Database is accessible")
            ```
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT 1")
                return True
        except Exception as e:
            self.logger.error(f"Connection check failed: {e}")
            return False


class BaseRepository(ABC):
    """
    Abstract base class for all repository implementations.
    
    This class provides common database operations and establishes the interface
    that all repository classes must implement. It follows the Repository pattern
    to abstract database access logic.
    
    Attributes:
        db (DatabaseConnection): Database connection manager
        logger (logging.Logger): Logger instance for repository operations
        table_name (str): Name of the database table (must be set by subclasses)
    
    Example:
        ```python
        class UserRepository(BaseRepository):
            def __init__(self):
                super().__init__()
                self.table_name = "users"
                
            def find_by_email(self, email: str) -> Optional[Dict[str, Any]]:
                query = "SELECT * FROM users WHERE email = %s"
                return self.execute_query(query, (email,), fetch_one=True)
        ```
    """
    
    def __init__(self) -> None:
        """
        Initialize the base repository.
        
        Sets up database connection and logging. Subclasses must set the table_name attribute.
        """
        self.db: DatabaseConnection = DatabaseConnection()
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        self.table_name: str = ""  # Must be set by subclasses
    
    def execute_query(
        self, 
        query: str, 
        params: Optional[Tuple] = None, 
        fetch_one: bool = False, 
        fetch_all: bool = True
    ) -> Optional[Union[Dict[str, Any], List[Dict[str, Any]]]]:
        """
        Execute a SELECT query and return results.
        
        Args:
            query (str): SQL query string with parameter placeholders
            params (Optional[Tuple]): Query parameters for parameterized queries
            fetch_one (bool): If True, return only the first result
            fetch_all (bool): If True, return all results (ignored if fetch_one is True)
            
        Returns:
            Optional[Union[Dict[str, Any], List[Dict[str, Any]]]]: 
                Query results as dictionary or list of dictionaries, None if no results
                
        Raises:
            psycopg2.Error: If database query fails
            
        Example:
            ```python
            # Fetch one user
            user = self.execute_query(
                "SELECT * FROM users WHERE id = %s", 
                (user_id,), 
                fetch_one=True
            )
            
            # Fetch all active users
            users = self.execute_query(
                "SELECT * FROM users WHERE active = %s", 
                (True,)
            )
            ```
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params or ())
                
                if fetch_one:
                    result = cursor.fetchone()
                    return dict(result) if result else None
                elif fetch_all:
                    results = cursor.fetchall()
                    return [dict(row) for row in results] if results else []
                else:
                    return None
                    
        except psycopg2.Error as e:
            self.logger.error(f"Query execution error: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Params: {params}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error during query execution: {e}")
            return None
    
    def execute_insert(
        self, 
        query: str, 
        params: Optional[Tuple] = None, 
        return_id: bool = True
    ) -> Optional[int]:
        """
        Execute an INSERT query and optionally return the inserted record's ID.
        
        Args:
            query (str): SQL INSERT query string
            params (Optional[Tuple]): Query parameters
            return_id (bool): If True, return the ID of the inserted record
            
        Returns:
            Optional[int]: ID of the inserted record if return_id is True, None otherwise
            
        Raises:
            psycopg2.Error: If database insert fails
            
        Example:
            ```python
            user_id = self.execute_insert(
                "INSERT INTO users (name, email) VALUES (%s, %s) RETURNING id",
                ("John Doe", "john@example.com")
            )
            ```
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params or ())
                
                if return_id:
                    result = cursor.fetchone()
                    inserted_id = result['id'] if result else None
                else:
                    inserted_id = None
                
                conn.commit()
                self.logger.info(f"Insert operation completed successfully")
                return inserted_id
                
        except psycopg2.Error as e:
            self.logger.error(f"Insert operation error: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Params: {params}")
            return None
        except Exception as e:
            self.logger.error(f"Unexpected error during insert operation: {e}")
            return None
    
    def execute_update(self, query: str, params: Optional[Tuple] = None) -> bool:
        """
        Execute an UPDATE query.
        
        Args:
            query (str): SQL UPDATE query string
            params (Optional[Tuple]): Query parameters
            
        Returns:
            bool: True if update was successful, False otherwise
            
        Example:
            ```python
            success = self.execute_update(
                "UPDATE users SET name = %s WHERE id = %s",
                ("Jane Doe", user_id)
            )
            ```
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params or ())
                conn.commit()
                
                rows_affected = cursor.rowcount
                self.logger.info(f"Update operation completed. Rows affected: {rows_affected}")
                return True
                
        except psycopg2.Error as e:
            self.logger.error(f"Update operation error: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Params: {params}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error during update operation: {e}")
            return False
    
    def execute_delete(self, query: str, params: Optional[Tuple] = None) -> bool:
        """
        Execute a DELETE query.
        
        Args:
            query (str): SQL DELETE query string
            params (Optional[Tuple]): Query parameters
            
        Returns:
            bool: True if delete was successful, False otherwise
            
        Example:
            ```python
            success = self.execute_delete(
                "DELETE FROM users WHERE id = %s",
                (user_id,)
            )
            ```
        """
        try:
            with self.db.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, params or ())
                conn.commit()
                
                rows_affected = cursor.rowcount
                self.logger.info(f"Delete operation completed. Rows affected: {rows_affected}")
                return True
                
        except psycopg2.Error as e:
            self.logger.error(f"Delete operation error: {e}")
            self.logger.error(f"Query: {query}")
            self.logger.error(f"Params: {params}")
            return False
        except Exception as e:
            self.logger.error(f"Unexpected error during delete operation: {e}")
            return False
    
    def exists(self, field: str, value: Any) -> bool:
        """
        Check if a record exists with the given field value.
        
        Args:
            field (str): Database field name to check
            value (Any): Value to search for
            
        Returns:
            bool: True if record exists, False otherwise
            
        Example:
            ```python
            if self.exists("email", "user@example.com"):
                print("User with this email already exists")
            ```
        """
        query = f"SELECT 1 FROM {self.table_name} WHERE {field} = %s LIMIT 1"
        result = self.execute_query(query, (value,), fetch_one=True)
        return result is not None
    
    def count(self, where_clause: str = "", params: Optional[Tuple] = None) -> int:
        """
        Count records in the table with optional WHERE clause.
        
        Args:
            where_clause (str): Optional WHERE clause (without the WHERE keyword)
            params (Optional[Tuple]): Parameters for the WHERE clause
            
        Returns:
            int: Number of records matching the criteria
            
        Example:
            ```python
            # Count all users
            total_users = self.count()
            
            # Count active users
            active_users = self.count("active = %s", (True,))
            ```
        """
        query = f"SELECT COUNT(*) as count FROM {self.table_name}"
        if where_clause:
            query += f" WHERE {where_clause}"
        
        result = self.execute_query(query, params, fetch_one=True)
        return result['count'] if result else 0
    
    # Abstract methods that must be implemented by subclasses
    
    @abstractmethod
    def find_by_id(self, record_id: int) -> Optional[Dict[str, Any]]:
        """
        Find a record by its ID.
        
        Args:
            record_id (int): The ID of the record to find
            
        Returns:
            Optional[Dict[str, Any]]: Record data or None if not found
        """
        pass
    
    @abstractmethod
    def find_all(self) -> List[Dict[str, Any]]:
        """
        Find all records in the table.
        
        Returns:
            List[Dict[str, Any]]: List of all records
        """
        pass
    
    @abstractmethod
    def create(self, data: Dict[str, Any]) -> Optional[int]:
        """
        Create a new record.
        
        Args:
            data (Dict[str, Any]): Record data to insert
            
        Returns:
            Optional[int]: ID of the created record or None if failed
        """
        pass
    
    @abstractmethod
    def update(self, record_id: int, data: Dict[str, Any]) -> bool:
        """
        Update an existing record.
        
        Args:
            record_id (int): ID of the record to update
            data (Dict[str, Any]): Updated data
            
        Returns:
            bool: True if update was successful, False otherwise
        """
        pass
    
    @abstractmethod
    def delete(self, record_id: int) -> bool:
        """
        Delete a record by its ID.
        
        Args:
            record_id (int): ID of the record to delete
            
        Returns:
            bool: True if delete was successful, False otherwise
        """
        pass