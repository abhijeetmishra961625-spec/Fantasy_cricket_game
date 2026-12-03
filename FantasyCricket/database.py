"""All database access for the Fantasy Cricket application."""
import os
import sqlite3

from create_database import DB_PATH, create_database


def get_connection():
    """Open the database (creating it first if the file is missing)."""
    if not os.path.exists(DB_PATH):
        create_database(DB_PATH)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _query(sql, params=()):
    connection = get_connection()
    try:
        return connection.execute(sql, params).fetchall()
    finally:
        connection.close()


def get_all_players():
    """Return {player: (category, value)} for every player in the stats table."""
    rows = _query("SELECT player, ctg, value FROM stats ORDER BY player")
    return {row["player"]: (row["ctg"], row["value"]) for row in rows}


def get_match_names():
    rows = _query("SELECT DISTINCT matchname FROM match ORDER BY matchname")
    return [row["matchname"] for row in rows]


def get_match_record(match_name, player):
    """Return the match row of one player as a dict (None if he did not play)."""
    rows = _query("SELECT * FROM match WHERE matchname = ? AND player = ?", (match_name, player))
    return dict(rows[0]) if rows else None


def get_team_names():
    return [row["name"] for row in _query("SELECT name FROM teams ORDER BY name")]


def get_team(team_name):
    """Return (list_of_players, value) for a saved team, or None."""
    rows = _query("SELECT players, value FROM teams WHERE name = ?", (team_name,))
    if not rows:
        return None
    return rows[0]["players"].split(","), rows[0]["value"]


def save_team(team_name, players, value):
    """Insert the team, replacing an older team with the same name."""
    connection = get_connection()
    try:
        with connection:
            connection.execute("INSERT OR REPLACE INTO teams (name, players, value) VALUES (?,?,?)",
                               (team_name, ",".join(players), value))
    finally:
        connection.close()
