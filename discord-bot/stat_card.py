
"""
Dynamic player stat card image generator.

Batting card  → INNINGS | RUNS | AVERAGE | 50s | 100s | STRIKE RATE | BEST
Bowling card  → INNINGS | WICKETS | STRIKE RATE | ECONOMY | 3WI | 5WI | BEST
"""

import io
import os
from PIL import Image, ImageDraw, ImageFont

_FONT_DIR = "/usr/share/fonts/truetype/dejavu"
_BOLD = os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf")
_REG  = os.path.join(_FONT_DIR, "DejaVuSans.ttf")

W, H = 820, 185

COUNTRY_ABBREV = {
    "India":        "IND", "Australia":   "AUS", "England":     "ENG",
    "Pakistan":     "PAK", "South Africa": "SA",  "New Zealand": "NZ",
    "West Indies":  "WI",  "Bangladesh":  "BAN", "Afghanistan": "AFG",
    "Sri Lanka":    "SL",  "Zimbabwe":    "ZIM", "Ireland":     "IRE",
}


# ──────────────────────────────────────────────────────────────────────────────
# Drawing helpers
# ──────────────────────────────────────────────────────────────────────────────

def _bg_gradient(img: Image.Image):
    # Build a 1-row gradient then scale — ~200× faster than pixel-by-pixel
    row = Image.new("RGB", (W, 1))
    draw = ImageDraw.Draw(row)
    for x in range(W):
        t = x / W
        draw.point((x, 0), fill=(int(10 + t * 14), int(18 + t * 22), int(65 + t * 50)))
    img.paste(row.resize((W, H), Image.NEAREST))


