
import os
import sys
import random
import discord
from discord.ext import commands
from discord import app_commands

sys.path.insert(0, os.path.dirname(__file__))

from game import GameState
from views import active_games, user_active_games, AcceptDeclineView, cleanup_game, _banner_file, BuildXIView
from embeds import build_playing_xi_embed, build_match_start_embed, build_cards_embed, build_myxi_embed
from data import VENUES, UMPIRES
from players import get_debut_pack, validate_xi, build_team_dict
from emoji_sync import sync_emojis
import user_data as ud

_BOT_DIR = os.path.dirname(__file__)

TOKEN = os.environ.get("DISCORD_TOKEN", "")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="$", intents=intents)


@bot.event
async def on_ready():
    print(f"[CricketBot] Logged in as {bot.user} ({bot.user.id})")
    print(f"[CricketBot] Ready!")
    await sync_emojis(bot)
    try:
        synced = await bot.tree.sync()
        print(f"[CricketBot] Synced {len(synced)} slash command(s)")
    except Exception as e:
        print(f"[CricketBot] Slash sync failed: {e}")


# ──────────────────────────────────────────────────────────────────────────────
# !cs group
# ──────────────────────────────────────────────────────────────────────────────

@bot.group(name="cs", invoke_without_command=True)
async def cs(ctx: commands.Context):
    await ctx.send(
        "**Cricket Star Commands**\n"
        "`!cs debut` — get your starter pack (once only)\n"
        "`!myxi` — view your cards and current XI\n"
        "`!addxi` — build your Playing XI from your cards\n"
        "`!cs start @user <overs>` — challenge someone to a match\n"
        "`!cs cancel` — cancel the active match\n"
        "`!cs score` — show current scoreboard\n"
        "`!cs xi` — show your XI during a match"
    )


@cs.command(name="debut")
async def cs_debut(ctx: commands.Context):
    """One-time starter pack: 4 bat, 1 WK, 2 AR, 3 bowl."""
    if ud.has_debuted(ctx.author.id):
        await ctx.send(
            f"❌ **{ctx.author.display_name}**, you've already received your debut pack!\n"
            f"Use `!myxi` to view your cards or `!addxi` to set up your XI."
        )
        return

    cards = get_debut_pack()
    ud.save_debut(ctx.author.id, cards)

    embed = build_cards_embed(ctx.author, cards)
    embed.title = f"🎉 Welcome to Cricket Star, {ctx.author.display_name}!"
    embed.description = (
        "Here's your **debut pack** — 11 cards to build your Playing XI!\n\n"
        "Use `!addxi` to select your XI from these cards before challenging anyone."
    )
    await ctx.send(embed=embed)


# ──────────────────────────────────────────────────────────────────────────────
# !myxi  (top-level command)
# ──────────────────────────────────────────────────────────────────────────────

@bot.command(name="myxi")
async def myxi(ctx: commands.Context):
    """Show all your cards and your current XI."""
    cards = ud.get_cards(ctx.author.id)
    xi = ud.get_xi(ctx.author.id)

    if not cards:
        await ctx.send(
            f"❌ **{ctx.author.display_name}**, you have no cards yet!\n"
            f"Use `!cs debut` to get your free starter pack."
        )
        return

    cards_embed = build_cards_embed(ctx.author, cards)
    xi_embed = build_myxi_embed(ctx.author, xi)

    await ctx.send(embed=cards_embed)
    await ctx.send(embed=xi_embed)


# ──────────────────────────────────────────────────────────────────────────────
# !addxi  (top-level command)
# ──────────────────────────────────────────────────────────────────────────────

