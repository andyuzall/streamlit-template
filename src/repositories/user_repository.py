"""
User Repository Module
======================

This module provides the UserRepository class for managing user-related
database operations in the DanubioApp. It implements the Repository pattern
for user data access and authentication.

Classes:
    UserRepository: Repository for user CRUD operations and authentication

Example:
    ```python
    from repositories.user_repository import UserRepository
    
    repo = UserRepository()
    user = repo.find_by_email("user@example.com")
    ```
"""

from typing import Optional, List, Dict, Any, Union, Tuple
import logging

from repositories.base_repository import BaseRepository, DatabaseConnection
from models.user import User, UserRole


class UserRepository(BaseRepository):
    """
    Repository class for user-related database operations.
    
    This class provides methods for creating, reading, updating, and deleting
    users, as well as authentication and user management operations.
    
    Attributes:
        table_name (str): Name of the users table
        logger (logging.Logger): Logger instance for user operations
    
    Example:
        ```python
        repo = UserRepository()
        
        # Find user by email
        user = repo.find_by_email("admin@example.com")
        
        # Create new user
        user_id = repo.create({
            'email': 'newuser@example.com',
            'password_hash': 'hashed_password',
            'role': UserRole.ANALYST.value,
            'is_active': True
        })
        ```
    """
    
    def __init__(self) -> None:
        """
        Initialize the user repository.
        
        Sets up the table name and inherits database connection from BaseRepository.
        """
        super().__init__()
        self.table_name: str = "users"
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
    
    def find_by_id(self, user_id: int) -> Optional[User]:
        """
        Find a user by their ID.
        
        Args:
            user_id (int): The ID of the user to find
            
        Returns:
            Optional[User]: User object if found, None otherwise
            
        Example:
            ```python
            user = repo.find_by_id(123)
            if user:
                print(f"Found user: {user.email}")
            ```
        """
        try:
            query = f"SELECT * FROM {self.table_name} WHERE id = %s"
            result = self.execute_query(query, (user_id,), fetch_one=True)
            
            if result:
                return self._map_to_user(result)
            return None
            
        except Exception as e:
            self.logger.error(f"Error finding user by ID {user_id}: {e}")
            return None
    
    def find_by_email(self, email: str) -> Optional[User]:
        """
        Find a user by their email address.
        
        Args:
            email (str): The email address to search for
            
        Returns:
            Optional[User]: User object if found, None otherwise
            
        Example:
            ```python
            user = repo.find_by_email("admin@example.com")
            if user:
                print(f"User role: {user.role}")
            ```
        """
        try:
            query = f"SELECT * FROM {self.table_name} WHERE email = %s"
            result = self.execute_query(query, (email,), fetch_one=True)
            
            if result:
                return self._map_to_user(result)
            return None
            
        except Exception as e:
            self.logger.error(f"Error finding user by email {email}: {e}")
            return None
    
    def find_all(self) -> List[User]:
        """
        Find all users in the database.
        
        Returns:
            List[User]: List of all user objects
            
        Example:
            ```python
            all_users = repo.find_all()
            print(f"Total users: {len(all_users)}")
            ```
        """
        try:
            query = f"SELECT * FROM {self.table_name} ORDER BY created_at DESC"
            results = self.execute_query(query, fetch_all=True)
            
            if results:
                return [self._map_to_user(row) for row in results]
            return []
            
        except Exception as e:
            self.logger.error(f"Error finding all users: {e}")
            return []
    
    def find_by_role(self, role: UserRole) -> List[User]:
        """
        Find all users with a specific role.
        
        Args:
            role (UserRole): The role to filter by
            
        Returns:
            List[User]: List of users with the specified role
            
        Example:
            ```python
            admins = repo.find_by_role(UserRole.ADMIN)
            for admin in admins:
                print(f"Admin: {admin.email}")
            ```
        """
        try:
            query = f"""
                SELECT * FROM {self.table_name} 
                WHERE role = %s 
                ORDER BY created_at DESC
            """
            results = self.execute_query(query, (role.value,), fetch_all=True)
            
            if results:
                return [self._map_to_user(row) for row in results]
            return []
            
        except Exception as e:
            self.logger.error(f"Error finding users by role {role}: {e}")
            return []
    
    def find_active_users(self) -> List[User]:
        """
        Find all active users in the database.
        
        Returns:
            List[User]: List of active user objects
            
        Example:
            ```python
            active_users = repo.find_active_users()
            print(f"Active users: {len(active_users)}")
            ```
        """
        try:
            query = f"""
                SELECT * FROM {self.table_name} 
                WHERE is_active = true 
                ORDER BY created_at DESC
            """
            results = self.execute_query(query, fetch_all=True)
            
            if results:
                return [self._map_to_user(row) for row in results]
            return []
            
        except Exception as e:
            self.logger.error(f"Error finding active users: {e}")
            return []
    
    def create(self, data: Dict[str, Any]) -> Optional[int]:
        """
        Create a new user record.
        
        Args:
            data (Dict[str, Any]): User data to insert
            
        Returns:
            Optional[int]: ID of the created user or None if failed
            
        Example:
            ```python
            user_data = {
                'email': 'newuser@example.com',
                'password_hash': 'hashed_password',
                'first_name': 'John',
                'last_name': 'Doe',
                'role': UserRole.ANALYST.value,
                'is_active': True
            }
            user_id = repo.create(user_data)
            ```
        """
        try:
            query = f"""
                INSERT INTO {self.table_name} 
                (email, password_hash, nombre, apellido, role, is_active, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, NOW(), NOW())
                RETURNING id
            """
            
            params = (
                data.get('email'),
                data.get('password_hash'),
                # Support both English and Spanish keys
                data.get('nombre') or data.get('first_name'),
                data.get('apellido') or data.get('last_name'),
                data.get('role'),
                data.get('is_active', True)
            )
            
            result = self.execute_insert(query, params)
            if result:
                self.logger.info(f"User created successfully with ID: {result}")
            return result
            
        except Exception as e:
            self.logger.error(f"Error creating user: {e}")
            return None
    
    def create_with_password(self, email: str, password: str, first_name: str, 
                           last_name: str, role: UserRole) -> Optional[int]:
        """
        Create a new user with password hashing.
        
        Args:
            email (str): User's email address
            password (str): Plain text password (will be hashed)
            first_name (str): User's first name
            last_name (str): User's last name
            role (UserRole): User's role
            
        Returns:
            Optional[int]: ID of the created user or None if failed
            
        Example:
            ```python
            user_id = repo.create_with_password(
                email="newuser@example.com",
                password="secure_password",
                first_name="John",
                last_name="Doe",
                role=UserRole.ANALYST
            )
            ```
        """
        try:
            password_hash = self.get_password_hash(password)
            
            data = {
                'email': email,
                'password_hash': password_hash,
                'first_name': first_name,
                'last_name': last_name,
                'role': role.value,
                'is_active': True
            }
            
            return self.create(data)
            
        except Exception as e:
            self.logger.error(f"Error creating user with password: {e}")
            return None
    
    def update(self, user_id: int, data: Dict[str, Any]) -> bool:
        """
        Update an existing user record.
        
        Args:
            user_id (int): ID of the user to update
            data (Dict[str, Any]): Updated user data
            
        Returns:
            bool: True if update was successful, False otherwise
            
        Example:
            ```python
            update_data = {
                'first_name': 'Jane',
                'last_name': 'Smith',
                'role': UserRole.MANAGER.value
            }
            success = repo.update(user_id=123, data=update_data)
            ```
        """
        try:
            set_clauses = []
            params = []
            
            for key, value in data.items():
                if key not in ['id', 'created_at']:  # Don't update these fields
                    set_clauses.append(f"{key} = %s")
                    params.append(value)
            
            if not set_clauses:
                self.logger.warning("No valid fields to update")
                return False
            
            # Add updated_at timestamp
            set_clauses.append("updated_at = NOW()")
            
            # Add user_id for WHERE clause
            params.append(user_id)
            
            query = f"""
                UPDATE {self.table_name} 
                SET {', '.join(set_clauses)}
                WHERE id = %s
            """
            
            success = self.execute_update(query, tuple(params))
            if success:
                self.logger.info(f"User {user_id} updated successfully")
            return success
            
        except Exception as e:
            self.logger.error(f"Error updating user {user_id}: {e}")
            return False
    
    def update_password(self, user_id: int, new_password: str) -> bool:
        """
        Update a user's password.
        
        Args:
            user_id (int): ID of the user
            new_password (str): New plain text password (will be hashed)
            
        Returns:
            bool: True if update was successful, False otherwise
            
        Example:
            ```python
            success = repo.update_password(user_id=123, new_password="new_secure_password")
            ```
        """
        try:
            password_hash = self.get_password_hash(new_password)
            
            query = f"""
                UPDATE {self.table_name} 
                SET password_hash = %s, updated_at = NOW()
                WHERE id = %s
            """
            
            success = self.execute_update(query, (password_hash, user_id))
            if success:
                self.logger.info(f"Password updated for user {user_id}")
            return success
            
        except Exception as e:
            self.logger.error(f"Error updating password for user {user_id}: {e}")
            return False
    
    def delete(self, user_id: int) -> bool:
        """
        Delete a user record by its ID.
        
        Args:
            user_id (int): ID of the user to delete
            
        Returns:
            bool: True if delete was successful, False otherwise
            
        Example:
            ```python
            success = repo.delete(user_id=123)
            if success:
                print("User deleted successfully")
            ```
        """
        try:
            query = f"DELETE FROM {self.table_name} WHERE id = %s"
            success = self.execute_delete(query, (user_id,))
            
            if success:
                self.logger.info(f"User {user_id} deleted successfully")
            return success
            
        except Exception as e:
            self.logger.error(f"Error deleting user {user_id}: {e}")
            return False
    
    def deactivate_user(self, user_id: int) -> bool:
        """
        Deactivate a user account.
        
        Args:
            user_id (int): ID of the user to deactivate
            
        Returns:
            bool: True if deactivation was successful, False otherwise
            
        Example:
            ```python
            success = repo.deactivate_user(user_id=123)
            ```
        """
        try:
            query = f"""
                UPDATE {self.table_name} 
                SET is_active = false, updated_at = NOW()
                WHERE id = %s
            """
            
            success = self.execute_update(query, (user_id,))
            if success:
                self.logger.info(f"User {user_id} deactivated successfully")
            return success
            
        except Exception as e:
            self.logger.error(f"Error deactivating user {user_id}: {e}")
            return False
    
    def activate_user(self, user_id: int) -> bool:
        """
        Activate a user account.
        
        Args:
            user_id (int): ID of the user to activate
            
        Returns:
            bool: True if activation was successful, False otherwise
            
        Example:
            ```python
            success = repo.activate_user(user_id=123)
            ```
        """
        try:
            query = f"""
                UPDATE {self.table_name} 
                SET is_active = true, updated_at = NOW()
                WHERE id = %s
            """
            
            success = self.execute_update(query, (user_id,))
            if success:
                self.logger.info(f"User {user_id} activated successfully")
            return success
            
        except Exception as e:
            self.logger.error(f"Error activating user {user_id}: {e}")
            return False
    
    def email_exists(self, email: str) -> bool:
        """
        Check if an email address already exists in the database.
        
        Args:
            email (str): The email address to check
            
        Returns:
            bool: True if email exists, False otherwise
            
        Example:
            ```python
            if repo.email_exists("user@example.com"):
                print("Email already registered")
            ```
        """
        try:
            return self.exists("email", email)
        except Exception as e:
            self.logger.error(f"Error checking email existence {email}: {e}")
            return False
    
    def get_password_hash(self, password: str) -> str:
        """
        Generate a password hash from a plain text password.
        
        Args:
            password (str): Plain text password
            
        Returns:
            str: Hashed password
            
        Example:
            ```python
            hashed = repo.get_password_hash("my_password")
            ```
        """
        import bcrypt
        try:
            # Generate salt and hash password
            salt = bcrypt.gensalt()
            password_hash = bcrypt.hashpw(password.encode('utf-8'), salt)
            return password_hash.decode('utf-8')
        except Exception as e:
            self.logger.error(f"Error hashing password: {e}")
            raise
    
    def count_users(self) -> int:
        """
        Count all users in the database.
        
        Returns:
            int: Total number of users
            
        Example:
            ```python
            total = repo.count_users()
            print(f"Total users: {total}")
            ```
        """
        try:
            return self.count()
        except Exception as e:
            self.logger.error(f"Error counting users: {e}")
            return 0
    
    def count_active_users(self) -> int:
        """
        Count active users in the database.
        
        Returns:
            int: Number of active users
            
        Example:
            ```python
            active_count = repo.count_active_users()
            ```
        """
        try:
            return self.count("is_active = true")
        except Exception as e:
            self.logger.error(f"Error counting active users: {e}")
            return 0
    
    def search_users(self, search_term: str) -> List[User]:
        """
        Search users by email, first name, or last name.
        
        Args:
            search_term (str): Term to search for
            
        Returns:
            List[User]: List of users matching the search term
            
        Example:
            ```python
            users = repo.search_users("john")
            for user in users:
                print(f"Found: {user.email}")
            ```
        """
        try:
            query = f"""
                SELECT * FROM {self.table_name} 
                WHERE email ILIKE %s 
                   OR nombre ILIKE %s 
                   OR apellido ILIKE %s
                ORDER BY created_at DESC
            """
            
            search_pattern = f"%{search_term}%"
            results = self.execute_query(
                query, 
                (search_pattern, search_pattern, search_pattern), 
                fetch_all=True
            )
            
            if results:
                return [self._map_to_user(row) for row in results]
            return []
            
        except Exception as e:
            self.logger.error(f"Error searching users with term '{search_term}': {e}")
            return []
    
    def _map_to_user(self, row: Dict[str, Any]) -> User:
        """
        Map a database row to a User object.
        
        Args:
            row (Dict[str, Any]): Database row data
            
        Returns:
            User: User object created from the row data
            
        Note:
            This is a private method used internally to convert database
            rows to User objects.
        """
        try:
            # Resolve role robustly: prefer Spanish 'rol', then English 'role'
            resolved_role = row.get('rol') or row.get('role')
            try:
                rol_enum = UserRole(resolved_role) if resolved_role else UserRole.ANALYST
            except Exception:
                # Fallback for legacy invalid values like 'user'
                rol_enum = UserRole.ANALYST

            return User(
                id=row.get('id'),
                email=row.get('email'),
                nombre=row.get('nombre') or row.get('first_name') or "",
                apellido=row.get('apellido') or row.get('last_name') or "",
                rol=rol_enum,
                password_hash=row.get('password_hash') or row.get('password')
            )
        except Exception as e:
            self.logger.error(f"Error mapping row to user: {e}")
            self.logger.error(f"Row data: {row}")
            raise