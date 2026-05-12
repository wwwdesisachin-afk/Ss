
from __future__ import annotations
import io
import os
import random
import discord

from game import GameState
from logic import calculate_outcome
from embeds import (
    build_scoreboard_embed, build_result_embed, build_playing_xi_embed,
    build_timeout_embed, build_match_info_embed, build_match_start_embed,
)
from commentary import build_ball_commentary
from data import (
    TOSS_HEAD_EMOJI, TOSS_TAIL_EMOJI, TIMELINE_EMOJIS,
    BALL_SPEEDS, BATTING_SHOTS, BOWLING_DELIVERIES, BALL_DESCRIPTIONS,
)

BANNER_PATH = os.path.join(os.path.dirname(__file__), "match_banner.png")

# channel_id → GameState
active_games: dict[int, GameState] = {}

# user_id → channel_id
user_active_games: dict[int, int] = {}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _timeline_emoji(outcome: str) -> str:
    return TIMELINE_EMOJIS.get(outcome, "•")


def cleanup_game(channel_id: int, game: GameState):
    active_games.pop(channel_id, None)
    user_active_games.pop(game.challenger.id, None)
    user_active_games.pop(game.opponent.id, None)


def _banner_file() -> discord.File:
    return discord.File(BANNER_PATH, filename="match_banner.png")


import asyncio as _asyncio

async def _send_bat_card(channel: discord.TextChannel, player: dict, owner_id: int):
    """Generate and send a batting stat card image for a player (non-blocking)."""
    try:
        import user_data as ud
        from stat_card import generate_bat_card
        stats = ud.get_player_stats(owner_id, player["name"])
        loop = _asyncio.get_event_loop()
        img_bytes = await loop.run_in_executor(None, generate_bat_card, player, stats["bat"])
        fname = f"bat_{player['name'].replace(' ', '_')}.png"
        await channel.send(file=discord.File(io.BytesIO(img_bytes), filename=fname))
    except Exception as e:
        print(f"[StatCard] bat card error: {e}")


async def _send_bowl_card(channel: discord.TextChannel, player: dict, owner_id: int):
    """Generate and send a bowling stat card image for a player (non-blocking)."""
    try:
        import user_data as ud
        from stat_card import generate_bowl_card
        stats = ud.get_player_stats(owner_id, player["name"])
        loop = _asyncio.get_event_loop()
        img_bytes = await loop.run_in_executor(None, generate_bowl_card, player, stats["bowl"])
        fname = f"bowl_{player['name'].replace(' ', '_')}.png"
        await channel.send(file=discord.File(io.BytesIO(img_bytes), filename=fname))
    except Exception as e:
        print(f"[StatCard] bowl card error: {e}")


async def _send_bowling_prompt(channel: discord.TextChannel, game: GameState):
    embed = build_scoreboard_embed(game)
    bowling_type = game.current_bowler["bowling_type"] if game.current_bowler else "Fast"
    if bowling_type == "Fast":
        view = FastBowlingView(game, channel.id)
    else:
        view = BowlingView(game, channel.id)
    await channel.send(
        content=f"Choose your delivery {game.bowling_user.mention}",
        embed=embed,
        view=view,
    )


