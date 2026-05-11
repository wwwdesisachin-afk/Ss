
"""
Persistent user data: cards, XI, debut status.
Stored in user_data.json next to this file.
"""

import json
import os

DATA_FILE = os.path.join(os.path.dirname(__file__), "user_data.json")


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
        data[uid] = {"cards": [], "xi": [], "debut_done": False}
    return data[uid]


def has_debuted(user_id: int) -> bool:
    data = load_all()
    u = get_user(data, user_id)
    return u.get("debut_done", False)


def save_debut(user_id: int, cards: list[dict]):
    data = load_all()
    u = get_user(data, user_id)
    u["debut_done"] = True
    u["cards"] = cards
    save_all(data)


def get_cards(user_id: int) -> list[dict]:
    data = load_all()
    u = get_user(data, user_id)
    return u.get("cards", [])


def get_xi(user_id: int) -> list[dict]:
    data = load_all()
    u = get_user(data, user_id)
    return u.get("xi", [])


def save_xi(user_id: int, xi: list[dict]):
    data = load_all()
    u = get_user(data, user_id)
    u["xi"] = xi
    save_all(data)


def has_valid_xi(user_id: int) -> bool:
    from players import validate_xi
    xi = get_xi(user_id)
    return len(xi) >= 10 and validate_xi(xi) is None
