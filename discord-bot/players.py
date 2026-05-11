
"""
Large player pool for random card distribution.
OVR ranges:
  Batsmen     : 75-84
  WK          : 75-80
  All-Rounders: 75-80
  Bowlers     : 75-80

Card rarity by OVR:
  83-84 → 💎  (Elite)
  80-82 → 🥇  (Gold)
  75-79 → 🥈  (Silver)
"""

import random


def _card(ovr: int) -> str:
    if ovr >= 83:
        return "💎"
    if ovr >= 80:
        return "🥇"
    return "🥈"


def _p(name, country, ovr, bat, bowl, bowling_type, role):
    return {
        "name": name,
        "country": country,
        "ovr": ovr,
        "bat": bat,
        "bowl": bowl,
        "bowling_type": bowling_type,
        "role": role,
        "card": _card(ovr),
    }


# ──────────────────────────────────────────────────────────────────────────────
# BATSMEN  (OVR 75-84)
# ──────────────────────────────────────────────────────────────────────────────
BATTER_POOL = [
    _p("Rohit Sharma",       "India",        84, 90, 40, None, "Batter"),
    _p("Virat Kohli",        "India",        84, 92, 38, None, "Batter"),
    _p("Shubman Gill",       "India",        82, 85, 28, None, "Batter"),
    _p("Suryakumar Yadav",   "India",        83, 88, 22, None, "Batter"),
    _p("KL Rahul",           "India",        81, 84, 20, None, "Batter"),
    _p("Abhishek Sharma",    "India",        80, 82, 50, "Off Spin", "Batter"),
    _p("Riyan Parag",        "India",        77, 78, 45, "Leg Spin", "Batter"),
    _p("Tilak Varma",        "India",        78, 80, 30, None, "Batter"),
    _p("Rinku Singh",        "India",        79, 81, 30, None, "Batter"),
    _p("David Warner",       "Australia",    83, 89, 42, None, "Batter"),
    _p("Travis Head",        "Australia",    82, 85, 50, "Off Spin", "Batter"),
    _p("Steve Smith",        "Australia",    84, 91, 55, "Leg Spin", "Batter"),
    _p("Josh Inglis",        "Australia",    77, 79, 18, None, "Batter"),
    _p("Matthew Short",      "Australia",    76, 78, 55, "Off Spin", "Batter"),
    _p("Jake Fraser-McGurk", "Australia",    80, 82, 38, None, "Batter"),
    _p("Joe Root",           "England",      84, 91, 62, "Off Spin", "Batter"),
    _p("Ben Duckett",        "England",      80, 83, 30, None, "Batter"),
    _p("Dawid Malan",        "England",      78, 80, 25, None, "Batter"),
    _p("Phil Salt",          "England",      79, 81, 22, None, "Batter"),
    _p("Zak Crawley",        "England",      77, 79, 20, None, "Batter"),
    _p("Babar Azam",         "Pakistan",     84, 92, 30, None, "Batter"),
    _p("Mohammad Rizwan",    "Pakistan",     82, 84, 22, None, "Batter"),
    _p("Fakhar Zaman",       "Pakistan",     80, 83, 25, None, "Batter"),
    _p("Saim Ayub",          "Pakistan",     78, 80, 40, "Off Spin", "Batter"),
    _p("Abdullah Shafique",  "Pakistan",     76, 78, 20, None, "Batter"),
    _p("Rassie van der Dussen","South Africa", 81, 84, 28, None, "Batter"),
    _p("Reeza Hendricks",    "South Africa", 78, 80, 22, None, "Batter"),
    _p("Ryan Rickelton",     "South Africa", 77, 79, 18, None, "Batter"),
    _p("Tony de Zorzi",      "South Africa", 76, 78, 20, None, "Batter"),
    _p("Kane Williamson",    "New Zealand",  83, 89, 45, "Off Spin", "Batter"),
    _p("Finn Allen",         "New Zealand",  79, 82, 22, None, "Batter"),
    _p("Devon Conway",       "New Zealand",  81, 84, 18, None, "Batter"),
    _p("Pathum Nissanka",    "Sri Lanka",    79, 82, 25, None, "Batter"),
    _p("Kusal Mendis",       "Sri Lanka",    80, 83, 20, None, "Batter"),
    _p("Tamim Iqbal",        "Bangladesh",   79, 81, 22, None, "Batter"),
    _p("Litton Das",         "Bangladesh",   77, 79, 18, None, "Batter"),
    _p("Rahmanullah Gurbaz", "Afghanistan",  79, 82, 22, None, "Batter"),
    _p("Ibrahim Zadran",     "Afghanistan",  76, 78, 15, None, "Batter"),
    _p("Nicholas Pooran",    "West Indies",  82, 86, 18, None, "Batter"),
    _p("Brandon King",       "West Indies",  78, 80, 20, None, "Batter"),
    _p("Evin Lewis",         "West Indies",  80, 83, 22, None, "Batter"),
    _p("Lorcan Tucker",      "Ireland",      76, 78, 18, None, "Batter"),
    _p("Paul Stirling",      "Ireland",      79, 82, 45, "Off Spin", "Batter"),
    _p("Mark Chapman",       "New Zealand",  77, 79, 30, "Off Spin", "Batter"),
    _p("Sikandar Raza",      "Zimbabwe",     80, 82, 75, "Off Spin", "Batter"),
]