@bot.command(name="addxi")
async def addxi(ctx: commands.Context):
    """Build your Playing XI from your cards."""
    cards = ud.get_cards(ctx.author.id)

    if not cards:
        await ctx.send(
            f"❌ **{ctx.author.display_name}**, you have no cards yet!\n"
            f"Use `!cs debut` to get your free starter pack first."
        )
        return

    # Check we have enough of each role to form a valid XI
    from players import count_by_role
    counts = count_by_role(cards)
    missing = []
    if counts["Batter"] < 4:
        missing.append(f"batsmen (have {counts['Batter']}, need 4)")
    if counts["WK"] < 1:
        missing.append("a wicket-keeper")
    if counts["All-Rounder"] < 2:
        missing.append(f"all-rounders (have {counts['All-Rounder']}, need 2)")
    if counts["Bowler"] < 4:
        missing.append(f"bowlers (have {counts['Bowler']}, need 4)")
    if missing:
        await ctx.send(
            f"❌ **Not enough cards to build an XI.** You are missing: {', '.join(missing)}."
        )
        return

    view = BuildXIView(ctx.author.id, cards)

    await ctx.send(
        content=(
            f"**📋 Build your Playing XI, {ctx.author.display_name}!**\n"
            f"Select from each role dropdown, then hit **✅ Save XI**.\n"
            f"Required: **4 Batsmen · 1 WK · 2 All-Rounders · 4 Bowlers** = 11 players"
        ),
        view=view,
    )


# ──────────────────────────────────────────────────────────────────────────────
# !cs start
# ──────────────────────────────────────────────────────────────────────────────

@cs.command(name="start")
async def cs_start(ctx: commands.Context, opponent: discord.Member, overs: int = 20):
    if ctx.channel.id in active_games:
        await ctx.send("A match is already in progress in this channel!")
        return

    if opponent.bot:
        await ctx.send("You can't challenge a bot!")
        return

    if opponent.id == ctx.author.id:
        await ctx.send("You can't challenge yourself!")
        return

    if overs < 1 or overs > 50:
        await ctx.send("Overs must be between 1 and 50.")
        return

    if ctx.author.id in user_active_games:
        other_ch = user_active_games[ctx.author.id]
        await ctx.send(
            f"You already have an active match! "
            f"Finish or cancel it first (`!cs cancel` in <#{other_ch}>)."
        )
        return

    if opponent.id in user_active_games:
        other_ch = user_active_games[opponent.id]
        await ctx.send(
            f"**{opponent.display_name}** is already in an active match in <#{other_ch}>."
        )
        return

    # ── Verify both players have a valid XI ──────────────────────────────
    ch_xi = ud.get_xi(ctx.author.id)
    op_xi = ud.get_xi(opponent.id)

    ch_err = validate_xi(ch_xi) if ch_xi else "No XI set"
    op_err = validate_xi(op_xi) if op_xi else "No XI set"

    if ch_err:
        await ctx.send(
            f"❌ **{ctx.author.display_name}**, your XI is not ready: *{ch_err}*\n"
            f"Use `!addxi` to build your Playing XI first."
        )
        return

    if op_err:
        await ctx.send(
            f"❌ **{opponent.display_name}** doesn't have a valid XI yet (*{op_err}*).\n"
            f"They need to use `!addxi` before they can play."
        )
        return

    # ── Build team dicts from personal XIs ──────────────────────────────
    t1 = build_team_dict(ctx.author.display_name, ch_xi)
    t2 = build_team_dict(opponent.display_name, op_xi)

    game = GameState(ctx.author, opponent, overs)
    game.teams[ctx.author.id] = t1
    game.teams[opponent.id] = t2
    game.venue = random.choice(VENUES)
    game.umpire = random.choice(UMPIRES)

    active_games[ctx.channel.id] = game
    user_active_games[ctx.author.id] = ctx.channel.id
    user_active_games[opponent.id] = ctx.channel.id

    match_embed = build_match_start_embed(game, t1, t2, found=False)
    view = AcceptDeclineView(game, ctx.channel.id)
    banner = _banner_file()
    msg = await ctx.send(
        content="⚠️ Statpadding with alt accounts or leaving games = ban",
        embed=match_embed,
        file=banner,
        view=view,
    )
    view.message = msg


# ──────────────────────────────────────────────────────────────────────────────
# !cs cancel / score / xi
# ──────────────────────────────────────────────────────────────────────────────

@cs.command(name="cancel")
async def cs_cancel(ctx: commands.Context):
    if ctx.channel.id not in active_games:
        await ctx.send("No active match in this channel.")
        return
    game = active_games[ctx.channel.id]
    if ctx.author.id not in (game.challenger.id, game.opponent.id):
        await ctx.send("Only match participants can cancel.")
        return
    cleanup_game(ctx.channel.id, game)
    await ctx.send(f"🚫 Match cancelled by **{ctx.author.display_name}**.")


