
TOSS_HEAD_EMOJI = "🟡"
TOSS_TAIL_EMOJI = "⚫"

TIMELINE_EMOJIS = {
    "0":    "<:cs_dot:1503331248754659462>",
    "1":    "<:cs_1run:1503331252349177936>",
    "2":    "<:cs_2run:1503331255419277453>",
    "3":    "<:cs_3run:1503331259248672848>",
    "4":    "<a:cs_4run:1503331265456242781>",
    "6":    "<a:cs_6run:1503331270258724904>",
    "W":    "<:cs_wicket:1503331273752449045>",
    "NB":   "<:cs_noball:1503331277095567534>",
    "NB+1": "<:cs_noball1:1503331280631234581>",
    "Wd":   "⬜",
}

BOWLING_TYPE_ICON = {
    "Fast":     "⚡",
    "Off Spin": "🌀",
    "Leg Spin": "🔄",
}

# Delivery speeds (min, max) in kmph
BALL_SPEEDS = {
    "Inswing":     (120, 138),
    "Outswing":    (118, 136),
    "Slow":        (100, 118),
    "Fast":        (138, 152),
    "Bouncer":     (136, 152),
    "Good":        (124, 140),
    "Full":        (126, 140),
    "Yorker":      (138, 150),
    "Cutter":      (115, 130),
    # Spin
    "Off Break":   (85, 98),
    "Doosra":      (88, 100),
    "Carrom Ball": (85, 96),
    "Arm Ball":    (88, 98),
    "Top Spin":    (85, 96),
    "Drift Ball":  (82, 95),
    "Leg Break":   (82, 95),
    "Googly":      (82, 92),
    "Flipper":     (88, 98),
    "Top Spinner": (83, 96),
    "Slider":      (83, 95),
}

BALL_DESCRIPTIONS = {
    "Inswing":     "full inswinging delivery",
    "Outswing":    "outswinging good length delivery",
    "Slow":        "slow delivery",
    "Fast":        "quick bouncer",
    "Bouncer":     "quick bouncer",
    "Good":        "good length delivery",
    "Full":        "full delivery",
    "Yorker":      "toe-crushing yorker",
    "Cutter":      "off-cutter",
    # Spin
    "Off Break":   "off-break",
    "Doosra":      "doosra",
    "Carrom Ball": "carrom ball",
    "Arm Ball":    "arm ball",
    "Top Spin":    "top-spinner",
    "Drift Ball":  "drifting delivery",
    "Leg Break":   "leg-break",
    "Googly":      "googly",
    "Flipper":     "flipper",
    "Top Spinner": "top-spinner",
    "Slider":      "slider",
}

SHOT_DESCRIPTIONS = {
    "Drive":  "drove",
    "Loft":   "lofted",
    "Defend": "defended",
    "Sweep":  "swept",
    "Cut":    "cut",
    "Leave":  "left",
    "Pull":   "pulled",
    "Scoop":  "scooped",
}

FAST_DELIVERIES     = ["Inswing", "Outswing", "Slow", "Fast", "Bouncer", "Good", "Full", "Yorker"]
OFF_SPIN_DELIVERIES = ["Off Break", "Doosra", "Carrom Ball", "Arm Ball", "Top Spin"]
LEG_SPIN_DELIVERIES = ["Drift Ball", "Leg Break", "Googly", "Flipper", "Top Spinner", "Slider"]

BOWLING_DELIVERIES = {
    "Fast":     FAST_DELIVERIES,
    "Off Spin": OFF_SPIN_DELIVERIES,
    "Leg Spin": LEG_SPIN_DELIVERIES,
}

BATTING_SHOTS = ["Drive", "Loft", "Defend", "Sweep", "Cut", "Leave", "Pull", "Scoop"]

COUNTRY_FLAGS = {
    "India":       "🇮🇳",
    "Australia":   "🇦🇺",
    "England":     "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
    "Pakistan":    "🇵🇰",
    "South Africa":"🇿🇦",
    "New Zealand": "🇳🇿",
    "West Indies": "🌴",
    "Bangladesh":  "🇧🇩",
    "Sri Lanka":   "🇱🇰",
    "Afghanistan": "🇦🇫",
    "Zimbabwe":    "🇿🇼",
    "Ireland":     "🇮🇪",
}