# ──────────────────────────────────────────────────────────────────────────────
# WICKET KEEPERS  (OVR 75-80)
# ──────────────────────────────────────────────────────────────────────────────
WK_POOL = [
    _p("Rishabh Pant",       "India",        80, 84, 15, None, "WK"),
    _p("Sanju Samson",       "India",        79, 82, 12, None, "WK"),
    _p("Ishan Kishan",       "India",        78, 80, 10, None, "WK"),
    _p("Matthew Wade",       "Australia",    78, 80, 15, None, "WK"),
    _p("Josh Inglis",        "Australia",    77, 79, 14, None, "WK"),
    _p("Jos Buttler",        "England",      80, 85, 18, None, "WK"),
    _p("Ben Foakes",         "England",      77, 78, 12, None, "WK"),
    _p("Sam Billings",       "England",      78, 80, 18, None, "WK"),
    _p("Mohammad Rizwan",    "Pakistan",     80, 82, 20, None, "WK"),
    _p("Sarfaraz Ahmed",     "Pakistan",     76, 78, 18, None, "WK"),
    _p("Quinton de Kock",    "South Africa", 80, 84, 16, None, "WK"),
    _p("Heinrich Klaasen",   "South Africa", 80, 83, 18, None, "WK"),
    _p("Devon Conway",       "New Zealand",  79, 82, 16, None, "WK"),
    _p("Tom Latham",         "New Zealand",  77, 79, 14, None, "WK"),
    _p("Kusal Mendis",       "Sri Lanka",    78, 80, 16, None, "WK"),
    _p("Mushfiqur Rahim",    "Bangladesh",   78, 80, 15, None, "WK"),
    _p("Nurul Hasan",        "Bangladesh",   76, 78, 12, None, "WK"),
    _p("Nicholas Pooran",    "West Indies",  80, 84, 15, None, "WK"),
    _p("Joshua Da Silva",    "West Indies",  75, 77, 12, None, "WK"),
    _p("Lorcan Tucker",      "Ireland",      75, 77, 14, None, "WK"),
    _p("Rahul Tripathi",     "India",        76, 78, 12, None, "WK"),
]

