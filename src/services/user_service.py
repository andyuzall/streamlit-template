"""
Servicio de usuarios. En el template el login se valida solo en memoria
(sin base de datos)
"""

from typing import Optional, List, Any
import logging

from models.user import User, UserRole


# Credenciales de demo del template (cámbialas en tu proyecto)
TEMPLATE_DEMO_EMAIL = "admin@template.com"
TEMPLATE_DEMO_PASSWORD = "template"


def _make_demo_user(email: str, nombre: str = "Usuario", rol: UserRole = UserRole.ADMIN) -> User:
    """Crea un usuario de sesión para el template (sin DB)."""
    return User(
        id=1,
        email=email,
        nombre=nombre or "Usuario",
        apellido="",
        rol=rol,
        password_hash=None,
    )


class UserService:

    def __init__(self) -> None:
        try:
            from repositories.user_repository import UserRepository
            self.user_repository: Optional[Any] = UserRepository()
        except Exception:
            self.user_repository = None
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)

    def get_user_by_email(self, email: str) -> Optional[User]:
        """En template: si no hay DB, devuelve un usuario de sesión para ese email."""
        if self.user_repository:
            try:
                return self.user_repository.find_by_email(email)
            except Exception:
                pass
        # Sin DB: usuario de sesión para recuperar estado
        if email:
            return _make_demo_user(email, nombre=email.split("@")[0] or "Usuario")
        return None

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """
        Valida login sin base de datos. Acepta las credenciales de demo del template.
        """
        if not email or not password:
            return None
        email = email.strip()
        password = password.strip()
        # Demo del template
        if email == TEMPLATE_DEMO_EMAIL and password == TEMPLATE_DEMO_PASSWORD:
            self.logger.info("Login exitoso (template demo): %s", email)
            return _make_demo_user(email, nombre="Admin", rol=UserRole.ADMIN)
        self.logger.warning("Login fallido para %s (usa %s / %s en el template)", email, TEMPLATE_DEMO_EMAIL, TEMPLATE_DEMO_PASSWORD)
        return None

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        if self.user_repository:
            try:
                return self.user_repository.find_by_id(user_id)
            except Exception as e:
                self.logger.debug("get_user_by_id %s: %s", user_id, e)
        return None

    def get_all_users(self) -> List[User]:
        if self.user_repository:
            try:
                return self.user_repository.find_all()
            except Exception as e:
                self.logger.debug("get_all_users: %s", e)
        return []