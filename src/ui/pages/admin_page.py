import streamlit as st
from services.user_service import UserService
from utils.database_manager import DatabaseManager


class AdminPage:
    def __init__(self, user_service: UserService, db_manager: DatabaseManager):
        self.user_service = user_service
        self.db_manager = db_manager

    def render(self):
        """Render the admin page"""
        st.title("👥 Gestión de Usuarios")
        st.markdown("### 📋 Lista de Usuarios")
        users = self.user_service.get_all_users()
        if users:
            for user in users:
                st.write(f"{user.email} - {user.first_name} {user.last_name} ({user.role.title()})")
        else:
            st.info("No hay usuarios registrados. En el template sin base de datos la lista está vacía.")