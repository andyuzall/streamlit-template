import logging
from typing import Optional

logger = logging.getLogger(__name__)


def get_supabase_client():
    """No hay cliente Supabase en el template. Devuelve None."""
    return None


def get_user_by_email(email: str) -> Optional[dict]:
    """Template: no se consulta ninguna base de datos. Devuelve None."""
    return None


def get_scouting_players_supabase(
    leagues: Optional[list] = None,
    position: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None,
    min_minutes: Optional[int] = None,
    min_goals: Optional[int] = None,
    min_assists: Optional[int] = None,
) -> list:
    """Template: sin datos de scouting. Devuelve lista vacía."""
    return []


def get_transfermarkt_player_supabase(player_name: str) -> Optional[dict]:
    """Template: sin datos de Transfermarkt. Devuelve None."""
    return None


def get_season_data_supabase(season_year: str) -> dict:
    """Template: sin datos de temporada. Devuelve estructura vacía."""
    import pandas as pd
    return {
        "position": None,
        "players": pd.DataFrame(),
        "fixtures": pd.DataFrame(),
    }