# ──────────────────────────────────────────────────────────────────────────────
# ALL-ROUNDERS  (OVR 75-80)
# ──────────────────────────────────────────────────────────────────────────────
ALLROUNDER_POOL = [
    _p("Hardik Pandya",    "India",        80, 80, 82, "Fast",    "All-Rounder"),
    _p("Ravindra Jadeja",  "India",        80, 76, 85, "Off Spin","All-Rounder"),
    _p("Axar Patel",       "India",        79, 74, 82, "Off Spin","All-Rounder"),
    _p("Shivam Dube",      "India",        77, 76, 70, "Fast",    "All-Rounder"),
    _p("Washington Sundar","India",        78, 72, 80, "Off Spin","All-Rounder"),
    _p("Glenn Maxwell",    "Australia",    80, 82, 78, "Off Spin","All-Rounder"),
    _p("Cameron Green",    "Australia",    79, 78, 80, "Fast",    "All-Rounder"),
    _p("Marcus Stoinis",   "Australia",    78, 78, 76, "Fast",    "All-Rounder"),
    _p("Mitchell Marsh",   "Australia",    80, 80, 78, "Fast",    "All-Rounder"),
    _p("Ben Stokes",       "England",      80, 80, 80, "Fast",    "All-Rounder"),
    _p("Moeen Ali",        "England",      79, 76, 78, "Off Spin","All-Rounder"),
    _p("Liam Livingstone", "England",      79, 80, 76, "Leg Spin","All-Rounder"),
    _p("Imad Wasim",       "Pakistan",     78, 72, 80, "Off Spin","All-Rounder"),
    _p("Shadab Khan",      "Pakistan",     80, 74, 82, "Leg Spin","All-Rounder"),
    _p("Faheem Ashraf",    "Pakistan",     76, 70, 78, "Fast",    "All-Rounder"),
    _p("Wiaan Mulder",     "South Africa", 78, 72, 78, "Fast",    "All-Rounder"),
    _p("Marco Jansen",     "South Africa", 78, 68, 80, "Fast",    "All-Rounder"),
    _p("Daryl Mitchell",   "New Zealand",  79, 78, 72, "Fast",    "All-Rounder"),
    _p("Michael Bracewell","New Zealand",  78, 74, 78, "Off Spin","All-Rounder"),
    _p("Dhananjaya de Silva","Sri Lanka",  79, 76, 80, "Off Spin","All-Rounder"),
    _p("Wanindu Hasaranga","Sri Lanka",    80, 70, 84, "Leg Spin","All-Rounder"),
    _p("Shakib Al Hasan",  "Bangladesh",   80, 76, 82, "Off Spin","All-Rounder"),
    _p("Mehidy Hasan",     "Bangladesh",   78, 70, 80, "Off Spin","All-Rounder"),
    _p("Mohammad Nabi",    "Afghanistan",  79, 72, 80, "Off Spin","All-Rounder"),
    _p("Azmatullah Omarzai","Afghanistan", 77, 72, 76, "Fast",    "All-Rounder"),
    _p("Jason Holder",     "West Indies",  80, 70, 82, "Fast",    "All-Rounder"),
    _p("Romario Shepherd", "West Indies",  78, 74, 78, "Fast",    "All-Rounder"),
    _p("Sikandar Raza",    "Zimbabwe",     79, 78, 76, "Off Spin","All-Rounder"),
    _p("Deepak Hooda",     "India",        76, 74, 70, "Off Spin","All-Rounder"),
    _p("Thisara Perera",   "Sri Lanka",    76, 72, 74, "Fast",    "All-Rounder"),
]

