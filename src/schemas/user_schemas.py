from dataclasses import dataclass
from typing import Dict, Any
import re

@dataclass
class UserLoginSchema:
    email: str
    password: str
    
    def validate(self) -> Dict[str, Any]:
        errors = []
        
        if not self.email:
            errors.append("Email es requerido")
        elif not self._is_valid_email(self.email):
            errors.append("Email no tiene un formato válido")
        
        if not self.password:
            errors.append("Contraseña es requerida")
        
        return {
            'valid': len(errors) == 0,
            'errors': errors
        }
    
    def _is_valid_email(self, email: str) -> bool:
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'email': self.email.strip().lower(),
            'password': self.password
        }


@dataclass
class UserResponseSchema:
    id: int
    email: str
    nombre: str
    apellido: str
    rol: str
    fecha_creacion: str
    
    @classmethod
    def from_user(cls, user) -> 'UserResponseSchema':
        return cls(
            id=user.id,
            email=user.email,
            nombre=user.nombre,
            apellido=user.apellido,
            rol=user.rol.value if hasattr(user.rol, 'value') else user.rol,
            fecha_creacion=getattr(user, 'fecha_creacion', ''),
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'email': self.email,
            'nombre': self.nombre,
            'apellido': self.apellido,
            'rol': self.rol,
            'fecha_creacion': self.fecha_creacion,
        }