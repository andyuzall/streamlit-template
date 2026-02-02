import streamlit as st
from typing import Dict, Any, Optional
import logging
from services.user_service import UserService
from schemas.user_schemas import UserLoginSchema


class AuthComponents:
    def __init__(self, user_service: UserService):
        self.user_service = user_service
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def render_login_form(self) -> Optional[Dict[str, Any]]:
        st.caption("Template: usa **admin@template.com** / **template** para entrar.")
        with st.form("login_form"):
            email = st.text_input(
                "Email",
                placeholder="usuario@ejemplo.com",
                help="Ingresa tu dirección de email"
            )
            password = st.text_input(
                "Contraseña",
                type="password",
                placeholder="Tu contraseña",
                help="Ingresa tu contraseña"
            )
            
            submitted = st.form_submit_button("Iniciar Sesión", use_container_width=True)
            
            if submitted:
                if not email or not password:
                    st.error("Por favor, completa todos los campos")
                    return None
                
                # Crear Schema para Login
                login_data = UserLoginSchema(email=email, password=password)
                
                # Validaciond de inputs
                validation = login_data.validate()
                if not validation['valid']:
                    for error in validation['errors']:
                        st.error(error)
                    return None
                
                # Intento de autenticacion
                auth_result = self.user_service.authenticate_user(email, password)
                
                if auth_result:
                    st.success("¡Inicio de sesión exitoso!")
                    return auth_result
                else:
                    st.error("Email o contraseña incorrectos")
                    return None
        
        return None
    
    def render_logout_button(self) -> bool:
        if st.button("🚪 Cerrar Sesión", use_container_width=True):
            return True
        return False
    
    def check_authentication(self) -> Optional[Dict[str, Any]]:
        # Siempre usar acceso dict-style para session_state para asegurar persistencia a traves de reruns
        user_obj = st.session_state.get('user')
        if user_obj:
            return user_obj

        # Intento de recuperacion si el flag de autenticacion esta presente pero el objeto usuario esta ausente
        if st.session_state.get('authenticated'):
            email = st.session_state.get('auth_email')
            if email:
                try:
                    recovered_user = self.user_service.get_user_by_email(email)
                    if recovered_user:
                        st.session_state['user'] = recovered_user
                        return recovered_user
                except Exception:
                    # No hacer crash en la UI en intentos de recuperacion
                    pass
        return None
    
    def login_user(self, user_data) -> None:
        # Usar asignacion dict-style para persistir valores a traves de reruns
        st.session_state['user'] = user_data
        st.session_state['authenticated'] = True
        # Almacenar email para recuperacion robusta a traves de reruns
        try:
            st.session_state['auth_email'] = getattr(user_data, 'email', None) or user_data.get('email')
        except Exception:
            st.session_state['auth_email'] = None
        self.logger.info(f"User logged in: {user_data.email}")
    
    def logout_user(self) -> None:
        if 'user' in st.session_state:
            email = getattr(st.session_state.get('user'), 'email', 'Unknown')
            self.logger.info(f"User logged out: {email}")
        
        # Clear session state
        for key in list(st.session_state.keys()):
            del st.session_state[key]
    
    def require_authentication(self):
        user = self.check_authentication()
        
        if not user:
            st.warning("🔒 Debes iniciar sesión para acceder a esta página")
            
            # Mostrar tabs de login
            tab1, tab2 = st.tabs(["Iniciar Sesión"])
            
            with tab1:
                logged_user = self.render_login_form()
                if logged_user:
                    self.login_user(logged_user)
                    st.rerun()
            
            return None
        
        return user
    
    def require_admin_access(self, user_data) -> bool:
        role = getattr(user_data, 'role', None) or (user_data.get('role') if isinstance(user_data, dict) else None)
        if role != 'admin':
            st.error("🚫 Acceso denegado. Se requieren permisos de administrador.")
            return False
        return True