# ──────────────────────────────────────────────────────────────────────────────
# BOWLERS  (OVR 75-80)
# ──────────────────────────────────────────────────────────────────────────────
BOWLER_POOL = [
    # Fast
    _p("Jasprit Bumrah",     "India",        80, 28, 92, "Fast",    "Bowler"),
    _p("Mohammed Siraj",     "India",        78, 25, 82, "Fast",    "Bowler"),
    _p("Arshdeep Singh",     "India",        78, 22, 80, "Fast",    "Bowler"),
    _p("Mukesh Kumar",       "India",        76, 20, 78, "Fast",    "Bowler"),
    _p("Prasidh Krishna",    "India",        77, 22, 79, "Fast",    "Bowler"),
    _p("Pat Cummins",        "Australia",    80, 58, 90, "Fast",    "Bowler"),
    _p("Mitchell Starc",     "Australia",    80, 42, 88, "Fast",    "Bowler"),
    _p("Josh Hazlewood",     "Australia",    79, 22, 85, "Fast",    "Bowler"),
    _p("Nathan Ellis",       "Australia",    76, 20, 78, "Fast",    "Bowler"),
    _p("Spencer Johnson",    "Australia",    77, 22, 79, "Fast",    "Bowler"),
    _p("Jofra Archer",       "England",      80, 28, 88, "Fast",    "Bowler"),
    _p("Mark Wood",          "England",      79, 22, 85, "Fast",    "Bowler"),
    _p("Olly Stone",         "England",      76, 18, 78, "Fast",    "Bowler"),
    _p("Brydon Carse",       "England",      77, 24, 79, "Fast",    "Bowler"),
    _p("Reece Topley",       "England",      78, 20, 80, "Fast",    "Bowler"),
    _p("Shaheen Afridi",     "Pakistan",     80, 24, 88, "Fast",    "Bowler"),
    _p("Naseem Shah",        "Pakistan",     79, 22, 84, "Fast",    "Bowler"),
    _p("Haris Rauf",         "Pakistan",     79, 20, 83, "Fast",    "Bowler"),
    _p("Mohammad Hasnain",   "Pakistan",     77, 18, 80, "Fast",    "Bowler"),
    _p("Kagiso Rabada",      "South Africa", 80, 30, 89, "Fast",    "Bowler"),
    _p("Anrich Nortje",      "South Africa", 80, 22, 87, "Fast",    "Bowler"),
    _p("Lungi Ngidi",        "South Africa", 78, 18, 82, "Fast",    "Bowler"),
    _p("Nandre Burger",      "South Africa", 76, 16, 78, "Fast",    "Bowler"),
    _p("Trent Boult",        "New Zealand",  80, 28, 87, "Fast",    "Bowler"),
    _p("Tim Southee",        "New Zealand",  79, 30, 84, "Fast",    "Bowler"),
    _p("Matt Henry",         "New Zealand",  78, 20, 81, "Fast",    "Bowler"),
    _p("Lockie Ferguson",    "New Zealand",  79, 18, 83, "Fast",    "Bowler"),
    _p("Dushmantha Chameera","Sri Lanka",    78, 22, 81, "Fast",    "Bowler"),
    _p("Matheesha Pathirana","Sri Lanka",    79, 20, 84, "Fast",    "Bowler"),
    _p("Mustafizur Rahman",  "Bangladesh",   79, 18, 83, "Fast",    "Bowler"),
    _p("Taskin Ahmed",       "Bangladesh",   78, 16, 81, "Fast",    "Bowler"),
    _p("Fazalhaq Farooqi",   "Afghanistan",  79, 18, 83, "Fast",    "Bowler"),
    _p("Naveen-ul-Haq",      "Afghanistan",  77, 16, 79, "Fast",    "Bowler"),
    _p("Alzarri Joseph",     "West Indies",  79, 22, 84, "Fast",    "Bowler"),
    _p("Akeal Hosein",       "West Indies",  76, 20, 78, "Off Spin","Bowler"),
    # Off Spin
    _p("Ravichandran Ashwin","India",        80, 35, 88, "Off Spin","Bowler"),
    _p("Nathan Lyon",        "Australia",    79, 35, 84, "Off Spin","Bowler"),
    _p("Jack Leach",         "England",      77, 18, 80, "Off Spin","Bowler"),
    _p("Sajid Khan",         "Pakistan",     77, 18, 80, "Off Spin","Bowler"),
    _p("Keshav Maharaj",     "South Africa", 79, 24, 84, "Off Spin","Bowler"),
    _p("Michael Bracewell",  "New Zealand",  77, 68, 78, "Off Spin","Bowler"),
    _p("Maheesh Theekshana", "Sri Lanka",    79, 20, 83, "Off Spin","Bowler"),
    _p("Mehidy Hasan Miraz", "Bangladesh",   78, 65, 80, "Off Spin","Bowler"),
    _p("Mujeeb Ur Rahman",   "Afghanistan",  80, 20, 85, "Off Spin","Bowler"),
    _p("Matthew Forde",      "West Indies",  76, 20, 78, "Off Spin","Bowler"),
    # Leg Spin
    _p("Yuzvendra Chahal",   "India",        79, 22, 83, "Leg Spin","Bowler"),
    _p("Ravi Bishnoi",       "India",        78, 18, 81, "Leg Spin","Bowler"),
    _p("Adam Zampa",         "Australia",    79, 28, 84, "Leg Spin","Bowler"),
    _p("Adil Rashid",        "England",      79, 30, 83, "Leg Spin","Bowler"),
    _p("Abrar Ahmed",        "Pakistan",     78, 16, 81, "Leg Spin","Bowler"),
    _p("Tabraiz Shamsi",     "South Africa", 79, 18, 82, "Leg Spin","Bowler"),
    _p("Ish Sodhi",          "New Zealand",  78, 22, 80, "Leg Spin","Bowler"),
    _p("Rashid Khan",        "Afghanistan",  80, 30, 88, "Leg Spin","Bowler"),
    _p("Noor Ahmad",         "Afghanistan",  77, 16, 80, "Leg Spin","Bowler"),
    _p("Hayley Matthews",    "West Indies",  76, 65, 76, "Off Spin","Bowler"),
    _p("Yannic Cariah",      "West Indies",  76, 20, 78, "Leg Spin","Bowler"),
    _p("Kuldeep Yadav",      "India",        79, 30, 85, "Leg Spin","Bowler"),
]


