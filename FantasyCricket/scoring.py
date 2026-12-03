"""Point calculation rules for Fantasy Cricket.

Batting : 1 pt per 2 runs; +5 half century; +10 more for century; 2 pts strike rate 80-100;
          +4 more for strike rate > 100; 1 pt per four; 2 pts per six.
Bowling : 10 pts per wicket; +5 for 3 wickets; +10 more for 5+ wickets; economy rate
          3.5-4.5 -> 4 pts, 2-3.5 -> 7 pts, < 2 -> 10 pts.
Fielding: 10 pts per catch / stumping / run out.
"""


def batting_points(record):
    runs, balls = record["scored"], record["faced"]
    points = runs // 2
    if runs >= 50:
        points += 5
    if runs >= 100:
        points += 10
    if balls > 0:
        strike_rate = runs / balls * 100
        if strike_rate >= 80:
            points += 2
        if strike_rate > 100:
            points += 4
    points += record["fours"] * 1 + record["sixes"] * 2
    return points


def economy_rate(record):
    """Runs given per over (None if the player did not bowl)."""
    if record["bowled"] <= 0:
        return None
    return record["given"] / (record["bowled"] / 6)


def bowling_points(record):
    wickets = record["wkts"]
    points = wickets * 10
    if wickets >= 3:
        points += 5
    if wickets >= 5:
        points += 10
    economy = economy_rate(record)
    if economy is not None:
        if economy < 2:
            points += 10
        elif economy < 3.5:
            points += 7
        elif economy <= 4.5:
            points += 4
    return points


def fielding_points(record):
    return 10 * (record["catches"] + record["stumping"] + record["ro"])


def player_points(record):
    """Total fantasy points of one player's match record (0 if he did not play)."""
    if record is None:
        return 0
    return batting_points(record) + bowling_points(record) + fielding_points(record)