def _draw_left_section(draw: ImageDraw.ImageDraw):
    # Outer dark-red chevron
    pts_outer = [(0, 0), (165, 0), (148, H // 2), (165, H), (0, H)]
    draw.polygon(pts_outer, fill=(110, 12, 22))

    # Inner lighter chevron (depth effect)
    pts_inner = [(0, 0), (150, 0), (133, H // 2), (150, H), (0, H)]
    draw.polygon(pts_inner, fill=(135, 18, 30))

    # Circle ring
    cx, cy, r = 76, H // 2, 64
    draw.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(255, 255, 255), width=3)
    # Inner fill
    draw.ellipse([cx-r+4, cy-r+4, cx+r-4, cy+r-4], fill=(80, 8, 16))

    # Simple cricket figure (white)
    # Head
    draw.ellipse([cx-8, cy-50, cx+8, cy-34], fill=(255, 255, 255))
    # Spine
    draw.line([(cx, cy-34), (cx, cy)], fill=(255, 255, 255), width=3)
    # Bowling arm (raised)
    draw.line([(cx, cy-22), (cx+22, cy-42)], fill=(255, 255, 255), width=3)
    # Other arm
    draw.line([(cx, cy-22), (cx-17, cy-16)], fill=(255, 255, 255), width=3)
    # Right leg
    draw.line([(cx, cy), (cx+15, cy+26)], fill=(255, 255, 255), width=3)
    # Left leg
    draw.line([(cx, cy), (cx-12, cy+26)], fill=(255, 255, 255), width=3)


_FONT_CACHE: tuple | None = None

def _load_fonts() -> tuple:
    global _FONT_CACHE
    if _FONT_CACHE is not None:
        return _FONT_CACHE
    try:
        f_name  = ImageFont.truetype(_BOLD, 46)
        f_label = ImageFont.truetype(_BOLD, 14)
        f_value = ImageFont.truetype(_BOLD, 29)
        f_ctry  = ImageFont.truetype(_BOLD, 17)
    except Exception:
        fb = ImageFont.load_default()
        f_name = f_label = f_value = f_ctry = fb
    _FONT_CACHE = (f_name, f_label, f_value, f_ctry)
    return _FONT_CACHE


def _make_card(player: dict, labels: list[str], values: list[str]) -> bytes:
    img = Image.new("RGB", (W, H))
    _bg_gradient(img)
    draw = ImageDraw.Draw(img)
    _draw_left_section(draw)

    f_name, f_label, f_value, f_ctry = _load_fonts()

    # Player name
    name_text = player["name"].upper()
    draw.text((180, 16), name_text, font=f_name, fill=(255, 255, 255))

    # Country abbreviation (top-right, yellow)
    abbr = COUNTRY_ABBREV.get(player.get("country", ""), player.get("country", "")[:3].upper())
    try:
        aw = draw.textlength(abbr, font=f_ctry)
    except Exception:
        aw = 40
    draw.text((W - aw - 14, 16), abbr, font=f_ctry, fill=(255, 215, 50))

    # Horizontal divider
    draw.line([(180, 90), (W - 14, 90)], fill=(70, 90, 150), width=1)

    # Stats — evenly spaced
    n = len(labels)
    x_start = 192
    x_end   = W - 24
    step    = (x_end - x_start) / max(n - 1, 1)

    for i, (lbl, val) in enumerate(zip(labels, values)):
        cx = int(x_start + i * step)
        try:
            lw = draw.textlength(lbl, font=f_label)
            vw = draw.textlength(val, font=f_value)
        except Exception:
            lw = vw = 0
        draw.text((cx - lw / 2, 97),  lbl, font=f_label, fill=(160, 180, 220))
        draw.text((cx - vw / 2, 118), val, font=f_value, fill=(255, 255, 255))

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf.read()


# ──────────────────────────────────────────────────────────────────────────────
# Stat formatters
# ──────────────────────────────────────────────────────────────────────────────

def _avg(runs: int, innings: int) -> str:
    return f"{runs/innings:.2f}" if innings else "0.00"

def _sr_bat(runs: int, balls: int) -> str:
    return f"{(runs/balls)*100:.2f}" if balls else "0.00"

def _sr_bowl(total_balls: int, wickets: int) -> str:
    return f"{total_balls/wickets:.1f}" if wickets else "—"

def _eco(runs: int, balls: int) -> str:
    return f"{(runs/balls)*6:.2f}" if balls else "0.00"

def _best_bat(best: dict | None) -> str:
    if not best:
        return "—"
    return str(best["score"]) + ("*" if best.get("not_out") else "")

def _best_bowl(best: dict | None) -> str:
    if not best:
        return "—"
    return f"{best['wickets']}/{best['runs']}"


# ──────────────────────────────────────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────────────────────────────────────

def generate_bat_card(player: dict, stats: dict) -> bytes:
    """
    stats keys: innings, runs, balls, fifties, hundreds,
                best (dict: score, not_out)
    """
    inn  = stats.get("innings", 0)
    runs = stats.get("runs", 0)
    balls = stats.get("balls", 0)
    labels = ["INNINGS", "RUNS",     "AVERAGE",        "50s",                "100s",                   "STRIKE RATE",         "BEST"]
    values = [str(inn),  str(runs),  _avg(runs, inn),  str(stats.get("fifties", 0)), str(stats.get("hundreds", 0)), _sr_bat(runs, balls), _best_bat(stats.get("best"))]
    return _make_card(player, labels, values)


def generate_bowl_card(player: dict, stats: dict) -> bytes:
    """
    stats keys: innings, wickets, runs, balls, three_fers, five_fers,
                best (dict: wickets, runs)
    """
    inn  = stats.get("innings", 0)
    wkts = stats.get("wickets", 0)
    runs = stats.get("runs", 0)
    balls = stats.get("balls", 0)
    labels = ["INNINGS", "WICKETS",  "STRIKE RATE",         "ECONOMY",        "3WI",                       "5WI",                       "BEST"]
    values = [str(inn),  str(wkts),  _sr_bowl(balls, wkts), _eco(runs, balls), str(stats.get("three_fers", 0)), str(stats.get("five_fers", 0)), _best_bowl(stats.get("best"))]
    return _make_card(player, labels, values)