def get_debut_pack() -> list[dict]:
    """Return a fresh debut pack: 4 bat, 1 WK, 2 AR, 4 bowl = 11 cards."""
    batters     = random.sample(BATTER_POOL, 4)
    wks         = random.sample(WK_POOL, 1)
    allrounders = random.sample(ALLROUNDER_POOL, 2)
    bowlers     = random.sample(BOWLER_POOL, 4)
    return batters + wks + allrounders + bowlers


def count_by_role(players: list[dict]) -> dict:
    counts = {"Batter": 0, "WK": 0, "All-Rounder": 0, "Bowler": 0}
    for p in players:
        role = p.get("role", "Batter")
        counts[role] = counts.get(role, 0) + 1
    return counts


def validate_xi(players: list[dict]) -> str | None:
    """Return error string if XI is invalid, else None."""
    if len(players) < 11:
        return f"XI must have exactly 11 players (you have {len(players)})."
    if len(players) > 11:
        return f"XI must have exactly 11 players (you have {len(players)})."
    c = count_by_role(players)
    if c["Batter"] < 4:
        return f"Need at least 4 batsmen (you have {c['Batter']})."
    if c["WK"] < 1:
        return "Need at least 1 wicket-keeper."
    if c["All-Rounder"] < 2:
        return f"Need at least 2 all-rounders (you have {c['All-Rounder']})."
    if c["Bowler"] < 4:
        return f"Need at least 4 bowlers (you have {c['Bowler']})."
    return None


def build_team_dict(user_display_name: str, xi: list[dict]) -> dict:
    """Build a GameState-compatible team dict from an XI."""
    total_ovr = sum(p["ovr"] for p in xi)
    team_ovr = round(total_ovr / len(xi)) if xi else 0

    # Chemistry: based on country diversity (fewer = higher chem)
    countries = set(p["country"] for p in xi)
    chem = max(50, 100 - (len(countries) - 1) * 8)

    return {
        "name": user_display_name,
        "ovr": team_ovr,
        "chem": chem,
        "players": xi,
    }
