"""Creates fantasy_cricket.db with the three required tables: match, stats, teams.

Run once:  python create_database.py
"""
import os
import random
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fantasy_cricket.db")

# player, scored, faced, fours, sixes, bowled(balls), maiden, given, wkts, catches, stumping, ro,
# value, matches, runs, 100s, 50s, ctg      (data exactly as given in the problem statement)
PLAYER_DATA = [
    ("Kohli",        102, 98, 8, 2,  0, 0,  0, 0, 0, 0, 1, 120, 189, 8257, 28, 43, "BAT"),
    ("Yuvraj",        12, 20, 1, 0, 48, 0, 36, 1, 0, 0, 0, 100,  86, 3589, 10, 21, "BAT"),
    ("Rahane",        49, 75, 3, 0,  0, 0,  0, 0, 1, 0, 0, 100, 158, 5435, 11, 31, "BAT"),
    ("Dhawan",        32, 35, 4, 0,  0, 0,  0, 0, 0, 0, 0,  85,  25,  565,  2,  1, "AR"),
    ("Dhoni",         56, 45, 3, 1,  0, 0,  0, 0, 3, 2, 0,  75,  78, 2573,  3, 19, "BAT"),
    ("Axar",           8,  4, 2, 0, 48, 2, 35, 1, 0, 0, 0, 100,  67,  208,  0,  0, "BWL"),
    ("Pandya",        42, 36, 3, 3, 30, 0, 25, 0, 1, 0, 0,  75,  70,   77,  0,  0, "BWL"),
    ("Jadeja",        18, 10, 1, 1, 60, 3, 50, 2, 0, 0, 1,  85,  16,    1,  0,  0, "BWL"),
    ("Kedar",         65, 60, 7, 0, 24, 0, 24, 0, 0, 0, 0,  90, 111,  675,  0,  1, "BWL"),
    ("Ashwin",        23, 42, 3, 0, 60, 2, 45, 6, 0, 0, 0, 100, 136, 1914,  0, 10, "AR"),
    ("Umesh",          0,  0, 0, 0, 54, 0, 50, 4, 1, 0, 0, 110, 296, 9496, 10, 64, "WK"),
    ("Bumrah",         0,  0, 0, 0, 60, 2, 49, 1, 0, 0, 0,  60,  73, 1365,  0,  8, "WK"),
    ("Bhuwaneshwar",  15, 12, 2, 0, 60, 1, 46, 2, 0, 0, 0,  75,  17,  289,  0,  2, "AR"),
    ("Rohit",         46, 65, 5, 1,  0, 0,  0, 0, 1, 0, 0,  85, 304, 8701, 14, 52, "BAT"),
    ("Kartick",       29, 42, 3, 0,  0, 0,  0, 0, 2, 0, 1,  75,  11,  111,  0,  0, "AR"),
]

MATCH_NAMES = ["Match1", "Match2", "Match3", "Match4", "Match5", "Match6"]

SCHEMA = """
DROP TABLE IF EXISTS match;
DROP TABLE IF EXISTS stats;
DROP TABLE IF EXISTS teams;

CREATE TABLE match (
    matchname TEXT    NOT NULL,
    player    TEXT    NOT NULL,
    scored    INTEGER NOT NULL DEFAULT 0,
    faced     INTEGER NOT NULL DEFAULT 0,
    fours     INTEGER NOT NULL DEFAULT 0,
    sixes     INTEGER NOT NULL DEFAULT 0,
    bowled    INTEGER NOT NULL DEFAULT 0,   -- balls bowled
    maiden    INTEGER NOT NULL DEFAULT 0,
    given     INTEGER NOT NULL DEFAULT 0,   -- runs given
    wkts      INTEGER NOT NULL DEFAULT 0,
    catches   INTEGER NOT NULL DEFAULT 0,
    stumping  INTEGER NOT NULL DEFAULT 0,
    ro        INTEGER NOT NULL DEFAULT 0,   -- run outs
    PRIMARY KEY (matchname, player)
);

CREATE TABLE stats (
    player  TEXT    PRIMARY KEY,
    matches INTEGER NOT NULL,
    runs    INTEGER NOT NULL,
    "100s"  INTEGER NOT NULL,
    "50s"   INTEGER NOT NULL,
    value   INTEGER NOT NULL,
    ctg     TEXT    NOT NULL CHECK (ctg IN ('BAT', 'BWL', 'AR', 'WK'))
);

CREATE TABLE teams (
    name    TEXT    PRIMARY KEY,
    players TEXT    NOT NULL,      -- comma separated player names
    value   INTEGER NOT NULL       -- total points (value) used by the team
);
"""


def generate_extra_match(rng, ctg):
    """Plausible random performance for one player (used for Match2..Match6)."""
    scored = faced = fours = sixes = 0
    if ctg in ("BAT", "AR", "WK") or rng.random() < 0.6:
        faced = rng.randint(0, 90)
        scored = int(faced * rng.uniform(0.4, 1.6)) if faced else 0
        fours = rng.randint(0, scored // 4) if scored else 0
        sixes = rng.randint(0, max(0, (scored - 4 * fours) // 6)) if scored else 0
    bowled = maiden = given = wkts = 0
    if ctg in ("BWL", "AR", "WK") and rng.random() < 0.85:
        bowled = rng.choice([12, 24, 30, 36, 48, 54, 60])
        given = int(bowled / 6 * rng.uniform(1.5, 7.5))
        wkts = rng.randint(0, 5)
        maiden = rng.randint(0, 2)
    return (scored, faced, fours, sixes, bowled, maiden, given, wkts,
            rng.randint(0, 2), rng.randint(0, 1) if ctg == "WK" else 0, rng.randint(0, 1))


def create_database(path=DB_PATH):
    connection = sqlite3.connect(path)
    try:
        connection.executescript(SCHEMA)
        # Match1 = the match data supplied in the problem statement.
        for row in PLAYER_DATA:
            connection.execute("INSERT INTO match VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                               ("Match1",) + row[:12])
            connection.execute('INSERT INTO stats (player, value, matches, runs, "100s", "50s", ctg) '
                               "VALUES (?,?,?,?,?,?,?)", (row[0],) + row[12:])
        # Match2..Match6 = generated sample data so the match drop-down has real choices.
        rng = random.Random(2026)
        for name in MATCH_NAMES[1:]:
            for row in PLAYER_DATA:
                connection.execute("INSERT INTO match VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                                   (name, row[0]) + generate_extra_match(rng, row[-1]))
        connection.commit()
    finally:
        connection.close()
    return path


if __name__ == "__main__":
    print("Database created:", create_database())
