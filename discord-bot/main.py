
import os
import sys
import random
import discord
from discord.ext import commands

sys.path.insert(0, os.path.dirname(__file__))

from game import GameState
from views import active_games, user_active_games, AcceptDeclineView, cleanup_game
from embeds import build_playing_xi_embed, build_match_start_embed
from data import SAMPLE_TEAMS, VENUES, UMPIRES
from emoji_sync import sync_emojis

TOKEN = os.environ.get("DISCORD_TOKEN", "")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


def assign_teams(challenger: discord.Member, opponent: discord.Member):
    team_names = list(SAMPLE_TEAMS.keys())
    random.shuffle(team_names)
    t1 = SAMPLE_TEAMS[team_names[0]]
    t2 = SAMPLE_TEAMS[team_names[1]]
    return t1, t2


@bot.event
async def on_ready():
    print(f"[CricketBot] Logged in as {bot.user} ({bot.user.id})")
    print(f"[CricketBot] Ready! Use !cs start @user <overs>")
    await sync_emojis(bot)


@bot.group(name="cs", invoke_without_command=True)
async def cs(ctx: commands.Context):
    await ctx.send("Usage: `!cs start @user <overs>`")


@cs.command(name="start")
async def cs_start(ctx: commands.Context, opponent: discord.Member, overs: int = 20):
    # One active game per channel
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

    # One active game per user across the entire bot
    if ctx.author.id in user_active_games:
        other_channel_id = user_active_games[ctx.author.id]
        await ctx.send(
            f"You already have an active match going! "
            f"Finish or cancel it first (`!cs cancel` in <#{other_channel_id}>)."
        )
        return

    if opponent.id in user_active_games:
        other_channel_id = user_active_games[opponent.id]
        await ctx.send(
            f"**{opponent.display_name}** is already in an active match in <#{other_channel_id}>."
        )
        return

    game = GameState(ctx.author, opponent, overs)

    t1, t2 = assign_teams(ctx.author, opponent)
    game.teams[ctx.author.id] = t1
    game.teams[opponent.id] = t2

    # Assign random venue and umpire
    game.venue = random.choice(VENUES)
    game.umpire = random.choice(UMPIRES)

    # Register game in both dicts
    active_games[ctx.channel.id] = game
    user_active_games[ctx.author.id] = ctx.channel.id
    user_active_games[opponent.id] = ctx.channel.id

    embed1 = build_playing_xi_embed(t1)
    embed2 = build_playing_xi_embed(t2)
    match_embed = build_match_start_embed(game, t1, t2)

    view = AcceptDeclineView(game, ctx.channel.id)
    msg = await ctx.send(
        content=f"{opponent.mention} — accept or decline?",
        embeds=[match_embed, embed1, embed2],
        view=view,
    )
    game.game_message = msg
    view.message = msg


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


@bot.event
async def on_command_error(ctx: commands.Context, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Missing argument. Usage: `!cs start @user <overs>`")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Invalid arguments. Usage: `!cs start @user <overs>`")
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