@cs.command(name="score")
async def cs_score(ctx: commands.Context):
    if ctx.channel.id not in active_games:
        await ctx.send("No active match in this channel.")
        return
    from embeds import build_scoreboard_embed
    game = active_games[ctx.channel.id]
    embed = build_scoreboard_embed(game)
    await ctx.send(embed=embed)


@cs.command(name="xi")
async def cs_xi(ctx: commands.Context):
    if ctx.channel.id not in active_games:
        await ctx.send("No active match in this channel.")
        return
    game = active_games[ctx.channel.id]
    if ctx.author.id not in (game.challenger.id, game.opponent.id):
        await ctx.send("Only match participants can view XIs.")
        return
    team = game.teams.get(ctx.author.id)
    if team:
        embed = build_playing_xi_embed(team)
        await ctx.send(embed=embed)


# ──────────────────────────────────────────────────────────────────────────────
# Slash commands
# ──────────────────────────────────────────────────────────────────────────────

cs_group = app_commands.Group(name="cs", description="Cricket Star commands")


@cs_group.command(name="play", description="Challenge someone to a cricket match")
@app_commands.describe(opponent="Who to challenge", overs="Number of overs (1–50, default 20)")
async def slash_play(interaction: discord.Interaction, opponent: discord.Member, overs: int = 20):
    ctx_channel = interaction.channel
    author = interaction.user

    if ctx_channel.id in active_games:
        await interaction.response.send_message("A match is already in progress here!", ephemeral=True)
        return
    if opponent.bot:
        await interaction.response.send_message("You can't challenge a bot!", ephemeral=True)
        return
    if opponent.id == author.id:
        await interaction.response.send_message("You can't challenge yourself!", ephemeral=True)
        return
    if overs < 1 or overs > 50:
        await interaction.response.send_message("Overs must be between 1 and 50.", ephemeral=True)
        return
    if author.id in user_active_games:
        ch = user_active_games[author.id]
        await interaction.response.send_message(f"You already have an active match in <#{ch}>.", ephemeral=True)
        return
    if opponent.id in user_active_games:
        ch = user_active_games[opponent.id]
        await interaction.response.send_message(f"**{opponent.display_name}** is already in a match in <#{ch}>.", ephemeral=True)
        return

    ch_xi = ud.get_xi(author.id)
    op_xi = ud.get_xi(opponent.id)
    ch_err = validate_xi(ch_xi) if ch_xi else "No XI set"
    op_err = validate_xi(op_xi) if op_xi else "No XI set"

    if ch_err:
        await interaction.response.send_message(
            f"❌ **{author.display_name}**, your XI isn't ready: *{ch_err}*\nUse `/addxi` to build it.", ephemeral=True)
        return
    if op_err:
        await interaction.response.send_message(
            f"❌ **{opponent.display_name}** doesn't have a valid XI yet (*{op_err}*).", ephemeral=True)
        return

    t1 = build_team_dict(author.display_name, ch_xi)
    t2 = build_team_dict(opponent.display_name, op_xi)
    game = GameState(author, opponent, overs)
    game.teams[author.id] = t1
    game.teams[opponent.id] = t2
    game.venue = random.choice(VENUES)
    game.umpire = random.choice(UMPIRES)

    active_games[ctx_channel.id] = game
    user_active_games[author.id] = ctx_channel.id
    user_active_games[opponent.id] = ctx_channel.id

    match_embed = build_match_start_embed(game, t1, t2, found=False)
    view = AcceptDeclineView(game, ctx_channel.id)
    banner = _banner_file()
    await interaction.response.send_message(
        content="⚠️ Statpadding with alt accounts or leaving games = ban",
        embed=match_embed,
        file=banner,
        view=view,
    )
    msg = await interaction.original_response()
    view.message = msg


@cs_group.command(name="cancel", description="Cancel the active match in this channel")
async def slash_cancel(interaction: discord.Interaction):
    if interaction.channel.id not in active_games:
        await interaction.response.send_message("No active match here.", ephemeral=True)
        return
    game = active_games[interaction.channel.id]
    if interaction.user.id not in (game.challenger.id, game.opponent.id):
        await interaction.response.send_message("Only match participants can cancel.", ephemeral=True)
        return
    cleanup_game(interaction.channel.id, game)
    await interaction.response.send_message(f"🚫 Match cancelled by **{interaction.user.display_name}**.")


