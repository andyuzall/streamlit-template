import streamlit as st
import logging
from services.user_service import UserService
from ui.components.auth_components import AuthComponents


class ProfilePage:
    
    def __init__(self, user_service: UserService):
        self.user_service = user_service
        self.auth_components = AuthComponents(user_service)
        self.logger = logging.getLogger(self.__class__.__name__)
    
    def render(self) -> None:
        """
        Render the profile page
        """
        # Check authentication
        user = self.auth_components.require_authentication()
        if not user:
            return
        
        # Page header
        st.title("👤 Información Personal")
        
        # Handle specific actions from session state
        action = st.session_state.get('profile_action')
        
        if action == 'edit':
            self._render_edit_profile(user)
        elif action == 'password':
            self._render_change_password(user)
        elif action == 'activity':
            self._render_activity_history(user)
        elif action == 'settings':
            self._render_user_settings(user)
        elif action == 'export':
            self._render_export_data(user)
        else:
            self._render_profile_overview(user)
        
        # Clear action from session state
        if action:
            del st.session_state['profile_action']
    
    def _render_profile_overview(self, user) -> None:
        """
        Render profile overview with user information and statistics
        
        Args:
            user: Current user object
        """        
        # User information
        self._render_user_info(user)
    
    def _render_user_info(self, user) -> None:
        """
        Render user information section
        
        Args:
            user: Current user object
        """        
        col1, col2 = st.columns(2)
        
        with col1:
            # User avatar placeholder
            st.markdown(
                f"""
                <div style="
                    width: 120px; 
                    height: 120px; 
                    border-radius: 50%; 
                    background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-size: 48px;
                    font-weight: bold;
                    margin: 20px auto;
                ">
                    {user.full_name[0].upper() if user.full_name else '?'}
                </div>
                """,
                unsafe_allow_html=True
            )
        
        with col2:
            st.write(f"**Nombre completo:** {user.full_name}")
            st.write(f"**Email:** {user.email}")
            st.write(f"**Rol:** {user.rol.value.title()}")
            
            # Account dates - Información adicional disponible en futuras versiones
            st.markdown("**Información Adicional**")
            st.write("**ID de Usuario:** " + (str(user.id) if user.id else "No asignado"))
