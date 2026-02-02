import streamlit as st
import logging
import base64
import os
from typing import Dict, Any, Optional

# Importacion de configuracion
from core.config import get_config

# Importacion de servicios
from services.user_service import UserService
# Importacion de repositorios
from repositories.user_repository import UserRepository

# Importacion de componentes UI
from ui.components.auth_components import AuthComponents

# Importacion de paginas
from ui.pages.admin_page import AdminPage
from ui.pages.profile_page import ProfilePage
from ui.pages.scouting_page import ScoutingPage
from ui.pages.season_page import SeasonPage

# Importacion de utilidades
from utils.database_manager import DatabaseManager


def get_base64_image(image_path):
    """Convertir imagen a base64 para usar en CSS"""
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    except Exception as e:
        st.error(f"Error cargando imagen: {e}")
        return None


def set_background_image():
    """Configurar imagen de fondo y estilos para la página de login"""
    # Ruta de la imagen de fondo
    image_path = "images/estadio.jpg"
    
    # Verificar si la imagen existe
    if not os.path.exists(image_path):
        st.warning(f"Imagen de fondo no encontrada en: {image_path}")
        return
    
    # Obtener imagen en base64
    base64_image = get_base64_image(image_path)
    if not base64_image:
        return
    
    # CSS personalizado
    st.markdown(f"""
    <style>
    /* Fondo principal con opacidad */
    .stApp {{
        background-image: url("data:image/jpg;base64,{base64_image}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    
    /* Contenedor de login */
    .login-container {{
        background: rgba(255, 255, 255, 0.95);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        margin-top: 1rem;
    }}

    .logo-container {{
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        text-align: center;
        padding-top: 0.5rem;
        z-index: 1000;
    }}

    .logo-container img {{
        width: 100px;
        max-width: 30vw;
        margin-top: 1rem;
    }}

    
    /* Títulos del club */
    .club-title {{
        color: white;
        text-align: center;
        font-weight: bold;
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
    }}
    
    .club-subtitle {{
        color: black;
        text-align: center;
        font-size: 2rem;
        margin-bottom: 2rem;
    }}
    
    /* Inputs personalizados */
    stTextInput > div > div > input {{
        background-color: linear-gradient(45deg, #FF6B35, #1E3A8A);
        border: 2px solid #FF6B35;
        border-radius: 8px;
        padding: 0.75rem;
    }}
            
    .stTextInput > div > div > input:focus {{
        border-color: #1E3A8A;
        box-shadow: 0 0 0 2px rgba(30, 58, 138, 0.2);
    }}
    
    .stButton > button {{
        background: linear-gradient(45deg, #FF6B35, #1E3A8A);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: bold;
        font-size: 1.1rem;
        transition: all 0.3s ease;
    }}
    
    .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.3);
    }}
    
    /* Ocultar elementos de Streamlit */
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{visibility: hidden;}}
    
    /* Sidebar personalizada */
    .css-1d391kg {{
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(10px);
    }}
    
    /* Mensajes de estado */
    .stAlert {{
        border-radius: 8px;
        border: none;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    }}
    
    /* Formularios */
    .stForm {{
        background: transparent;
        border: none;
        padding: 0;
    }}
    
    /* Títulos y subtítulos */
    h1, h2, h3 {{
        color: #1f4e79;
        text-align: center;
    }}
    
    /* Contenedor principal */
    .main .block-container {{
        padding-top: 2rem;
        max-width: 500px;
    }}
    </style>
    """, unsafe_allow_html=True)