async def _process_delivery(interaction: discord.Interaction, game: GameState, shot: str):
    delivery = game.pending_delivery
    bowler = game.current_bowler
    striker = game.striker

    outcome, is_extra = calculate_outcome(
        delivery, shot,
        bowler["ovr"], striker["ovr"],
    )

    speed_key = game.pending_delivery_style or delivery
    speed_range = BALL_SPEEDS.get(speed_key, BALL_SPEEDS.get(delivery, (100, 130)))
    speed = random.uniform(*speed_range)

    commentary = build_ball_commentary(
        bowler["name"], bowler["ovr"],
        delivery, speed,
        striker["name"], shot,
        outcome,
        bowling_type=bowler.get("bowling_type"),
    )

    if outcome == "W":
        game.add_legal_ball()
        game.add_wicket()
        game.timeline.append(_timeline_emoji("W"))
    elif outcome == "Wd":
        game.runs[game.innings - 1] += 1
        game.bowler_stats[bowler["name"]]["runs"] += 1
        game.timeline.append(_timeline_emoji("Wd"))
    elif outcome == "NB":
        game.runs[game.innings - 1] += 1
        game.bowler_stats[bowler["name"]]["runs"] += 1
        game.timeline.append(_timeline_emoji("NB"))
    elif outcome == "NB+1":
        game.runs[game.innings - 1] += 2
        game.bowler_stats[bowler["name"]]["runs"] += 2
        game.timeline.append(_timeline_emoji("NB+1"))
    else:
        game.add_legal_ball()
        runs = int(outcome)
        game.add_runs(runs)
        game.timeline.append(_timeline_emoji(outcome))
        if runs in (1, 3):
            game.rotate_strike()

    await interaction.response.defer()
    await interaction.message.edit(view=None)

    channel = interaction.channel
    embed = build_scoreboard_embed(game)

    if game.is_innings_over():
        if game.innings == 1:
            await _do_innings_break(channel, game, commentary, embed)
        else:
            import user_data as _ud
            _ud.update_match_stats(game)
            cleanup_game(interaction.channel_id, game)
            result_embed = build_result_embed(game)
            await channel.send(content=commentary, embed=result_embed)
        return

    if outcome == "W":
        available = game.get_available_batsmen()
        if not available:
            if game.innings == 1:
                await _do_innings_break(channel, game, commentary, embed)
            else:
                import user_data as _ud
                _ud.update_match_stats(game)
                cleanup_game(interaction.channel_id, game)
                result_embed = build_result_embed(game)
                await channel.send(content=commentary, embed=result_embed)
            return
        game.phase = "wicket_fallen"
        view = NextBatsmanView(game, channel.id)
        await channel.send(
            content=commentary + f"\n\n🪦 **Wicket!** {game.batting_user.mention} — select your next batsman:",
            embed=embed,
            view=view,
        )
        return

    if not is_extra and game.current_over_balls >= 6:
        over_num = game.current_legal_balls // 6
        game.end_over()

        if game.is_innings_over():
            if game.innings == 1:
                await _do_innings_break(channel, game, commentary, embed)
            else:
                cleanup_game(interaction.channel_id, game)
                result_embed = build_result_embed(game)
                await channel.send(content=commentary, embed=result_embed)
            return

        game.phase = "over_end"
        available = game.get_available_bowlers()
        view = NextBowlerView(game, channel.id, available)
        await channel.send(
            content=commentary + f"\n\n**🔄 End of over {over_num}!** {game.bowling_user.mention} — select your next bowler:",
            embed=embed,
            view=view,
        )
        return

    await channel.send(content=commentary, embed=embed)
    game.phase = "bowl_select"
    await _send_bowling_prompt(channel, game)


async def _do_innings_break(
    channel: discord.TextChannel, game: GameState, commentary: str, embed: discord.Embed
):
    game.start_second_innings()
    bat_team = game.get_batting_team()
    target = game.target()
    balls_in_match = game.overs * 6
    rrr_val = round((target / balls_in_match) * 6, 1) if balls_in_match > 0 else 0.0

    await channel.send(content=commentary, embed=embed)
    await channel.send(
        content=(
            f"**⏸ Innings Break!**\n"
            f"**{bat_team['name'].upper()} REQUIRE {target} RUNS OFF {balls_in_match} BALLS (RRR: {rrr_val})**"
        )
    )
    xi_embed = build_playing_xi_embed(bat_team)
    view = OpenerSelectView(game, channel.id)
    await channel.send(
        content=f"Choose your opening batters {game.batting_user.mention}",
        embed=xi_embed,
        view=view,
    )


# ---------------------------------------------------------------------------
# Build XI  (role-by-role selects + confirm)
# ---------------------------------------------------------------------------