VENUES = [
    {"name": "Wankhede Stadium",         "city": "Mumbai",      "pitch": "Dry",       "weather": "Clear",   "temp": 32},
    {"name": "Eden Gardens",             "city": "Kolkata",     "pitch": "Humid",     "weather": "Cloudy",  "temp": 29},
    {"name": "Melbourne Cricket Ground", "city": "Melbourne",   "pitch": "Dry",       "weather": "Clear",   "temp": 27},
    {"name": "Lords Cricket Ground",     "city": "London",      "pitch": "Overcast",  "weather": "Cloudy",  "temp": 17},
    {"name": "The Oval",                 "city": "London",      "pitch": "Overcast",  "weather": "Cloudy",  "temp": 16},
    {"name": "Headingley",               "city": "Leeds",       "pitch": "Grassy",    "weather": "Rainy",   "temp": 14},
    {"name": "Gaddafi Stadium",          "city": "Lahore",      "pitch": "Dry",       "weather": "Clear",   "temp": 35},
    {"name": "National Stadium",         "city": "Karachi",     "pitch": "Dry",       "weather": "Clear",   "temp": 36},
    {"name": "Newlands",                 "city": "Cape Town",   "pitch": "Bouncy",    "weather": "Windy",   "temp": 22},
    {"name": "SuperSport Park",          "city": "Centurion",   "pitch": "Bouncy",    "weather": "Clear",   "temp": 26},
    {"name": "Sinhalese Sports Club",    "city": "Colombo",     "pitch": "Spinning",  "weather": "Humid",   "temp": 31},
    {"name": "Shere Bangla Stadium",     "city": "Dhaka",       "pitch": "Spinning",  "weather": "Humid",   "temp": 30},
    {"name": "Basin Reserve",            "city": "Wellington",  "pitch": "Grassy",    "weather": "Windy",   "temp": 15},
    {"name": "Gabba",                    "city": "Brisbane",    "pitch": "Bouncy",    "weather": "Clear",   "temp": 29},
    {"name": "SCG",                      "city": "Sydney",      "pitch": "Dry",       "weather": "Clear",   "temp": 26},
    {"name": "M. Chinnaswamy Stadium",   "city": "Bangalore",   "pitch": "Spinning",  "weather": "Clear",   "temp": 24},
    {"name": "Narendra Modi Stadium",    "city": "Ahmedabad",   "pitch": "Dry",       "weather": "Clear",   "temp": 33},
    {"name": "Arun Jaitley Stadium",     "city": "Delhi",       "pitch": "Dry",       "weather": "Hazy",    "temp": 31},
    {"name": "Queen's Park Oval",        "city": "Trinidad",    "pitch": "Grassy",    "weather": "Partly Cloudy", "temp": 29},
    {"name": "Kensington Oval",          "city": "Barbados",    "pitch": "Bouncy",    "weather": "Clear",   "temp": 30},
]

UMPIRES = [
    "Michael Gough",
    "Richard Illingworth",
    "Kumar Dharmasena",
    "Marais Erasmus",
    "Paul Reiffel",
    "Rod Tucker",
    "Chris Gaffaney",
    "Aleem Dar",
    "Nitin Menon",
    "Joel Wilson",
    "Ahsan Raza",
    "Adrian Holdstock",
]

PITCH_EMOJI = {
    "Dry":      "🏜️",
    "Humid":    "💧",
    "Bouncy":   "⬆️",
    "Grassy":   "🌿",
    "Green":    "🌿",
    "Overcast": "☁️",
    "Spinning": "🌀",
    "Hazy":     "🌫️",
    "Partly Cloudy": "⛅",
}

WEATHER_EMOJI = {
    "Clear":          "☀️",
    "Cloudy":         "⛅",
    "Partly Cloudy":  "⛅",
    "Rainy":          "🌧️",
    "Windy":          "💨",
    "Humid":          "🌫️",
    "Hazy":           "🌫️",
}