class TemplateApp:
    """
    Clase principal de la aplicacion.
    Esta clase coordina todos los componentes de la aplicacion incluyendo autenticacion,
    gestion de sesiones, servicios y componentes UI. 
    Sigue el patron MVC con una clara separacion de responsabilidades entre acceso a datos, logica de negocios y presentacion.
    """
    
    def __init__(self) -> None:
        """
        Inicializa la aplicacion TemplateApp.
        
        Configura logging, configuracion, conexion a la base de datos y todos los servicios y repositorios requeridos.
        """
        # Iniciar Logging
        self._setup_logging()
        self.logger: logging.Logger = logging.getLogger(self.__class__.__name__)
        self.logger.info("Iniciando TemplateApp...")
        
        # Iniciar componentes core
        self.config = get_config()
        self.db_manager = DatabaseManager()
        # Opcional: inicializar esquema de base de datos en inicio. Esto puede deshabilitarse para evitar trabajo repetido en reruns.
        # Establecer variable de entorno INIT_DB_ON_STARTUP=true si se desea ejecutar la inicializacion al inicio de la aplicacion.
        try:
            init_db_flag = os.getenv("INIT_DB_ON_STARTUP", "false").strip().lower() in {"1", "true", "yes"}
            if init_db_flag:
                self.db_manager.initialize_database()
        except Exception:
            # No se crashea la aplicacion en inicializacion; loguea y continua
            self.logger.warning("Inicializacion de base de datos fallida; continuando sin detener la aplicacion.")
        
        # Iniciar servicios
        self._initialize_services()
        # Iniciaar componentes UI
        self._initialize_ui_components()
        # Configurar Streamlit
        self._configure_streamlit()
        
        self.logger.info("TemplateApp iniciado correctamente")
    
    def _setup_logging(self) -> None:
        """
        Configurar la configuracion de logging de la aplicacion.
        
        Configura logging con el formato apropiado, nivel y handlers
        for both console and file output.
        """
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('template_app.log')
            ]
        )
    
    def _initialize_services(self) -> None:
        """
        Inicializar todos los servicios y repositorios de la aplicacion.
        
        Configura la capa de acceso a datos (repositorios) y la capa de logica de negocios (servicios)
        con inyeccion de dependencias apropiada.
        """
        try:
            # Iniciar repositorios
            self.user_repository = UserRepository()
            
            # Iniciar servicios
            self.user_service = UserService()

            self.logger.info("Servicios iniciados correctamenet")
            
        except Exception as e:
            self.logger.error(f"Error iniciando servicios: {e}")
            raise
    
    def _initialize_ui_components(self) -> None:
        """
        Inicializar todos los componentes UI de la aplicacion.
        
        Configura la capa de presentacion y todos los componentes de las paginas.
        """
        try:
            # Iniciar componentes UI
            self.auth_components = AuthComponents(self.user_service)
            
            # Iniciar Paginas
            self.pages: Dict[str, Any] = {
                'admin': AdminPage(self.user_service, self.db_manager),
                'scouting': ScoutingPage(),
                'seasons': SeasonPage(self.user_service),
                'profile': ProfilePage(self.user_service)
            }
            
            self.logger.info("Componentes UI iniciados correctamente")
            
        except Exception as e:
            self.logger.error(f"Error iniciando componentes UI: {e}")
            raise
    
    def _configure_streamlit(self) -> None:
        """
        Configurar la configuracion de Streamlit de la aplicacion.
        
        Configura la configuracion de las paginas, tema, layout y estilos CSS personalizados
        para la aplicación en Streamlit.
        """
        try:
            # Configuracion de pagina
            st.set_page_config(
                page_title="Template",
                page_icon="⚽",
                layout="wide",
                initial_sidebar_state="expanded",
            )
            
            # Aplicar estilos CSS personalizados
            self._apply_custom_css()
            
            self.logger.info("Aplicacion en Streamlit configurada correctamente")
            
        except Exception as e:
            self.logger.error(f"Error configurando Streamlit: {e}")
            raise

    def _apply_custom_css(self) -> None:
        """
        Aplicamos estilos CSS personalizados a la aplicación en Streamlit.
        
        Inyecta estilos CSS personalizados para mejorar la apariencia visual, 
        el diseño responsivo y la marca consistente en toda la aplicación.
        """
        custom_css = """
        <style>
        /* Main container styling */
        .main .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1200px;
        }
        
        /* Header styling */
        .header-container {
            background: linear-gradient(90deg, #1f4e79 0%, #2e86ab 100%);
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 2rem;
            color: white;
        }
        
        /* Sidebar styling */
        .css-1d391kg {
            background-color: #f8f9fa;
            align-items: center;
            text-align: center;
        }
        
        /* Button styling */
        .stButton > button {
            background-color: #2e86ab;
            color: white;
            border: none;
            border-radius: 5px;
            padding: 0.5rem 1rem;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            background-color: #1f4e79;
            transform: translateY(-2px);
        }
        
        /* Metric styling */
        .metric-container {
            background-color: white;
            padding: 1rem;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            border-left: 4px solid #2e86ab;
        }
        
        /* Card styling */
        .card {
            background-color: white;
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
            margin-bottom: 1rem;
        }
        
        /* Success message styling */
        .success-message {
            background-color: #d4edda;
            color: #155724;
            padding: 1rem;
            border-radius: 5px;
            border-left: 4px solid #28a745;
        }
        
        /* Error message styling */
        .error-message {
            background-color: #f8d7da;
            color: #721c24;
            padding: 1rem;
            border-radius: 5px;
            border-left: 4px solid #dc3545;
        }
        
        /* Footer styling */
        .footer {
            margin-top: 3rem;
            padding: 2rem;
            background-color: #f8f9fa;
            border-top: 1px solid #dee2e6;
            text-align: center;
            color: #6c757d;
        }
        </style>
        """
        st.markdown(custom_css, unsafe_allow_html=True)
    
    def _render_sidebar(self) -> str:
        """
        Renderiza la barra lateral de la aplicación y maneja la navegación.
        
        Returns:
            str: Nombre de la pagina seleccionada desde la barra lateral de navegación
        """
        try:
            # Renderizamos el sidebar con la navegación
            with st.sidebar:
                try:
                    if os.path.exists("images/logotipo.svg"):
                        st.image("images/logotipo.svg", width=100)
                    else:
                        st.markdown("Template", unsafe_allow_html=True)
                except Exception:
                    st.markdown("Template", unsafe_allow_html=True)
                st.markdown("---")
                
                # Menu de navegación
                page_selection = st.selectbox(
                    "🔎 Navegación",
                    options=["seasons", "scouting", "profile", "admin"],
                    format_func=lambda x: {
                        "seasons": "📅 Temporadas",
                        "scouting": "🏆 Scouting",
                        "profile": "👤 Perfil",
                        "admin": "⚙️ Admin"
                    }.get(x, x.title())
                )
                
                # Botón cerrar sesión
                st.divider()
                if self.auth_components.render_logout_button():
                    self.auth_components.logout_user()
                    st.rerun()
                st.markdown("### #Template, colocar información relevante")

            return page_selection
            
        except Exception as e:
            self.logger.error(f"Error renderizando la barra lateral: {e}")
            return "home"
    
    def _render_login_page(self) -> None:
        """
        Renderiza la pagina de login con estilos personalizados
        """
        # Create centered container for login
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            # Sección de logo fija en la parte superior
            try:
                logo_src = None
                mime = None
                if os.path.exists("images/logotipo.svg"):
                    with open("images/logotipo.svg", "rb") as f:
                        logo_src = base64.b64encode(f.read()).decode()
                    mime = "image/svg+xml"
                elif os.path.exists("images/logotipo.png"):
                    with open("images/logotipo.png", "rb") as f:
                        logo_src = base64.b64encode(f.read()).decode()
                    mime = "image/png"

                if logo_src and mime:
                    st.markdown(
                        f"""
                        <div class="logo-container">
                            <img src="data:{mime};base64,{logo_src}" alt="Logo" />
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        """
                        <div class="logo-container">
                            <div style='text-align: center; font-size: 3em;'>🌊</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            except Exception:
                st.markdown(
                    """
                    <div class="logo-container">
                        <div style='text-align: center; font-size: 3em;'>🌊</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        
            logged_user = self.auth_components.render_login_form()
            if logged_user:
                # Persistir estado de login y forzar rerun para entrar en flujo autenticado
                self.auth_components.login_user(logged_user)
                st.rerun()
        # Información adicional
        st.markdown("---")
        st.markdown(
            """
            <div style="text-align: center; color: white; font-size: 2rem; font-weight: bold;">
                <h3>🏆 Template, Lorem impsum</h3>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown('</div>', unsafe_allow_html=True)
        
    def _get_page_from_selection(self, page_name: str) -> Optional[Any]:
        """
        Obtiene el componente de la pagina basado en la selección.
        
        Args:
            page_name (str): Nombre de la pagina seleccionada
            
        Returns:
            Optional[Any]: Instancia del componente de la pagina si se encuentra, None en caso contrario
        """
        try:
            return self.pages.get(page_name)
            
        except Exception as e:
            self.logger.error(f"Error obteniendo la pagina {page_name}: {e}")
            return None
    
    def run(self) -> None:
        """
        Ejecuta el bucle principal de la aplicación.
        
        Este metodo maneja el flujo principal de la aplicacion incluyendo navegacion,
        renderizacion de paginas y manejo de errores. Sirve como punto de entrada para la aplicacion en Streamlit.
        """
        try:
            # Chequear si el usuario esta authenticado
            user = self.auth_components.check_authentication()
            is_authenticated = bool(st.session_state.get('authenticated'))
            # Debug de autenticacion ligero (enable con AUTH_DEBUG=1 env var)
            try:
                if os.getenv("AUTH_DEBUG", "0").strip().lower() in {"1", "true", "yes"}:
                    st.caption(f"[auth-debug] authenticated={is_authenticated}, user_present={user is not None}, keys={list(st.session_state.keys())}")
            except Exception:
                pass
            
            if not user and not is_authenticated:
                # Aplicar estilos de la pagina de login
                set_background_image()
                
                 #Mostrar pagina de login con estilos personalizados
                self._render_login_page()
            else:
                # El usuario esta authenticado, mostrar la aplicacion normal
                # Manejar navegacion y renderizacion de paginas
                selected_page = self._render_sidebar()
                
                # Obtener y renderizar la pagina seleccionada
                page_component = self._get_page_from_selection(selected_page)
                
                if page_component:
                    # Renderizar pagina seleccionada
                    page_component.render()
                else:
                    st.error("Pagina no encontrada.")
                    if "admin" in self.pages:
                        self.pages["admin"].render()
            
        except Exception as e:
            self.logger.error(f"Error en el bucle principal de la aplicacion: {e}")
            st.error("Ocurrio un error inesperado. Por favor, actualice la pagina.")
            st.exception(e)


def main() -> None:
    try:
        # Inicializar la aplicación
        app = TemplateApp()
        app.run()
        
    except Exception as e:
        # Log para errores CRITICOS
        logging.error(f"Error critico en la aplicacion principal: {e}")
        
        # Mostrar mensaje de error amigable
        st.error("Error al iniciar la aplicacion. Por favor, revise los logs y vuelva a intentarlo.")
        
        # Mostrar detalles del error en modo desarrollo
        if hasattr(st, 'exception'):
            st.exception(e)


if __name__ == "__main__":
    main()