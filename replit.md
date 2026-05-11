# Discord Cricket Game Bot

A Discord bot that runs a full ball-by-ball cricket match between two players in any Discord channel.

## Run & Operate

- `python discord-bot/main.py` — run the Discord bot (managed via "Discord Cricket Bot" workflow)
- Required env: `DISCORD_TOKEN` — Discord bot token (stored in Replit Secrets)

## Stack

- Python 3.11
- discord.py 2.7+
- aiohttp (for emoji sync from Discord CDN)

## Where things live

- `discord-bot/main.py` — bot entry point, slash/prefix commands (`!cs`)
- `discord-bot/game.py` — `GameState` class tracking all match state
- `discord-bot/logic.py` — delivery vs shot matchup matrix and outcome calculation
- `discord-bot/data.py` — team rosters, player stats, emoji constants
- `discord-bot/views.py` — all Discord UI views (buttons, dropdowns) and game flow
- `discord-bot/embeds.py` — scoreboard, playing XI, and result embeds
- `discord-bot/commentary.py` — ball-by-ball commentary text builder
- `discord-bot/emoji_sync.py` — syncs custom emojis to Application Emojis on startup

## How to Play

In any Discord channel the bot has access to:

```
!cs start @opponent <overs>   — challenge someone (1–50 overs, default 20)
!cs cancel                    — cancel the active match
!cs score                     — show current scoreboard
!cs xi                        — show your playing XI
```

Match flow: Challenge → Accept → Toss → Bat/Bowl → Select Openers → Select Bowler → Ball-by-ball play

## Architecture decisions

- All match state lives in `GameState` per channel, stored in `active_games` dict (in-memory)
- Delivery × Shot matchup matrix in `logic.py` drives outcome probability (bat/wicket weights)
- Custom animated emojis (4s, 6s, wickets, timeline) are synced as Application Emojis on startup so they work in any server
- Token is read from `DISCORD_TOKEN` environment variable (Replit Secret)

## User preferences

- Bot token stored as `DISCORD_TOKEN` secret

## Gotchas

- `active_games` is in-memory only — games reset if the bot restarts
- Bowler quota: max overs = `total_overs // 5` per bowler
- The same bowler cannot bowl consecutive overs
