
import random

# Delivery × Shot matchup matrix
# Deliveries: Inswing, Outswing, Slow, Fast, Bouncer, Good, Full, Yorker (fast types)
#             Off Break, Doosra, Carrom Ball, Arm Ball, Top Spin (off-spin)
#             Drift Ball, Leg Break, Googly, Flipper, Top Spinner, Slider (leg-spin)
# Shots: Drive, Loft, Defend, Sweep, Cut, Leave, Pull, Scoop

MATCHUP_MATRIX = {
    # ── Inswing ──────────────────────────────────────────────────────────────
    ("Inswing", "Drive"):   {"bat": 0.7, "wkt": 1.6},
    ("Inswing", "Loft"):    {"bat": 0.8, "wkt": 1.8},
    ("Inswing", "Defend"):  {"bat": 0.4, "wkt": 0.6},
    ("Inswing", "Sweep"):   {"bat": 0.5, "wkt": 1.5},
    ("Inswing", "Cut"):     {"bat": 0.8, "wkt": 1.4},
    ("Inswing", "Leave"):   {"bat": 0.1, "wkt": 1.3},
    ("Inswing", "Pull"):    {"bat": 0.7, "wkt": 1.3},
    ("Inswing", "Scoop"):   {"bat": 1.1, "wkt": 1.4},

    # ── Outswing ─────────────────────────────────────────────────────────────
    ("Outswing", "Drive"):  {"bat": 0.6, "wkt": 1.8},
    ("Outswing", "Loft"):   {"bat": 0.7, "wkt": 1.9},
    ("Outswing", "Defend"): {"bat": 0.4, "wkt": 0.5},
    ("Outswing", "Sweep"):  {"bat": 0.6, "wkt": 1.4},
    ("Outswing", "Cut"):    {"bat": 1.1, "wkt": 0.9},
    ("Outswing", "Leave"):  {"bat": 0.1, "wkt": 0.3},
    ("Outswing", "Pull"):   {"bat": 0.7, "wkt": 1.2},
    ("Outswing", "Scoop"):  {"bat": 0.8, "wkt": 1.6},

    # ── Slow ─────────────────────────────────────────────────────────────────
    ("Slow", "Drive"):      {"bat": 0.8, "wkt": 1.2},
    ("Slow", "Loft"):       {"bat": 1.6, "wkt": 0.9},
    ("Slow", "Defend"):     {"bat": 0.3, "wkt": 0.5},
    ("Slow", "Sweep"):      {"bat": 1.3, "wkt": 0.8},
    ("Slow", "Cut"):        {"bat": 1.1, "wkt": 0.9},
    ("Slow", "Leave"):      {"bat": 0.1, "wkt": 0.6},
    ("Slow", "Pull"):       {"bat": 1.0, "wkt": 1.0},
    ("Slow", "Scoop"):      {"bat": 1.4, "wkt": 0.7},

    # ── Fast ─────────────────────────────────────────────────────────────────
    ("Fast", "Drive"):      {"bat": 1.2, "wkt": 0.9},
    ("Fast", "Loft"):       {"bat": 1.2, "wkt": 1.5},
    ("Fast", "Defend"):     {"bat": 0.3, "wkt": 0.5},
    ("Fast", "Sweep"):      {"bat": 0.5, "wkt": 1.6},
    ("Fast", "Cut"):        {"bat": 1.0, "wkt": 1.0},
    ("Fast", "Leave"):      {"bat": 0.1, "wkt": 0.4},
    ("Fast", "Pull"):       {"bat": 0.8, "wkt": 1.3},
    ("Fast", "Scoop"):      {"bat": 0.7, "wkt": 1.6},

    # ── Bouncer ──────────────────────────────────────────────────────────────
    ("Bouncer", "Drive"):   {"bat": 0.3, "wkt": 2.5},
    ("Bouncer", "Loft"):    {"bat": 0.7, "wkt": 1.6},
    ("Bouncer", "Defend"):  {"bat": 0.2, "wkt": 1.2},
    ("Bouncer", "Sweep"):   {"bat": 0.4, "wkt": 2.0},
    ("Bouncer", "Cut"):     {"bat": 1.2, "wkt": 0.8},
    ("Bouncer", "Leave"):   {"bat": 0.1, "wkt": 0.2},
    ("Bouncer", "Pull"):    {"bat": 1.9, "wkt": 0.6},
    ("Bouncer", "Scoop"):   {"bat": 0.3, "wkt": 2.5},

    # ── Good (Good Length) ───────────────────────────────────────────────────
    ("Good", "Drive"):      {"bat": 1.0, "wkt": 1.0},
    ("Good", "Loft"):       {"bat": 1.2, "wkt": 1.3},
    ("Good", "Defend"):     {"bat": 0.4, "wkt": 0.5},
    ("Good", "Sweep"):      {"bat": 0.7, "wkt": 1.2},
    ("Good", "Cut"):        {"bat": 0.8, "wkt": 1.1},
    ("Good", "Leave"):      {"bat": 0.1, "wkt": 0.5},
    ("Good", "Pull"):       {"bat": 0.7, "wkt": 1.2},
    ("Good", "Scoop"):      {"bat": 0.6, "wkt": 1.5},

    # ── Full ─────────────────────────────────────────────────────────────────
    ("Full", "Drive"):      {"bat": 1.9, "wkt": 0.5},
    ("Full", "Loft"):       {"bat": 1.8, "wkt": 1.0},
    ("Full", "Defend"):     {"bat": 0.3, "wkt": 0.4},
    ("Full", "Sweep"):      {"bat": 0.8, "wkt": 1.1},
    ("Full", "Cut"):        {"bat": 0.8, "wkt": 1.1},
    ("Full", "Leave"):      {"bat": 0.1, "wkt": 1.4},
    ("Full", "Pull"):       {"bat": 0.6, "wkt": 1.4},
    ("Full", "Scoop"):      {"bat": 1.5, "wkt": 0.8},

    # ── Yorker ───────────────────────────────────────────────────────────────
    ("Yorker", "Drive"):    {"bat": 0.5, "wkt": 2.0},
    ("Yorker", "Loft"):     {"bat": 0.3, "wkt": 2.5},
    ("Yorker", "Defend"):   {"bat": 0.6, "wkt": 0.7},
    ("Yorker", "Sweep"):    {"bat": 0.4, "wkt": 1.8},
    ("Yorker", "Cut"):      {"bat": 0.4, "wkt": 2.0},
    ("Yorker", "Leave"):    {"bat": 0.1, "wkt": 2.2},
    ("Yorker", "Pull"):     {"bat": 0.3, "wkt": 2.5},
    ("Yorker", "Scoop"):    {"bat": 1.2, "wkt": 1.0},

    # ── Off Break ─────────────────────────────────────────────────────────────
    ("Off Break",   "Drive"):   {"bat": 0.8, "wkt": 1.4},
    ("Off Break",   "Loft"):    {"bat": 1.3, "wkt": 1.2},
    ("Off Break",   "Defend"):  {"bat": 0.4, "wkt": 0.6},
    ("Off Break",   "Sweep"):   {"bat": 1.7, "wkt": 0.5},
    ("Off Break",   "Cut"):     {"bat": 0.7, "wkt": 1.3},
    ("Off Break",   "Leave"):   {"bat": 0.1, "wkt": 0.4},
    ("Off Break",   "Pull"):    {"bat": 0.6, "wkt": 1.4},
    ("Off Break",   "Scoop"):   {"bat": 1.4, "wkt": 0.7},

    ("Doosra",      "Drive"):   {"bat": 0.7, "wkt": 1.5},
    ("Doosra",      "Loft"):    {"bat": 1.0, "wkt": 1.4},
    ("Doosra",      "Defend"):  {"bat": 0.5, "wkt": 0.8},
    ("Doosra",      "Sweep"):   {"bat": 0.5, "wkt": 2.0},
    ("Doosra",      "Cut"):     {"bat": 0.7, "wkt": 1.4},
    ("Doosra",      "Leave"):   {"bat": 0.1, "wkt": 0.5},
    ("Doosra",      "Pull"):    {"bat": 0.6, "wkt": 1.5},
    ("Doosra",      "Scoop"):   {"bat": 1.5, "wkt": 0.8},

    ("Carrom Ball", "Drive"):   {"bat": 0.8, "wkt": 1.3},
    ("Carrom Ball", "Loft"):    {"bat": 1.1, "wkt": 1.3},
    ("Carrom Ball", "Defend"):  {"bat": 0.4, "wkt": 0.7},
    ("Carrom Ball", "Sweep"):   {"bat": 0.9, "wkt": 1.3},
    ("Carrom Ball", "Cut"):     {"bat": 0.9, "wkt": 1.2},
    ("Carrom Ball", "Leave"):   {"bat": 0.1, "wkt": 0.5},
    ("Carrom Ball", "Pull"):    {"bat": 0.7, "wkt": 1.3},
    ("Carrom Ball", "Scoop"):   {"bat": 1.1, "wkt": 1.2},

    ("Arm Ball",    "Drive"):   {"bat": 1.2, "wkt": 0.9},
    ("Arm Ball",    "Loft"):    {"bat": 1.2, "wkt": 1.2},
    ("Arm Ball",    "Defend"):  {"bat": 0.4, "wkt": 0.6},
    ("Arm Ball",    "Sweep"):   {"bat": 0.6, "wkt": 1.5},
    ("Arm Ball",    "Cut"):     {"bat": 0.8, "wkt": 1.2},
    ("Arm Ball",    "Leave"):   {"bat": 0.1, "wkt": 0.4},
    ("Arm Ball",    "Pull"):    {"bat": 0.7, "wkt": 1.3},
    ("Arm Ball",    "Scoop"):   {"bat": 0.7, "wkt": 1.5},

    ("Top Spin",    "Drive"):   {"bat": 0.7, "wkt": 1.4},
    ("Top Spin",    "Loft"):    {"bat": 0.9, "wkt": 1.5},
    ("Top Spin",    "Defend"):  {"bat": 0.5, "wkt": 0.7},
    ("Top Spin",    "Sweep"):   {"bat": 0.8, "wkt": 1.3},
    ("Top Spin",    "Cut"):     {"bat": 0.7, "wkt": 1.3},
    ("Top Spin",    "Leave"):   {"bat": 0.1, "wkt": 0.5},
    ("Top Spin",    "Pull"):    {"bat": 0.7, "wkt": 1.3},
    ("Top Spin",    "Scoop"):   {"bat": 1.0, "wkt": 1.3},

    # ── Leg Spin ─────────────────────────────────────────────────────────────
    ("Drift Ball",  "Drive"):   {"bat": 0.9, "wkt": 1.1},
    ("Drift Ball",  "Loft"):    {"bat": 1.0, "wkt": 1.2},
    ("Drift Ball",  "Defend"):  {"bat": 0.4, "wkt": 0.7},
    ("Drift Ball",  "Sweep"):   {"bat": 1.2, "wkt": 0.9},
    ("Drift Ball",  "Cut"):     {"bat": 0.8, "wkt": 1.2},
    ("Drift Ball",  "Leave"):   {"bat": 0.1, "wkt": 0.5},
    ("Drift Ball",  "Pull"):    {"bat": 0.7, "wkt": 1.2},
    ("Drift Ball",  "Scoop"):   {"bat": 0.8, "wkt": 1.4},

    ("Leg Break",   "Drive"):   {"bat": 0.7, "wkt": 1.4},
    ("Leg Break",   "Loft"):    {"bat": 1.1, "wkt": 1.3},
    ("Leg Break",   "Defend"):  {"bat": 0.4, "wkt": 0.7},
    ("Leg Break",   "Sweep"):   {"bat": 0.7, "wkt": 1.4},
    ("Leg Break",   "Cut"):     {"bat": 1.4, "wkt": 0.7},
    ("Leg Break",   "Leave"):   {"bat": 0.1, "wkt": 0.5},
    ("Leg Break",   "Pull"):    {"bat": 0.6, "wkt": 1.4},
    ("Leg Break",   "Scoop"):   {"bat": 0.8, "wkt": 1.5},

    ("Googly",      "Drive"):   {"bat": 0.6, "wkt": 1.8},
    ("Googly",      "Loft"):    {"bat": 0.9, "wkt": 1.6},
    ("Googly",      "Defend"):  {"bat": 0.5, "wkt": 0.8},
    ("Googly",      "Sweep"):   {"bat": 0.5, "wkt": 2.1},
    ("Googly",      "Cut"):     {"bat": 0.7, "wkt": 1.5},
    ("Googly",      "Leave"):   {"bat": 0.1, "wkt": 0.6},
    ("Googly",      "Pull"):    {"bat": 0.6, "wkt": 1.6},
    ("Googly",      "Scoop"):   {"bat": 1.7, "wkt": 0.6},

    ("Flipper",     "Drive"):   {"bat": 0.7, "wkt": 1.6},
    ("Flipper",     "Loft"):    {"bat": 0.6, "wkt": 1.8},
    ("Flipper",     "Defend"):  {"bat": 0.5, "wkt": 0.9},
    ("Flipper",     "Sweep"):   {"bat": 0.5, "wkt": 2.0},
    ("Flipper",     "Cut"):     {"bat": 0.6, "wkt": 1.5},
    ("Flipper",     "Leave"):   {"bat": 0.1, "wkt": 0.7},
    ("Flipper",     "Pull"):    {"bat": 0.5, "wkt": 1.8},
    ("Flipper",     "Scoop"):   {"bat": 0.7, "wkt": 1.7},

    ("Top Spinner", "Drive"):   {"bat": 0.7, "wkt": 1.5},
    ("Top Spinner", "Loft"):    {"bat": 0.9, "wkt": 1.5},
    ("Top Spinner", "Defend"):  {"bat": 0.5, "wkt": 0.8},
    ("Top Spinner", "Sweep"):   {"bat": 0.8, "wkt": 1.4},
    ("Top Spinner", "Cut"):     {"bat": 0.8, "wkt": 1.3},
    ("Top Spinner", "Leave"):   {"bat": 0.1, "wkt": 0.6},
    ("Top Spinner", "Pull"):    {"bat": 0.7, "wkt": 1.4},
    ("Top Spinner", "Scoop"):   {"bat": 1.0, "wkt": 1.4},

    ("Slider",      "Drive"):   {"bat": 0.9, "wkt": 1.2},
    ("Slider",      "Loft"):    {"bat": 1.0, "wkt": 1.2},
    ("Slider",      "Defend"):  {"bat": 0.4, "wkt": 0.7},
    ("Slider",      "Sweep"):   {"bat": 1.4, "wkt": 0.7},
    ("Slider",      "Cut"):     {"bat": 0.8, "wkt": 1.2},
    ("Slider",      "Leave"):   {"bat": 0.1, "wkt": 0.5},
    ("Slider",      "Pull"):    {"bat": 0.7, "wkt": 1.3},
    ("Slider",      "Scoop"):   {"bat": 0.9, "wkt": 1.3},
}

