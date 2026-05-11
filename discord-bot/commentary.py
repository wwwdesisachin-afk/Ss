
import random


def _num_emoji(n: int) -> str:
    digits = {
        "0": "0️⃣", "1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣",
        "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣",
    }
    return "".join(digits[d] for d in str(n))


_WICKET_BY_DELIVERY = {
    "Inswing": [
        "The ball swings back in late and clips the off stump! Magnificently bowled!",
        "Swings in sharply — trapped plumb in front! LBW!",
        "Inswing at its finest! Sneaks past the inside edge into the stumps!",
    ],
    "Outswing": [
        "Outswings late and catches the outside edge — taken at slip!",
        "Lovely outswinger — he had no idea! Edged to the keeper!",
        "Reverse outswing and he's gone! Brilliant delivery!",
    ],
    "Slow": [
        "Change of pace does the trick! Completely deceived — top-edge to mid-on!",
        "Slower ball and he's through it early! Tamely hit straight to the fielder!",
        "Well disguised slower one! He miscues it straight up in the air!",
    ],
    "Fast": [
        "What a delivery! Too quick to handle — stumps shattered!",
        "Sheer pace! Brilliant seam movement — crashes into middle stump!",
        "Thunderbolt! Rattles the off stump before he even moved!",
    ],
    "Bouncer": [
        "Fended it straight to leg gully! Brilliant bumper plan!",
        "Gloved it through to the keeper! Bouncer strategy works!",
        "Top-edged the pull! Skied high to deep square leg!",
    ],
    "Good": [
        "Nips back off the pitch and traps him LBW! Plumb in front!",
        "Good length and some late movement — caught at slip!",
        "Beats the bat and clips the off stump!",
    ],
    "Full": [
        "Overpitched but wicket-to-wicket — LBW! Umpire has no hesitation!",
        "Driven hard straight back — caught and bowled!",
        "Full and straight — bowled through the gate!",
    ],
    "Yorker": [
        "PERFECT YORKER! Slides under the bat and uproots the stumps!",
        "Nailed it! The full delivery crashes into the base of middle stump!",
        "Absolutely unplayable. Batsman had no answer to that yorker!",
    ],
    "Leg Break": [
        "Leg-spin spins sharply and sends the stumps flying!",
        "Pitched on leg, hit the top of off stump — unplayable!",
        "Ripped through the gate! The batsman had no clue!",
    ],
    "Googly": [
        "Deceived by the googly! Completely bamboozled — beaten on the inside edge!",
        "The googly did the damage! He had no idea which way it turned!",
        "Sensational! Googly beats the outside edge — bowled him!",
    ],
    "Flipper": [
        "The flipper skids on low and he's LBW! Trapped!",
        "Low and fast — the flipper crashes into the stumps!",
    ],
    "Off Break": [
        "Turned sharply and clipped the off stump — beautiful!",
        "Big off-break through the gate! What a delivery!",
        "Spun past the outside edge and shattered the stumps!",
    ],
    "Doosra": [
        "The doosra went the other way! He had absolutely no clue!",
        "Doosra magic! Through the gate and hit the top of off stump!",
    ],
    "Carrom Ball": [
        "Carrom ball turns sharply! Catches the outside edge to slip!",
        "Flicked off the fingers — goes the wrong way and bowls him!",
    ],
    "Arm Ball": [
        "Arm ball — doesn't turn and crashes into the stumps! LBW!",
        "Went straight on! Completely deceived — caught at short leg!",
    ],
    "Top Spin": [
        "Extra bounce from the top-spinner and he gloves it to the keeper!",
        "Dips on him late and he miscues to mid-on!",
    ],
    "Drift Ball": [
        "Drifted in and spun the other way — trapped plumb!",
        "Big drift then spin — edge to slip!",
    ],
    "Top Spinner": [
        "Skids through low and fast — LBW! Struck right in front!",
        "Deceived by the extra pace — straight back into the stumps!",
    ],
    "Slider": [
        "Doesn't turn — slides through and clips the off stump!",
        "Deceived in flight — the slider does the job!",
    ],
}

_GENERIC_WICKET = [
    "He's gone! Brilliant delivery beats the bat!",
    "OUT! The bowler is absolutely pumped!",
    "What a catch! He has to walk back!",
    "BOWLED! Stumps all over the place!",
    "LBW! Plumb in front! The umpire has no hesitation!",
]

_BOUNDARY_4 = [
    "CRACKED THROUGH THE COVERS! NOBODY STOPPING THAT! FOUR!",
    "DRIVEN HARD AND TRUE! FOUR ALL THE WAY!",
    "PERFECTLY PLACED THROUGH MID-WICKET! FOUR!",
    "TOO SHORT, TOO WIDE — PUNISHED HARD FOR FOUR!",
    "RACES TO THE ROPES! BEAUTIFUL TIMING! FOUR!",
    "CUT HARD AND SQUARE — SCREAMS TO THE BOUNDARY! FOUR!",
    "HE'S FLICKED THAT OFF HIS HIPS! FOUR RUNS!",
]

_SIX_SHOUTS = [
    "METRES, THE CROWD RISES TO SALUTE THAT!",
    "METRES! INTO THE STANDS! WHAT A HIT!",
    "METRES! THAT'S GONE A LONG, LONG WAY!",
    "METRES! ROW Z, MEET THE CRICKET BALL!",
    "METRES! THAT'S MASSIVE! THE CROWD GOES WILD!",
]


def _wicket_text(delivery: str) -> str:
    options = _WICKET_BY_DELIVERY.get(delivery, _GENERIC_WICKET)
    return random.choice(options)


def build_ball_commentary(
    bowler_name: str, bowler_ovr: int,
    delivery: str, speed: float,
    batsman_name: str, shot: str,
    outcome: str,
    bowling_type: str | None = None,
) -> str:
    from data import BALL_DESCRIPTIONS, SHOT_DESCRIPTIONS

    ball_desc = BALL_DESCRIPTIONS.get(delivery, delivery.lower())
    shot_desc = SHOT_DESCRIPTIONS.get(shot, shot.lower())

    delivery_line = f"**{bowler_name}** : {ball_desc} at **{speed:.1f} kmph**"
    shot_line = f"**{batsman_name}** {shot_desc} the {ball_desc}"

    lines = []

    if outcome == "6":
        dist = random.randint(82, 108)
        shout = random.choice(_SIX_SHOUTS)
        lines.append(f"**{_num_emoji(dist)} {shout}**")

    lines.append(delivery_line)
    lines.append(shot_line)

    if outcome == "4":
        lines.append(f"**{random.choice(_BOUNDARY_4)}**")
    elif outcome == "W":
        lines.append(f"**{_wicket_text(delivery)}**")
        lines.append(f"**{batsman_name} IS OUT** ☝️")
    elif outcome == "Wd":
        lines.append("**Wide!** The ball drifts past the batsman. Extra run awarded.")
    elif outcome == "NB":
        lines.append("**No Ball!** Overstepped! Free hit coming up!")
    elif outcome == "NB+1":
        lines.append("**No Ball!** Overstepped — and the batsman picks up a run too. Two extras!")

    return "\n".join(lines)
