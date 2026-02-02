import streamlit as st
import pandas as pd
from datetime import datetime
import logging
import plotly.express as px

from services.user_service import UserService
from core.supabase_client import get_season_data_supabase


class SeasonPage:
    def __init__(self, user_service: UserService):
        self.user_service = user_service
        self.logger = logging.getLogger(__name__)
    
    def render(self) -> None:
        """
        Render the temporadas page with data from Supabase.
        Season selection, league position, plantilla, fixtures and charts.
        """
        # Get current user from session state
        if 'user' not in st.session_state:
            st.error("❌ Error: Usuario no encontrado en la sesión")
            return
        
        user = st.session_state.user
        
        # Convert User object to dict for compatibility
        user_dict = {
            'id': getattr(user, 'id', 1),
            'nombre': getattr(user, 'first_name', 'Usuario'),
            'rol': getattr(user, 'role', 'analista')
        }
        
        st.title("📅 Temporadas")

        # Selector de temporada
        temporadas_disponibles = [str(datetime.now().year - 1), str(datetime.now().year - 2)]
        temporada_seleccionada = st.selectbox(
            "🔍 ¿Qué temporada quieres ver?", 
            temporadas_disponibles,
            help="Selecciona la temporada que quieres analizar"
        )

        # Botón para cargar datos desde Supabase
        load_data = st.button("🔄 Cargar datos de la temporada", use_container_width=True, help="Cargar datos")

        if load_data:
            with st.spinner("Cargando datos desde..."):
                try:
                    season_data = get_season_data_supabase(temporada_seleccionada)
                    position = season_data.get("position")
                    players_df = season_data.get("players", pd.DataFrame())
                    fixtures_df = season_data.get("fixtures", pd.DataFrame())
                    if players_df is None:
                        players_df = pd.DataFrame()
                    if fixtures_df is None:
                        fixtures_df = pd.DataFrame()

                    danubio_data = {
                        "position": position,
                        "players": players_df,
                        "fixtures": fixtures_df,
                    }
                    st.session_state.danubio_data = danubio_data
                    st.session_state.current_season = temporada_seleccionada

                    st.success("✅ Datos cargados correctamente")

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if position:
                            st.info(f"📊 Posición: {position.get('position', 'N/A')}")
                    with col2:
                        st.info(f"👥 Jugadores: {len(players_df)}")
                    with col3:
                        st.info(f"⚽ Partidos: {len(fixtures_df)}")
                except Exception as e:
                    self.logger.error("Error al cargar datos de temporada %s: %s", temporada_seleccionada, e)
                    st.error(f"❌ Error al cargar datos: {str(e)}")
                    st.info("💡 En el template no hay datos de temporada. Conecta tu fuente de datos en `core/supabase_client.py` (o similar).")

        # Mostrar datos si están disponibles
        if 'danubio_data' in st.session_state and st.session_state.get('current_season') == temporada_seleccionada:
            danubio_data = st.session_state.danubio_data
            
            # Resumen general
            if danubio_data and danubio_data.get('position'):
                col1, col2, col3, col4 = st.columns(4)
                
                pos_data = danubio_data['position']
                
                with col1:
                    st.metric("🏆 Posición", pos_data.get('position', 'N/A'))
                
                with col2:
                    st.metric("⚽ Puntos", pos_data.get('points', 'N/A'))
                
                with col3:
                    st.metric("📊 Partidos", pos_data.get('matches_played', 'N/A'))
                
                with col4:
                    gd = pos_data.get('goal_difference', 0)
                    if isinstance(gd, (int, float)):
                        st.metric("🥅 Dif. Goles", gd, delta=gd)
                    else:
                        st.metric("🥅 Dif. Goles", "N/A")

            # Pestañas para diferentes secciones
            tab1, tab2, tab3 = st.tabs(["📊 Tabla de Posiciones", "👥 Plantilla", "⚽ Partidos"])
            
            with tab1:
                st.markdown("### 📊 Posición en la Tabla Anual")
                
                if danubio_data and danubio_data.get('position'):
                    pos_data = danubio_data['position']
                    
                    # Crear DataFrame para mostrar
                    position_df = pd.DataFrame([{
                        'Equipo': pos_data.get('team', 'Danubio'),
                        'Posición': pos_data.get('position', 'N/A'),
                        'PJ': pos_data.get('matches_played', 'N/A'),
                        'G': pos_data.get('wins', 'N/A'),
                        'E': pos_data.get('draws', 'N/A'),
                        'P': pos_data.get('losses', 'N/A'),
                        'GF': pos_data.get('goals_for', 'N/A'),
                        'GC': pos_data.get('goals_against', 'N/A'),
                        'DG': pos_data.get('goal_difference', 'N/A'),
                        'Pts': pos_data.get('points', 'N/A')
                    }])
                    
                    st.dataframe(position_df, use_container_width=True, hide_index=True)
                    
                    # Gráfico de rendimiento (solo si tenemos datos numéricos)
                    wins = pos_data.get('wins', 0)
                    draws = pos_data.get('draws', 0)
                    losses = pos_data.get('losses', 0)
                    
                    if all(isinstance(x, (int, float)) for x in [wins, draws, losses]) and (wins + draws + losses) > 0:
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Gráfico de resultados
                            results_data = {
                                'Resultado': ['Victorias', 'Empates', 'Derrotas'],
                                'Cantidad': [wins, draws, losses]
                            }
                            results_df = pd.DataFrame(results_data)
                            
                            fig_results = px.pie(
                                results_df, 
                                values='Cantidad', 
                                names='Resultado',
                                title="📊 Distribución de Resultados",
                                color_discrete_sequence=['#FF6B35', '#1E3A8A', '#808080']
                            )
                            st.plotly_chart(fig_results, use_container_width=True)
                        
                        with col2:
                            # Gráfico de goles
                            goals_for = pos_data.get('goals_for', 0)
                            goals_against = pos_data.get('goals_against', 0)
                            
                            if all(isinstance(x, (int, float)) for x in [goals_for, goals_against]):
                                goals_data = {
                                    'Tipo': ['Goles a Favor', 'Goles en Contra'],
                                    'Cantidad': [goals_for, goals_against]
                                }
                                goals_df = pd.DataFrame(goals_data)
                                
                                fig_goals = px.bar(
                                    goals_df,
                                    x='Tipo',
                                    y='Cantidad',
                                    title="⚽ Goles a Favor vs En Contra",
                                    color='Tipo',
                                    color_discrete_sequence=['#FF6B35', '#1E3A8A']
                                )
                                st.plotly_chart(fig_goals, use_container_width=True)
                
                else:
                    st.warning("⚠️ No se pudo obtener la posición en la tabla")
            
            with tab2:
                st.markdown("### 👥 Plantilla del Equipo")
                
                if danubio_data and danubio_data.get('players') is not None and not danubio_data['players'].empty:
                    players_df = danubio_data['players']
                    
                    # Mostrar estadísticas de la plantilla
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.metric("👥 Total Jugadores", len(players_df))
                    
                    with col2:
                        # Intentar calcular edad promedio si existe la columna
                        if 'Edad' in players_df.columns:
                            try:
                                avg_age = pd.to_numeric(players_df['Edad'], errors='coerce').mean()
                                if not pd.isna(avg_age):
                                    st.metric("📅 Edad Promedio", f"{avg_age:.1f}")
                                else:
                                    st.metric("📅 Edad Promedio", "N/A")
                            except:  # noqa: E722
                                st.metric("📅 Edad Promedio", "N/A")
                        else:
                            st.metric("📅 Edad Promedio", "N/A")
                    
                    # Mostrar tabla de jugadores
                    st.markdown("#### 📋 Lista de Jugadores")
                    st.dataframe(players_df, use_container_width=True, hide_index=True)
                    
                    # Gráfico de distribución por posición (si existe)
                    if 'Pos' in players_df.columns:
                        try:
                            pos_counts = players_df['Pos'].value_counts()
                            if not pos_counts.empty:
                                fig_positions = px.bar(
                                    x=pos_counts.index,
                                    y=pos_counts.values,
                                    title="📊 Distribución por Posición",
                                    labels={'x': 'Posición', 'y': 'Cantidad de Jugadores'},
                                    color_discrete_sequence=['#FF6B35']
                                )
                                st.plotly_chart(fig_positions, use_container_width=True)
                        except Exception:
                            st.info("No se pudo generar el gráfico de posiciones")

                
                else:
                    st.warning("⚠️ No se pudieron obtener datos de la plantilla")
            
            with tab3:
                st.markdown("### ⚽ Partidos de la Temporada")
                
                if danubio_data and danubio_data.get('fixtures') is not None and not danubio_data['fixtures'].empty:
                    fixtures_df = danubio_data['fixtures']
                    
                    # Seleccionar solo las columnas más importantes para mostrar
                    columns_to_show = ['Fecha', 'Hora', 'Día', 'Liga', 'Torneo', 'Arbitro', 'Local/Visitante', 'Rival', 'Resultado', 'Goles a Favor', 'Goles en Contra']
                    
                    # Filtrar solo las columnas que existen en el DataFrame
                    available_columns = [col for col in columns_to_show if col in fixtures_df.columns]
                    
                    if available_columns:
                        fixtures_display = fixtures_df[available_columns].copy()
                    else:
                        # Si no hay columnas específicas, mostrar las primeras 7 columnas
                        fixtures_display = fixtures_df.iloc[:, :7].copy()

                    # Reemplazar None en Arbitro por -
                    arbitrary_col = None
                    for col in ['Arbitro', 'Arbitro/Null', 'Arbitro/Nulo']:
                        if col in fixtures_display.columns:
                            arbitrary_col = col
                            break
                    
                    if arbitrary_col:
                        fixtures_display[arbitrary_col] = fixtures_display[arbitrary_col].fillna('-')

                    # Traducir valores de Resultado
                    result_col = None
                    for col in ['Resultado', 'Result', 'Outcome']:
                        if col in fixtures_display.columns:
                            result_col = col
                            break
                    
                    if result_col:
                        fixtures_display[result_col] = fixtures_display[result_col].replace({
                            'W': 'Ganado',
                            'D': 'Empatado',
                            'L': 'Perdido'
                        })
                    
                    # Traducir valores de Local/Visitante
                    venue_col = None
                    for col in ['Local/Visitante', 'Venue', 'Home/Away']:
                        if col in fixtures_display.columns:
                            venue_col = col
                            break
                    
                    if venue_col:
                        # Traducir Away -> Visitante, Home -> Local
                        fixtures_display[venue_col] = fixtures_display[venue_col].replace({
                            'Away': 'Visitante',
                            'Home': 'Local',
                            'away': 'Visitante',
                            'home': 'Local'
                        })
                    
                    # Mostrar estadísticas de partidos
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("⚽ Total Partidos", len(fixtures_df))
                    
                    with col2:
                        if venue_col:
                            try:
                                home_games = fixtures_display[venue_col].str.contains('Local', na=False, case=False).sum()
                                st.metric("🏠 Partidos Local", home_games)
                            except:  # noqa: E722
                                st.metric("🏠 Partidos Local", "N/A")
                        else:
                            st.metric("🏠 Partidos Local", "N/A")
                    
                    with col3:
                        if venue_col:
                            try:
                                away_games = fixtures_display[venue_col].str.contains('Visitante', na=False, case=False).sum()
                                st.metric("✈️ Partidos Visitante", away_games)
                            except:  # noqa: E722
                                st.metric("✈️ Partidos Visitante", "N/A")
                        else:
                            st.metric("✈️ Partidos Visitante", "N/A")
                    
                    # Función para determinar el color de fondo basado en el resultado
                    def get_result_color(row):
                        """Determina el color de fondo basado en goles a favor vs goles en contra"""
                        try:
                            goles_favor = row.get('Goles a Favor', None)
                            goles_contra = row.get('Goles en Contra', None)
                            
                            # Si no hay datos de goles (partido no jugado), sin color
                            if pd.isna(goles_favor) or pd.isna(goles_contra) or goles_favor == '' or goles_contra == '':
                                return [''] * len(row)
                            
                            # Convertir a números si es posible
                            try:
                                goles_favor = float(goles_favor)
                                goles_contra = float(goles_contra)
                            except (ValueError, TypeError):
                                return [''] * len(row)
                            
                            # Determinar color basado en resultado
                            if goles_favor > goles_contra:
                                # Victoria - Verde con texto negro
                                return ['background-color: #90EE90; color: black'] * len(row)
                            elif goles_favor < goles_contra:
                                # Derrota - Rojo con texto negro
                                return ['background-color: #FFB6C1; color: black'] * len(row)
                            else:
                                # Empate - Amarillo con texto negro
                                return ['background-color: #FFFFE0; color: black'] * len(row)
                        except Exception:
                            return [''] * len(row)
                    
                    # Mostrar tabla de partidos con colores
                    st.markdown("#### 📋 Calendario de Partidos")
                    
                    # Aplicar estilos de color
                    styled_fixtures = fixtures_display.style.apply(get_result_color, axis=1)
                    
                    st.dataframe(styled_fixtures, use_container_width=True, hide_index=True)
                
                else:
                    st.warning("⚠️ No se pudieron obtener datos de partidos")
        
        else:
            # Mostrar información inicial
            st.info("👆 Selecciona una temporada y haz clic en 'Cargar datos'. En el template no hay datos; conecta tu propia fuente.")
            
            # Mostrar métricas vacías como placeholder
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("🏆 Posición", "-")
            
            with col2:
                st.metric("⚽ Puntos", "-")
            
            with col3:
                st.metric("📊 Partidos", "-")
            
            with col4:
                st.metric("🥅 Dif. Goles", "-")