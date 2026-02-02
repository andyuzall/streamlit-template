import streamlit as st
import pandas as pd
import logging
from typing import Any

from core.supabase_client import get_scouting_players_supabase, get_transfermarkt_player_supabase


class ScoutingPage:
    DEFAULT_LEAGUES = ["Liga Uruguaya", "Liga Argentina", "Liga Chilena", "Liga Paraguaya"]
    POSITIONS = ["GK", "DF", "MF", "FW", "FW,MF", "MF,FW", "DF,MF", "MF,DF"]

    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)

    def _render_transfermarkt_report(self, report: dict) -> None:
        """Render Transfermarkt report: image, fields, injury_history, achievements."""
        if not report:
            return
        col1, col2 = st.columns([1, 2])
        with col1:
            if report.get("image_url"):
                st.image(report["image_url"], caption=report.get("origin_name", ""), width=200)
            st.write(f"**{report.get('player_name', 'N/A')}**")

        def field(label: str, val: Any) -> None:
            st.write(f"**{label}:** {val if val else 'Desconocido'}")

        with col2:
            field("Nombre en país de origen", report.get("origin_name"))
            field("F. Nacim./Edad", report.get("birth_date_age"))
            field("Altura", report.get("height"))
            field("Nacionalidad", report.get("nationality"))
            field("Posición", report.get("position"))
            field("Pie", report.get("foot"))
            field("Club actual", report.get("current_club"))
            field("Fichado", report.get("signed_date"))
            field("Contrato hasta", report.get("contract_until"))
            field("Agente", report.get("agent"))
            field("Valor de mercado", report.get("market_value"))
            if report.get("other_data"):
                st.write(f"**Otros datos:** {report['other_data']}")

        injury = report.get("injury_history")
        if injury:
            with st.expander("🩺 Historial de lesiones", expanded=False):
                if isinstance(injury, list):
                    rows = [{
                        "Temporada": r.get("season", ""),
                        "Lesión": r.get("injury", ""),
                        "De": r.get("from_date", ""),
                        "Hasta": r.get("until_date", ""),
                        "Días": r.get("days", ""),
                        "Partidos perdidos": r.get("matches_missed", ""),
                    } for r in injury]
                    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
                else:
                    st.write(str(injury))

        achievements = report.get("achievements")
        if achievements:
            with st.expander("🏆 Logros", expanded=False):
                if isinstance(achievements, list):
                    for a in achievements:
                        if isinstance(a, dict):
                            st.write("- ", a)
                        else:
                            st.write("- ", str(a))
                else:
                    st.write(str(achievements))

    def render(self) -> None:
        """Render the Scouting page: filters, players table, Transfermarkt report."""
        st.title("🏆 Scouting")
        st.markdown("Filtra y consulta jugadores. En el template no hay datos; conecta tu propia fuente de datos.")

        with st.expander("🔍 Filtros", expanded=True):
            col1, col2, col3 = st.columns(3)

            with col1:
                leagues_filter = st.multiselect(
                    "Ligas",
                    options=self.DEFAULT_LEAGUES,
                    default=["Liga Uruguaya", "Liga Argentina"],
                    help="Selecciona una o más ligas",
                )
                position = st.selectbox(
                    "Posición",
                    options=["Todas"] + [p for p in self.POSITIONS if p],
                    index=0,
                )

            with col2:
                min_age = st.number_input("Edad mínima", min_value=0, max_value=50, value=0, step=1)
                max_age = st.number_input("Edad máxima", min_value=0, max_value=50, value=50, step=1)
                min_minutes = st.number_input("Minutos mínimos", min_value=0, value=0, step=90)

            with col3:
                min_goals = st.number_input("Goles mínimos", min_value=0, value=0, step=1)
                min_assists = st.number_input("Asistencias mínimas", min_value=0, value=0, step=1)

        position_val = None if (not position or position == "Todas") else position
        min_age_val = min_age if min_age > 0 else None
        max_age_val = max_age if max_age < 50 else None
        min_minutes_val = min_minutes if min_minutes > 0 else None
        min_goals_val = min_goals if min_goals > 0 else None
        min_assists_val = min_assists if min_assists > 0 else None

        with st.spinner("Cargando jugadores..."):
            rows = get_scouting_players_supabase(
                leagues=leagues_filter if leagues_filter else None,
                position=position_val,
                min_age=min_age_val,
                max_age=max_age_val,
                min_minutes=min_minutes_val,
                min_goals=min_goals_val,
                min_assists=min_assists_val,
            )

        if not rows:
            st.info("No hay datos de scouting en el template.")
            return

        df = pd.DataFrame(rows)
        preferred = ["player_name", "squad", "player_nation", "player_position", "player_age", "player_minutes_played", "minutes_played", "player_goals", "player_assists", "liga"]
        cols = [c for c in preferred if c in df.columns]
        others = [c for c in df.columns if c not in cols]
        df = df[cols + others] if cols else df

        st.markdown("### Resultados")
        st.dataframe(df, use_container_width=True, height=400)
        st.caption(f"Total: {len(df)} jugadores.")

        st.markdown("---")
        st.markdown("### 📋 Informe Transfermarkt")
        player_for_report = st.selectbox(
            "Selecciona un jugador para ver su informe de Transfermarkt",
            options=[""] + list(df["player_name"].dropna().astype(str).unique()),
            index=0,
        )
        if player_for_report:
            with st.spinner("Cargando informe Transfermarkt..."):
                report = get_transfermarkt_player_supabase(player_for_report)
            if report:
                self._render_transfermarkt_report(report)
            else:
                st.info("No se encontró información de Transfermarkt para este jugador.")


def main():
    """Standalone run for testing."""
    import os
    os.chdir(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
    st.set_page_config(page_title="Scouting", layout="wide")
    page = ScoutingPage()
    page.render()


if __name__ == "__main__":
    main()