@cs_group.command(name="score", description="Show the current scoreboard")
async def slash_score(interaction: discord.Interaction):
    if interaction.channel.id not in active_games:
        await interaction.response.send_message("No active match here.", ephemeral=True)
        return
    from embeds import build_scoreboard_embed
    game = active_games[interaction.channel.id]
    embed = build_scoreboard_embed(game)
    await interaction.response.send_message(embed=embed)


@cs_group.command(name="xi", description="Show your Playing XI during a match")
async def slash_xi(interaction: discord.Interaction):
    if interaction.channel.id not in active_games:
        await interaction.response.send_message("No active match here.", ephemeral=True)
        return
    game = active_games[interaction.channel.id]
    if interaction.user.id not in (game.challenger.id, game.opponent.id):
        await interaction.response.send_message("Only match participants can view XIs.", ephemeral=True)
        return
    team = game.teams.get(interaction.user.id)
    if team:
        embed = build_playing_xi_embed(team)
        await interaction.response.send_message(embed=embed)


@bot.tree.command(name="debut", description="Get your free starter pack (one-time)")
async def slash_debut(interaction: discord.Interaction):
    if ud.has_debuted(interaction.user.id):
        await interaction.response.send_message(
            f"❌ You've already received your debut pack! Use `/myxi` or `/addxi`.", ephemeral=True)
        return
    cards = get_debut_pack()
    ud.save_debut(interaction.user.id, cards)
    embed = build_cards_embed(interaction.user, cards)
    embed.title = f"🎉 Welcome to Cricket Star, {interaction.user.display_name}!"
    embed.description = "Here's your **debut pack** — 11 cards to build your Playing XI!\n\nUse `/addxi` to select your XI."
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="myxi", description="View your cards and current Playing XI")
async def slash_myxi(interaction: discord.Interaction):
    cards = ud.get_cards(interaction.user.id)
    xi = ud.get_xi(interaction.user.id)
    if not cards:
        await interaction.response.send_message(
            f"❌ You have no cards yet! Use `/debut` to get your free starter pack.", ephemeral=True)
        return
    cards_embed = build_cards_embed(interaction.user, cards)
    xi_embed = build_myxi_embed(interaction.user, xi)
    await interaction.response.send_message(embed=cards_embed)
    await interaction.followup.send(embed=xi_embed)


@bot.tree.command(name="addxi", description="Build your Playing XI from your cards")
async def slash_addxi(interaction: discord.Interaction):
    cards = ud.get_cards(interaction.user.id)
    if not cards:
        await interaction.response.send_message(
            f"❌ You have no cards yet! Use `/debut` first.", ephemeral=True)
        return
    from players import count_by_role
    counts = count_by_role(cards)
    missing = []
    if counts["Batter"] < 4:       missing.append(f"batsmen (have {counts['Batter']}, need 4)")
    if counts["WK"] < 1:           missing.append("a wicket-keeper")
    if counts["All-Rounder"] < 2:  missing.append(f"all-rounders (have {counts['All-Rounder']}, need 2)")
    if counts["Bowler"] < 4:       missing.append(f"bowlers (have {counts['Bowler']}, need 4)")
    if missing:
        await interaction.response.send_message(
            f"❌ Not enough cards: missing {', '.join(missing)}.", ephemeral=True)
        return
    view = BuildXIView(interaction.user.id, cards)
    await interaction.response.send_message(
        content=(
            f"**📋 Build your Playing XI, {interaction.user.display_name}!**\n"
            f"Select from each role dropdown, then hit **✅ Save XI**.\n"
            f"Required: **4 Batsmen · 1 WK · 2 All-Rounders · 4 Bowlers** = 11 players"
        ),
        view=view,
    )


bot.tree.add_command(cs_group)


# ──────────────────────────────────────────────────────────────────────────────
# Error handler
# ──────────────────────────────────────────────────────────────────────────────

@bot.event
async def on_command_error(ctx: commands.Context, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Missing argument. Usage: `$cs start @user <overs>`")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Invalid arguments. Usage: `$cs start @user <overs>`")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        print(f"[ERROR] {error}")
        raise error


if __name__ == "__main__":
    if not TOKEN:
        print("[ERROR] DISCORD_TOKEN not set.")
        sys.exit(1)
    bot.run(TOKEN)
