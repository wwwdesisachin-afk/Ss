
"""
Persistent user data: cards, XI, debut status, and career player stats.
Stored in user_data.json next to this file.
"""

import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "user_data.json")

_DEFAULT_BAT  = lambda: {"innings": 0, "runs": 0, "balls": 0, "fifties": 0, "hundreds": 0, "best": None}
_DEFAULT_BOWL = lambda: {"innings": 0, "wickets": 0, "runs": 0, "balls": 0, "three_fers": 0, "five_fers": 0, "best": None}


def load_all() -> dict:
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_all(data: dict):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def get_user(data: dict, user_id: int) -> dict:
    uid = str(user_id)
    if uid not in data:
        data[uid] = {"cards": [], "xi": [], "debut_done": False, "player_stats": {}}
    if "player_stats" not in data[uid]:
        data[uid]["player_stats"] = {}
    return data[uid]


# ──────────────────────────────────────────────────────────────────────────────
# Basic card / XI helpers
# ──────────────────────────────────────────────────────────────────────────────

def has_debuted(user_id: int) -> bool:
    data = load_all()
    return get_user(data, user_id).get("debut_done", False)


def save_debut(user_id: int, cards: list[dict]):
    data = load_all()
    u = get_user(data, user_id)
    u["debut_done"] = True
    u["cards"] = cards
    save_all(data)


def get_cards(user_id: int) -> list[dict]:
    data = load_all()
    return get_user(data, user_id).get("cards", [])


def get_xi(user_id: int) -> list[dict]:
    data = load_all()
    return get_user(data, user_id).get("xi", [])


def save_xi(user_id: int, xi: list[dict]):
    data = load_all()
    u = get_user(data, user_id)
    u["xi"] = xi
    save_all(data)


def has_valid_xi(user_id: int) -> bool:
    from players import validate_xi
    xi = get_xi(user_id)
    return len(xi) >= 10 and validate_xi(xi) is None


# ──────────────────────────────────────────────────────────────────────────────
# Career player stats
# ──────────────────────────────────────────────────────────────────────────────

def get_player_stats(user_id: int, player_name: str) -> dict:
    """Return {'bat': {...}, 'bowl': {...}} for a player owned by this user."""
    data = load_all()
    u = get_user(data, user_id)
    ps = u["player_stats"]
    if player_name not in ps:
        return {"bat": _DEFAULT_BAT(), "bowl": _DEFAULT_BOWL()}
    entry = ps[player_name]
    if "bat" not in entry:
        entry["bat"] = _DEFAULT_BAT()
    if "bowl" not in entry:
        entry["bowl"] = _DEFAULT_BOWL()
    return entry


def record_bat_innings(user_id: int, player_name: str, runs: int, balls: int, not_out: bool = False):
    """Update career batting stats for a player after one innings."""
    data = load_all()
    u = get_user(data, user_id)
    ps = u["player_stats"]
    if player_name not in ps:
        ps[player_name] = {"bat": _DEFAULT_BAT(), "bowl": _DEFAULT_BOWL()}
    if "bat" not in ps[player_name]:
        ps[player_name]["bat"] = _DEFAULT_BAT()

    s = ps[player_name]["bat"]
    s["innings"] += 1
    s["runs"]    += runs
    s["balls"]   += balls

    if runs >= 100:
        s["hundreds"] += 1
    elif runs >= 50:
        s["fifties"]  += 1

    # Best score
    best = s.get("best")
    if best is None or runs > best["score"]:
        s["best"] = {"score": runs, "not_out": not_out}

    save_all(data)


def record_bowl_innings(user_id: int, player_name: str, wickets: int, runs: int, balls: int):
    """Update career bowling stats for a player after one spell."""
    if balls == 0:
        return
    data = load_all()
    u = get_user(data, user_id)
    ps = u["player_stats"]
    if player_name not in ps:
        ps[player_name] = {"bat": _DEFAULT_BAT(), "bowl": _DEFAULT_BOWL()}
    if "bowl" not in ps[player_name]:
        ps[player_name]["bowl"] = _DEFAULT_BOWL()

    s = ps[player_name]["bowl"]
    s["innings"]  += 1
    s["wickets"]  += wickets
    s["runs"]     += runs
    s["balls"]    += balls

    if wickets >= 5:
        s["five_fers"]  += 1
    elif wickets >= 3:
        s["three_fers"] += 1

    # Best bowling (most wickets; if tied, fewest runs)
    best = s.get("best")
    if best is None:
        s["best"] = {"wickets": wickets, "runs": runs}
    elif wickets > best["wickets"] or (wickets == best["wickets"] and runs < best["runs"]):
        s["best"] = {"wickets": wickets, "runs": runs}

    save_all(data)


def update_match_stats(game) -> None:
    """
    Called once at match end. Reads game.batsman_stats / bowler_stats and
    updates career records for both users' players.
    """
    # Determine which user owns each player
    def find_owner(player_name: str) -> int | None:
        for uid, team in game.teams.items():
            for p in team["players"]:
                if p["name"] == player_name:
                    return uid
        return None

    # Batting stats
    for player_name, bat_s in game.batsman_stats.items():
        owner = find_owner(player_name)
        if owner:
            # not_out: not in dismissed list (check both innings)
            not_out = player_name not in game.dismissed
            record_bat_innings(owner, player_name, bat_s["runs"], bat_s["balls"], not_out)

    # Bowling stats
    for player_name, bowl_s in game.bowler_stats.items():
        owner = find_owner(player_name)
        if owner:
            record_bowl_innings(owner, player_name, bowl_s["wickets"], bowl_s["runs"], bowl_s["balls"])