class BuildXIView(discord.ui.View):
    """Interactive view for a user to build their Playing XI from their cards."""

    def __init__(self, user_id: int, cards: list[dict]):
        super().__init__(timeout=300)
        self.user_id = user_id
        self.cards = cards
        self.selected: dict[str, list[dict]] = {
            "Batter": [], "WK": [], "All-Rounder": [], "Bowler": []
        }

        roles = [
            ("Batter",      "Batters 🏏",        4, None),
            ("WK",          "Wicket-Keepers 🧤",  1, None),
            ("All-Rounder", "All-Rounders ⚡",    2, None),
            ("Bowler",      "Bowlers 🎯",         4, None),
        ]

        for row_idx, (role, placeholder, min_v, _) in enumerate(roles):
            pool = [p for p in cards if p["role"] == role]
            if not pool:
                continue
            max_v = min(len(pool), 5)
            options = [
                discord.SelectOption(
                    label=f"{p['name']} ({p['ovr']} OVR)",
                    value=p["name"],
                    description=f"{p['country']} | BAT:{p['bat']} | BOWL:{p['bowl']} | {p.get('card','🥈')}",
                )
                for p in pool
            ][:25]

            select = discord.ui.Select(
                placeholder=f"Pick {placeholder} (min {min_v})",
                min_values=min_v,
                max_values=max_v,
                options=options,
                row=row_idx,
            )
            select.callback = self._make_role_cb(role)
            self.add_item(select)

        confirm = discord.ui.Button(
            label="✅ Save XI",
            style=discord.ButtonStyle.green,
            row=4,
        )
        confirm.callback = self.confirm_xi
        self.add_item(confirm)

    def _make_role_cb(self, role: str):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("This isn't your XI builder!", ephemeral=True)
                return
            names = interaction.data["values"]
            self.selected[role] = [
                p for p in self.cards if p["name"] in names and p["role"] == role
            ]
            await interaction.response.defer()
        return callback

    async def confirm_xi(self, interaction: discord.Interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message("This isn't your XI builder!", ephemeral=True)
            return

        xi: list[dict] = []
        for role_players in self.selected.values():
            xi.extend(role_players)

        from players import validate_xi
        err = validate_xi(xi)
        if err:
            await interaction.response.send_message(
                f"❌ **Invalid XI:** {err}\n"
                f"Make sure to select from every role before saving.",
                ephemeral=True,
            )
            return

        import user_data as ud
        ud.save_xi(self.user_id, xi)

        from embeds import build_myxi_embed
        embed = build_myxi_embed(interaction.user, xi)
        await interaction.response.defer()
        await interaction.message.edit(view=None)
        await interaction.followup.send(
            content="✅ **Playing XI saved!** You're ready to play.",
            embed=embed,
        )


# ---------------------------------------------------------------------------
# Accept / Decline  (30-second timeout)
# ---------------------------------------------------------------------------

class AcceptDeclineView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=30)
        self.game = game
        self.channel_id = channel_id
        self.message: discord.Message | None = None
        self._resolved = False

    async def on_timeout(self):
        if self._resolved:
            return
        self._resolved = True
        cleanup_game(self.channel_id, self.game)
        if self.message:
            try:
                embed = build_timeout_embed(self.game)
                await self.message.edit(embed=embed, view=None)
            except Exception:
                pass

    @discord.ui.button(label="", emoji="✅", style=discord.ButtonStyle.green)
    async def accept(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.game.opponent.id:
            await interaction.response.send_message("This challenge isn't for you!", ephemeral=True)
            return
        self._resolved = True
        self.game.phase = "toss"

        t1 = self.game.teams[self.game.challenger.id]
        t2 = self.game.teams[self.game.opponent.id]
        found_embed = build_match_start_embed(self.game, t1, t2, found=True)

        await interaction.response.defer()
        try:
            banner = _banner_file()
            await self.message.edit(attachments=[banner], embed=found_embed, view=None)
        except Exception:
            await self.message.edit(embed=found_embed, view=None)

        info_embed = build_match_info_embed(self.game)
        await interaction.followup.send(embed=info_embed)

        view = TossView(self.game, self.channel_id)
        await interaction.followup.send(
            content=f"🪙 **Toss Time!** {self.game.challenger.mention} — call it:",
            view=view,
        )

    @discord.ui.button(label="Decline", emoji="❌", style=discord.ButtonStyle.red)
    async def decline(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.game.opponent.id:
            await interaction.response.send_message("This challenge isn't for you!", ephemeral=True)
            return
        self._resolved = True
        cleanup_game(self.channel_id, self.game)
        await interaction.response.defer()
        await self.message.edit(view=None)
        await interaction.followup.send(
            content=f"❌ **{self.game.opponent.display_name}** declined the match."
        )


# ---------------------------------------------------------------------------
# Toss
# ---------------------------------------------------------------------------

class TossView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

    @discord.ui.button(label="Head", style=discord.ButtonStyle.primary, emoji=TOSS_HEAD_EMOJI)
    async def head(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._do_toss(interaction, "Head")

    @discord.ui.button(label="Tail", style=discord.ButtonStyle.primary, emoji=TOSS_TAIL_EMOJI)
    async def tail(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._do_toss(interaction, "Tail")

    async def _do_toss(self, interaction: discord.Interaction, call: str):
        if interaction.user.id != self.game.challenger.id:
            await interaction.response.send_message("Wait for your turn to toss!", ephemeral=True)
            return
        result = random.choice(["Head", "Tail"])
        won = (call == result)
        winner = self.game.challenger if won else self.game.opponent
        self.game.toss_winner_id = winner.id
        self.game.phase = "bat_or_bowl"

        toss_icon = TOSS_HEAD_EMOJI if result == "Head" else TOSS_TAIL_EMOJI
        result_label = "Heads!" if result == "Head" else "Tails!"

        await interaction.response.defer()
        await interaction.message.edit(view=None)
        view = BatBowlView(self.game, self.channel_id)
        await interaction.followup.send(
            content=(
                f"{toss_icon} **{result_label}** — **{winner.display_name}** wins the toss!\n\n"
                f"**{self.game.challenger.display_name}** vs **{self.game.opponent.display_name}**\n\n"
                f"{winner.mention} won the toss, bat or bowl?"
            ),
            view=view,
        )


# ---------------------------------------------------------------------------
# Bat or Bowl
# ---------------------------------------------------------------------------

class BatBowlView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

    @discord.ui.button(label="Bat", emoji="🏏", style=discord.ButtonStyle.green)
    async def bat(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._choose(interaction, bat_first=True)

    @discord.ui.button(label="Bowl", emoji="🎯", style=discord.ButtonStyle.danger)
    async def bowl(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self._choose(interaction, bat_first=False)

    async def _choose(self, interaction: discord.Interaction, bat_first: bool):
        if interaction.user.id != self.game.toss_winner_id:
            await interaction.response.send_message("It's not your decision!", ephemeral=True)
            return
        winner_id = self.game.toss_winner_id
        loser_id = self.game.opponent.id if winner_id == self.game.challenger.id else self.game.challenger.id
        if bat_first:
            self.game.batting_user_id = winner_id
            self.game.bowling_user_id = loser_id
        else:
            self.game.bowling_user_id = winner_id
            self.game.batting_user_id = loser_id

        choice_txt = "bat" if bat_first else "bowl"
        bat_team = self.game.get_batting_team()

        await interaction.response.defer()
        await interaction.message.edit(view=None)
        await interaction.followup.send(
            content=f"**{interaction.user.display_name}** won the toss and opted to **{choice_txt}** first"
        )
        xi_embed = build_playing_xi_embed(bat_team)
        self.game.phase = "select_striker"
        view = OpenerSelectView(self.game, self.channel_id)
        await interaction.followup.send(
            content=f"Choose your opening batters {self.game.batting_user.mention}",
            embed=xi_embed,
            view=view,
        )


# ---------------------------------------------------------------------------
# Opener Selection
# ---------------------------------------------------------------------------

class OpenerSelectView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

        eligible = [
            p for p in game.get_batting_team()["players"]
            if p["name"] not in game.dismissed
        ]
        options = [
            discord.SelectOption(
                label=f"{p['name']} (BAT:{p['bat']})",
                value=p["name"],
                description=f"{p['country']} | OVR:{p['ovr']}",
            )
            for p in eligible
        ]
        select = discord.ui.Select(
            placeholder="Select two openers",
            min_values=2,
            max_values=2,
            options=options,
        )
        select.callback = self.on_select
        self.add_item(select)

    async def on_select(self, interaction: discord.Interaction):
        if interaction.user.id != self.game.batting_user_id:
            await interaction.response.send_message("Only the batting team selects!", ephemeral=True)
            return
        names = interaction.data["values"]
        players = [
            next(p for p in self.game.get_batting_team()["players"] if p["name"] == n)
            for n in names
        ]
        self.game._pending_openers = players

        await interaction.response.defer()
        await interaction.message.edit(view=None)
        await interaction.followup.send(
            content=f"✅ **{players[0]['name']}** & **{players[1]['name']}** selected — who takes strike?",
            view=StrikerDesignateView(self.game, self.channel_id, players),
        )


class StrikerDesignateView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int, players: list[dict]):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

        for p in players:
            btn = discord.ui.Button(
                label=f"🔴 {p['name']}",
                style=discord.ButtonStyle.primary,
                custom_id=f"striker_{p['name']}",
            )
            btn.callback = self._make_cb(p, players)
            self.add_item(btn)

    def _make_cb(self, striker: dict, players: list[dict]):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.game.batting_user_id:
                await interaction.response.send_message("Only the batting team selects!", ephemeral=True)
                return
            non_striker = next(p for p in players if p["name"] != striker["name"])
            self.game.striker = striker
            self.game.non_striker = non_striker
            self.game.init_batsman_stats(striker)
            self.game.init_batsman_stats(non_striker)
            self.game.phase = "select_bowler"

            channel = interaction.channel
            await interaction.response.defer()
            await interaction.message.edit(view=None)
            await interaction.followup.send(
                content=(
                    f"**{striker['name']}** ({striker['ovr']}) and "
                    f"**{non_striker['name']}** ({non_striker['ovr']}) are opening the batting"
                )
            )
            # Stat cards for both openers
            await _send_bat_card(channel, striker, self.game.batting_user_id)
            await _send_bat_card(channel, non_striker, self.game.batting_user_id)
            bowl_team = self.game.get_bowling_team()
            xi_embed = build_playing_xi_embed(bowl_team)
            view = BowlerSelectView(self.game, self.channel_id, self.game.get_available_bowlers())
            await interaction.followup.send(
                content=f"{self.game.bowling_user.mention} — select your **Opening Bowler**:",
                embed=xi_embed,
                view=view,
            )
        return callback


# ---------------------------------------------------------------------------
# Bowler Selection
# ---------------------------------------------------------------------------

class BowlerSelectView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int, available: list[dict]):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

        options = [
            discord.SelectOption(
                label=f"{p['name']} (BOWL:{p['bowl']})",
                value=p["name"],
                description=f"{p['country']} | OVR:{p['ovr']} | {p['bowling_type']}",
            )
            for p in available
        ] or [discord.SelectOption(label="No eligible bowlers", value="none")]

        select = discord.ui.Select(placeholder="Select Bowler…", options=options)
        select.callback = self.on_select
        self.add_item(select)

    async def on_select(self, interaction: discord.Interaction):
        if interaction.user.id != self.game.bowling_user_id:
            await interaction.response.send_message("Only the bowling team selects!", ephemeral=True)
            return
        chosen_name = interaction.data["values"][0]
        if chosen_name == "none":
            await interaction.response.send_message("No eligible bowlers!", ephemeral=True)
            return
        player = next(p for p in self.game.get_bowling_team()["players"] if p["name"] == chosen_name)
        self.game.current_bowler = player
        self.game.init_bowler_stats(player)
        self.game.phase = "bowl_select"

        await interaction.response.defer()
        await interaction.message.edit(view=None)
        await interaction.followup.send(
            content=f"**{player['name']}** ({player['ovr']}) comes into the attack"
        )
        await _send_bowl_card(interaction.channel, player, self.game.bowling_user_id)
        embed = build_scoreboard_embed(self.game)
        view = BowlingView(self.game, self.channel_id)
        await interaction.followup.send(
            content=f"Click to choose delivery type {self.game.bowling_user.mention}",
            embed=embed,
            view=view,
        )


# ---------------------------------------------------------------------------
# Fast Bowling — two-step selection (type → variation)
# ---------------------------------------------------------------------------

_FAST_TYPE     = ["Outswing", "Inswing", "Fast", "Slow"]
_FAST_VAR      = ["Yorker", "Bouncer", "Cutter", "Good"]
_FAST_TYPE_STY = {
    "Outswing": discord.ButtonStyle.primary,
    "Inswing":  discord.ButtonStyle.secondary,
    "Fast":     discord.ButtonStyle.danger,
    "Slow":     discord.ButtonStyle.success,
}
_FAST_VAR_STY  = {
    "Yorker":  discord.ButtonStyle.danger,
    "Bouncer": discord.ButtonStyle.danger,
    "Cutter":  discord.ButtonStyle.success,
    "Good":    discord.ButtonStyle.primary,
}
_CUTTER_LOGIC  = {"Cutter": "Slow"}


class FastBowlingView(discord.ui.View):
    """Step 1: bowler picks delivery type (row 0). Variation row is disabled."""

    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id
        for label in _FAST_TYPE:
            btn = discord.ui.Button(
                label=label, style=_FAST_TYPE_STY[label], row=0,
                custom_id=f"ftype_{label}",
            )
            btn.callback = self._make_cb(label)
            self.add_item(btn)
        for label in _FAST_VAR:
            self.add_item(discord.ui.Button(
                label=label, style=_FAST_VAR_STY[label], row=1,
                disabled=True, custom_id=f"fvar_dis_{label}",
            ))

    def _make_cb(self, style: str):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.game.bowling_user_id:
                await interaction.response.send_message("It's not your turn to bowl!", ephemeral=True)
                return
            self.game.pending_delivery_style = style
            step2 = FastBowlingStep2View(self.game, self.channel_id, style)
            await interaction.response.edit_message(
                content=f"**{style}** — now pick your line {self.game.bowling_user.mention}:",
                view=step2,
            )
        return callback


class FastBowlingStep2View(discord.ui.View):
    """Step 2: bowler picks variation (row 1). Type row is locked."""

    def __init__(self, game: GameState, channel_id: int, chosen_type: str):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id
        self.chosen_type = chosen_type
        for label in _FAST_TYPE:
            sty = discord.ButtonStyle.success if label == chosen_type else discord.ButtonStyle.secondary
            self.add_item(discord.ui.Button(
                label=label, style=sty, row=0, disabled=True,
                custom_id=f"ftype_lock_{label}",
            ))
        for label in _FAST_VAR:
            btn = discord.ui.Button(
                label=label, style=_FAST_VAR_STY[label], row=1,
                custom_id=f"fvar2_{label}",
            )
            btn.callback = self._make_cb(label)
            self.add_item(btn)

    def _make_cb(self, variation: str):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.game.bowling_user_id:
                await interaction.response.send_message("It's not your turn to bowl!", ephemeral=True)
                return
            logic_delivery = _CUTTER_LOGIC.get(variation, variation)
            self.game.pending_delivery = logic_delivery
            style_label = self.game.pending_delivery_style or ""
            ball_desc = BALL_DESCRIPTIONS.get(logic_delivery, variation.lower())
            full_desc = f"{style_label.lower()} {ball_desc}".strip()
            await interaction.response.defer()
            await interaction.message.edit(view=None)
            view = BattingView(self.game, self.channel_id)
            await interaction.followup.send(
                content=f"A {full_desc} is coming {self.game.batting_user.mention}",
                view=view,
            )
        return callback


# ---------------------------------------------------------------------------
# Bowling Buttons  (spin bowlers)
# ---------------------------------------------------------------------------

_DELIVERY_STYLE = {
    "Inswing":     (discord.ButtonStyle.secondary, 0),
    "Outswing":    (discord.ButtonStyle.primary,   0),
    "Slow":        (discord.ButtonStyle.success,   0),
    "Fast":        (discord.ButtonStyle.danger,    0),
    "Bouncer":     (discord.ButtonStyle.danger,    1),
    "Good":        (discord.ButtonStyle.success,   1),
    "Full":        (discord.ButtonStyle.primary,   1),
    "Yorker":      (discord.ButtonStyle.secondary, 1),
    "Off Break":   (discord.ButtonStyle.primary,   0),
    "Doosra":      (discord.ButtonStyle.secondary, 0),
    "Carrom Ball": (discord.ButtonStyle.success,   0),
    "Arm Ball":    (discord.ButtonStyle.danger,    0),
    "Top Spin":    (discord.ButtonStyle.secondary, 1),
    "Drift Ball":  (discord.ButtonStyle.primary,   0),
    "Leg Break":   (discord.ButtonStyle.secondary, 0),
    "Googly":      (discord.ButtonStyle.danger,    0),
    "Flipper":     (discord.ButtonStyle.success,   0),
    "Top Spinner": (discord.ButtonStyle.primary,   1),
    "Slider":      (discord.ButtonStyle.secondary, 1),
}


class BowlingView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

        bowling_type = game.current_bowler["bowling_type"] if game.current_bowler else "Fast"
        deliveries = BOWLING_DELIVERIES.get(bowling_type, BOWLING_DELIVERIES["Fast"])

        for delivery in deliveries:
            style, row = _DELIVERY_STYLE.get(delivery, (discord.ButtonStyle.secondary, 0))
            btn = discord.ui.Button(
                label=delivery,
                style=style,
                row=row,
                custom_id=f"bowl_{delivery.replace(' ', '_')}",
            )
            btn.callback = self._make_cb(delivery)
            self.add_item(btn)

    def _make_cb(self, delivery: str):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.game.bowling_user_id:
                await interaction.response.send_message("It's not your turn to bowl!", ephemeral=True)
                return
            self.game.pending_delivery = delivery
            self.game.phase = "bat_select"

            ball_desc = BALL_DESCRIPTIONS.get(delivery, delivery.lower())
            await interaction.response.defer()
            await interaction.message.edit(view=None)
            view = BattingView(self.game, self.channel_id)
            await interaction.followup.send(
                content=f"A {ball_desc} is coming {self.game.batting_user.mention}",
                view=view,
            )
        return callback


# ---------------------------------------------------------------------------
# Batting Buttons
# ---------------------------------------------------------------------------

_SHOT_STYLE = {
    "Drive":  discord.ButtonStyle.success,
    "Loft":   discord.ButtonStyle.danger,
    "Defend": discord.ButtonStyle.secondary,
    "Sweep":  discord.ButtonStyle.primary,
    "Cut":    discord.ButtonStyle.primary,
    "Leave":  discord.ButtonStyle.secondary,
    "Pull":   discord.ButtonStyle.danger,
    "Scoop":  discord.ButtonStyle.success,
}

_SHOT_ROW = {
    "Drive": 0, "Loft": 0, "Defend": 0,
    "Sweep": 1, "Cut": 1, "Leave": 1, "Pull": 1,
    "Scoop": 2,
}


class BattingView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

        for shot in BATTING_SHOTS:
            style = _SHOT_STYLE.get(shot, discord.ButtonStyle.secondary)
            row = _SHOT_ROW.get(shot, 0)
            btn = discord.ui.Button(
                label=shot,
                style=style,
                row=row,
                custom_id=f"shot_{shot.replace(' ', '_').replace('-', '_')}",
            )
            btn.callback = self._make_cb(shot)
            self.add_item(btn)

    def _make_cb(self, shot: str):
        async def callback(interaction: discord.Interaction):
            if interaction.user.id != self.game.batting_user_id:
                await interaction.response.send_message("It's not your turn to bat!", ephemeral=True)
                return
            await _process_delivery(interaction, self.game, shot)
        return callback


# ---------------------------------------------------------------------------
# Next Batsman after Wicket
# ---------------------------------------------------------------------------

class NextBatsmanView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

        available = game.get_available_batsmen()
        options = [
            discord.SelectOption(
                label=f"{p['name']} (BAT:{p['bat']})",
                value=p["name"],
                description=f"{p['country']} | OVR:{p['ovr']}",
            )
            for p in available
        ]
        select = discord.ui.Select(placeholder="Choose next batsman…", options=options)
        select.callback = self.on_select
        self.add_item(select)

    async def on_select(self, interaction: discord.Interaction):
        if interaction.user.id != self.game.batting_user_id:
            await interaction.response.send_message("Only the batting team selects!", ephemeral=True)
            return
        chosen_name = interaction.data["values"][0]
        player = next(
            p for p in self.game.get_batting_team()["players"]
            if p["name"] == chosen_name
        )
        self.game.striker = player
        self.game.init_batsman_stats(player)
        self.game.phase = "bowl_select"

        await interaction.response.defer()
        await interaction.message.edit(view=None)
        await interaction.followup.send(content=f"🏏 **{player['name']}** comes in to bat")
        await _send_bat_card(interaction.channel, player, self.game.batting_user_id)
        embed = build_scoreboard_embed(self.game)
        view = BowlingView(self.game, self.channel_id)
        await interaction.followup.send(
            content=f"Click to choose delivery type {self.game.bowling_user.mention}",
            embed=embed,
            view=view,
        )


# ---------------------------------------------------------------------------
# Next Bowler after Over
# ---------------------------------------------------------------------------

class NextBowlerView(discord.ui.View):
    def __init__(self, game: GameState, channel_id: int, available: list[dict]):
        super().__init__(timeout=120)
        self.game = game
        self.channel_id = channel_id

        options = [
            discord.SelectOption(
                label=f"{p['name']} (BOWL:{p['bowl']})",
                value=p["name"],
                description=f"{p['country']} | OVR:{p['ovr']} | {p['bowling_type']}",
            )
            for p in available
        ] or [discord.SelectOption(label="No eligible bowlers", value="none")]

        select = discord.ui.Select(placeholder="Select next bowler…", options=options)
        select.callback = self.on_select
        self.add_item(select)

    async def on_select(self, interaction: discord.Interaction):
        if interaction.user.id != self.game.bowling_user_id:
            await interaction.response.send_message("Only the bowling team selects!", ephemeral=True)
            return
        chosen_name = interaction.data["values"][0]
        if chosen_name == "none":
            await interaction.response.send_message("No eligible bowlers!", ephemeral=True)
            return
        player = next(
            p for p in self.game.get_bowling_team()["players"]
            if p["name"] == chosen_name
        )
        self.game.current_bowler = player
        self.game.init_bowler_stats(player)
        self.game.phase = "bowl_select"

        await interaction.response.defer()
        await interaction.message.edit(view=None)
        await interaction.followup.send(
            content=f"**{player['name']}** ({player['ovr']}) will bowl the next over"
        )
        await _send_bowl_card(interaction.channel, player, self.game.bowling_user_id)
        embed = build_scoreboard_embed(self.game)
        view = BowlingView(self.game, self.channel_id)
        await interaction.followup.send(
            content=f"Click to choose delivery type {self.game.bowling_user.mention}",
            embed=embed,
            view=view,
        )