BASE_WEIGHTS = {
    "0":  35,
    "1":  22,
    "2":  10,
    "3":   3,
    "4":  11,
    "6":   5,
    "W":   8,
    "Wd":  4,
    "NB":  2,
}


def calculate_outcome(delivery: str, shot: str, bowler_ovr: int, batsman_ovr: int):
    m = MATCHUP_MATRIX.get((delivery, shot), {"bat": 1.0, "wkt": 1.0})
    bat_m = m["bat"]
    wkt_m = m["wkt"]

    ovr_diff = bowler_ovr - batsman_ovr
    ovr_factor = ovr_diff / 100.0

    w = dict(BASE_WEIGHTS)
    for k in ("1", "2", "3", "4", "6"):
        w[k] = max(0.5, w[k] * bat_m * (1 - ovr_factor * 0.25))
    w["W"] = max(0.5, w["W"] * wkt_m * (1 + ovr_factor * 0.5))
    w["0"] = max(1, w["0"] * (1 + ovr_factor * 0.2))

    # Leave ball: almost always dot, low wicket
    if shot == "Leave":
        w["0"] = 80
        for k in ("1", "2", "3", "4", "6"):
            w[k] = 0.2
        w["Wd"] = 6
        w["NB"] = 2
        # Wicket only if bowling at stumps
        if delivery in ("Inswing", "Full", "Yorker"):
            w["W"] = max(2, w["W"])
        else:
            w["W"] = max(0.5, w["W"] * 0.3)

    outcomes = list(w.keys())
    probs = [w[k] for k in outcomes]
    total = sum(probs)
    probs = [p / total for p in probs]

    outcome = random.choices(outcomes, weights=probs, k=1)[0]
    is_extra = outcome in ("Wd", "NB")
    return outcome, is_extra