SAMPLE_TEAMS = {
    "India": {
        "name": "India",
        "ovr": 90,
        "chem": 94,
        "players": [
            {"name": "Rohit Sharma",     "country": "India", "ovr": 92, "bat": 95, "bowl": 45, "bowling_type": "Fast",    "role": "Batter",      "card": "🥇"},
            {"name": "Virat Kohli",      "country": "India", "ovr": 94, "bat": 97, "bowl": 40, "bowling_type": None,      "role": "Batter",      "card": "🥇"},
            {"name": "Shubman Gill",     "country": "India", "ovr": 88, "bat": 90, "bowl": 28, "bowling_type": None,      "role": "Batter",      "card": "🥈"},
            {"name": "Suryakumar Yadav", "country": "India", "ovr": 91, "bat": 93, "bowl": 22, "bowling_type": None,      "role": "Batter",      "card": "🥇"},
            {"name": "Rishabh Pant",     "country": "India", "ovr": 88, "bat": 90, "bowl": 15, "bowling_type": None,      "role": "WK",          "card": "🥇"},
            {"name": "Hardik Pandya",    "country": "India", "ovr": 87, "bat": 82, "bowl": 84, "bowling_type": "Fast",    "role": "All-Rounder", "card": "🥇"},
            {"name": "Ravindra Jadeja",  "country": "India", "ovr": 89, "bat": 78, "bowl": 88, "bowling_type": "Off Spin","role": "All-Rounder", "card": "🥇"},
            {"name": "Kuldeep Yadav",    "country": "India", "ovr": 83, "bat": 38, "bowl": 87, "bowling_type": "Leg Spin","role": "Bowler",      "card": "🥈"},
            {"name": "Jasprit Bumrah",   "country": "India", "ovr": 92, "bat": 28, "bowl": 96, "bowling_type": "Fast",    "role": "Bowler",      "card": "🥇"},
            {"name": "Mohammed Siraj",   "country": "India", "ovr": 84, "bat": 25, "bowl": 85, "bowling_type": "Fast",    "role": "Bowler",      "card": "🥈"},
            {"name": "Yuzvendra Chahal", "country": "India", "ovr": 82, "bat": 22, "bowl": 84, "bowling_type": "Leg Spin","role": "Bowler",      "card": "🥈"},
        ],
    },
    "Australia": {
        "name": "Australia",
        "ovr": 89,
        "chem": 91,
        "players": [
            {"name": "David Warner",   "country": "Australia", "ovr": 91, "bat": 93, "bowl": 42, "bowling_type": None,      "role": "Batter",      "card": "🥇"},
            {"name": "Travis Head",    "country": "Australia", "ovr": 89, "bat": 91, "bowl": 50, "bowling_type": "Off Spin","role": "Batter",      "card": "🥇"},
            {"name": "Steve Smith",    "country": "Australia", "ovr": 92, "bat": 94, "bowl": 55, "bowling_type": "Leg Spin","role": "Batter",      "card": "🥇"},
            {"name": "Glenn Maxwell",  "country": "Australia", "ovr": 88, "bat": 86, "bowl": 80, "bowling_type": "Off Spin","role": "All-Rounder", "card": "🥇"},
            {"name": "Matthew Wade",   "country": "Australia", "ovr": 82, "bat": 80, "bowl": 15, "bowling_type": None,      "role": "WK",          "card": "🥈"},
            {"name": "Cameron Green",  "country": "Australia", "ovr": 84, "bat": 80, "bowl": 82, "bowling_type": "Fast",    "role": "All-Rounder", "card": "🥈"},
            {"name": "Pat Cummins",    "country": "Australia", "ovr": 90, "bat": 60, "bowl": 93, "bowling_type": "Fast",    "role": "Bowler",      "card": "🥇"},
            {"name": "Mitchell Starc", "country": "Australia", "ovr": 89, "bat": 42, "bowl": 91, "bowling_type": "Fast",    "role": "Bowler",      "card": "🥇"},
            {"name": "Adam Zampa",     "country": "Australia", "ovr": 84, "bat": 28, "bowl": 85, "bowling_type": "Leg Spin","role": "Bowler",      "card": "🥈"},
            {"name": "Josh Hazlewood", "country": "Australia", "ovr": 87, "bat": 22, "bowl": 88, "bowling_type": "Fast",    "role": "Bowler",      "card": "🥇"},
            {"name": "Nathan Lyon",    "country": "Australia", "ovr": 84, "bat": 35, "bowl": 85, "bowling_type": "Off Spin","role": "Bowler",      "card": "🥈"},
        ],
    },
}
