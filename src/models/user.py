from dataclasses import dataclass
from typing import Optional
from enum import Enum


class UserRole(Enum):
    ADMIN = "admin"
    MANAGER = "gerente"
    ANALYST = "analista"


@dataclass
class User:
    id: Optional[int] = None
    email: str = ""
    nombre: str = ""
    apellido: str = ""
    rol: UserRole = UserRole.ANALYST
    password_hash: Optional[str] = None
    
    def __post_init__(self) -> None:
        if isinstance(self.rol, str):
            self.rol = UserRole(self.rol)
    
    @property
    def full_name(self) -> str:
        return f"{self.nombre} {self.apellido}".strip()
    
    @property
    def is_admin(self) -> bool:
        return self.rol == UserRole.ADMIN
    
    @property
    def is_manager(self) -> bool:
        return self.rol == UserRole.MANAGER
    
    @property
    def is_analyst(self) -> bool:
        return self.rol == UserRole.ANALYST

    # --- Alias properties for English naming consistency ---
    @property
    def first_name(self) -> str:
        """English alias for nombre"""
        return self.nombre

    @first_name.setter
    def first_name(self, value: str) -> None:
        self.nombre = value

    @property
    def last_name(self) -> str:
        """English alias for apellido"""
        return self.apellido

    @last_name.setter
    def last_name(self, value: str) -> None:
        self.apellido = value

    @property
    def role(self) -> str:
        """English alias for rol (returns enum value as string)"""
        return self.rol.value if isinstance(self.rol, UserRole) else str(self.rol)

    @role.setter
    def role(self, value) -> None:
        """Setter accepting either UserRole or string values"""
        if isinstance(value, UserRole):
            self.rol = value
        else:
            self.rol = UserRole(str(value))
    
    def can_manage_users(self) -> bool:
        return self.rol in [UserRole.ADMIN, UserRole.MANAGER]
    
    def can_access_analytics(self) -> bool:
        return self.rol in [UserRole.ADMIN, UserRole.MANAGER, UserRole.ANALYST]

    def can_scrape_data(self) -> bool:
        return self.rol in [UserRole.ADMIN, UserRole.MANAGER]
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'email': self.email,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'rol': self.rol.value if isinstance(self.rol, UserRole) else self.rol,
            'full_name': self.full_name
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'User':
        rol = data.get('rol', 'analista')
        try:
            rol_enum = UserRole(rol) if rol else UserRole.ANALYST
        except ValueError:
            rol_enum = UserRole.ANALYST
        return cls(
            id=data.get('id'),
            email=data.get('email', ''),
            nombre=data.get('nombre', ''),
            apellido=data.get('apellido', ''),
            rol=rol_enum,
        )
    
    def __str__(self) -> str:
        return f"{self.full_name} ({self.email}) - {self.rol.value}"


@dataclass
class UserCredentials:
    email: str
    password: str
    
    def is_valid(self) -> bool:
        return bool(self.email and self.password and '@' in self.email)


@dataclass
class UserSession:
    user: User
    login_time: Optional[str] = None
    last_activity: Optional[str] = None
    session_id: Optional[str] = None
    
    def to_dict(self) -> dict:
        return {
            'user': self.user.to_dict(),
            'login_time': self.login_time,
            'last_activity': self.last_activity,
            'session_id': self.session_id
        }