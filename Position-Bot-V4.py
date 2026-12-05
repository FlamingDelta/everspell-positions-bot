import threading, os
from http.server import HTTPServer, BaseHTTPRequestHandler

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Bot is online!")
    def log_message(self, *a): pass

def keep_alive():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), H).serve_forever()

threading.Thread(target=keep_alive, daemon=True).start()
# Everspell RP - /position bot v4 - NO REACTIONS, text board only
import os
import discord
from discord import app_commands
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN", "PASTE_YOUR_TOKEN_HERE")
POSITIONS_CHANNEL_ID = 1578815459615178826
GUILD_ID = 1576720204367528018

POSITIONS = {
    "Dark Arts Professor": "🖤",
    "History of Magic Professor": "📜",
    "Charms Professor": "✨",
    "Herbology Professor": "🌿",
    "Potions Professor": "🧪",
    "Flying Professor": "🧹",
    "Divination Professor": "🔮",
    "Transfiguration Professor": "🐱",
    "Astronomy Professor": "🌌",
    "Magical Theory Professor": "📖",
}
states = {role: True for role in POSITIONS}
positions_message = None

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

def build_text():
    lines = ["React to claim a professor position!", ""]
    for role, emoji in POSITIONS.items():
        circle = "🟢" if states.get(role, True) else "🔴"
        lines.append(f"{emoji} = {role} {circle}")
    lines += ["", "🟢 = Open", "🔴 = Closed"]
    return "\n".join(lines)

@bot.event
async def on_ready():
    global positions_message
    print(f"Logged in as {bot.user}")
    guild = discord.Object(id=GUILD_ID)
    bot.tree.copy_global_to(guild=guild)
    await bot.tree.sync(guild=guild)
    print("Synced commands to guild")
    try:
        channel = bot.get_channel(POSITIONS_CHANNEL_ID) or await bot.fetch_channel(POSITIONS_CHANNEL_ID)
        async for m in channel.history(limit=20):
            if m.author == bot.user and "professor position" in m.content.lower():
                positions_message = m
                break
        if positions_message is None:
            positions_message = await channel.send(build_text())
            print(f"Posted positions message ID: {positions_message.id}")
        else:
            print(f"Reusing existing message ID: {positions_message.id}")
            await positions_message.edit(content=build_text())
        # Clear ALL reactions - no reactions board
        try:
            await positions_message.clear_reactions()
            print("Cleared all reactions")
        except Exception as e:
            print(f"Could not clear reactions: {e}")
    except Exception as e:
        print(f"Could not post message: {e}")

position_group = app_commands.Group(name="position", description="Open or close a professor position")

@position_group.command(name="open", description="Mark a position as OPEN (green)")
@app_commands.describe(role="Which professor position?")
@app_commands.choices(role=[app_commands.Choice(name=r, value=r) for r in POSITIONS])
async def position_open(interaction: discord.Interaction, role: str):
    await update_position(interaction, role, True)

@position_group.command(name="filled", description="Mark a position as FILLED / CLOSED (red)")
@app_commands.describe(role="Which professor position?")
@app_commands.choices(role=[app_commands.Choice(name=r, value=r) for r in POSITIONS])
async def position_filled(interaction: discord.Interaction, role: str):
    await update_position(interaction, role, False)

async def update_position(interaction, role: str, open_it: bool):
    global positions_message
    if not any(r.name in ("Admin", "Staff") for r in interaction.user.roles):
        await interaction.response.send_message("Only Admin / Staff can use this.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    states[role] = open_it
    emoji = POSITIONS[role]
    circle = "🟢" if open_it else "🔴"
    word = "OPEN" if open_it else "FILLED / CLOSED"
    try:
        if positions_message is None:
            channel = bot.get_channel(POSITIONS_CHANNEL_ID) or await bot.fetch_channel(POSITIONS_CHANNEL_ID)
            async for m in channel.history(limit=20):
                if m.author == bot.user and "professor position" in m.content.lower():
                    positions_message = m
                    break
        if positions_message:
            await positions_message.edit(content=build_text())
            # Make sure no reactions come back
            try:
                await positions_message.clear_reactions()
            except:
                pass
        await interaction.followup.send(f"{emoji} {role} is now **{word}** {circle}", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"Error: {e}", ephemeral=True)

bot.tree.add_command(position_group)
bot.run(TOKEN)
