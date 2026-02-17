import discord
from discord.ext import commands
import os
from threading import Thread
from flask import Flask

# --- CONFIGURATION ---
# The token will be set as an environment variable on Render.
TOKEN = os.getenv('DISCORD_TOKEN')
COMMAND_PREFIX = '!'

# Enable necessary intents.
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=COMMAND_PREFIX, intents=intents)

# --- BOT EVENTS ---
@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')
    print('------')
    # Optional: Set a custom status
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name='over the server'))

# --- COMMANDS ---
@bot.command(name='ping', help='Check bot latency.')
async def ping(ctx):
    await ctx.send(f'Pong! Latency: {round(bot.latency * 1000)}ms')

@bot.command(name='echo', help='Echoes back your message.')
async def echo(ctx, *, message: str):
    await ctx.send(message)

@bot.command(name='info', help='Display info about a user or the server.')
async def info(ctx, target: discord.Member = None):
    target = target or ctx.author
    embed = discord.Embed(
        title=f'User Info: {target.name}',
        description=f'ID: {target.id}',
        color=discord.Color.blue()
    )
    embed.add_field(name='Joined Server', value=target.joined_at.strftime('%Y-%m-%d'), inline=True)
    embed.add_field(name='Created Account', value=target.created_at.strftime('%Y-%m-%d'), inline=True)
    embed.set_thumbnail(url=target.avatar.url if target.avatar else target.default_avatar.url)
    await ctx.send(embed=embed)

# --- ERROR HANDLING ---
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return  # Ignore unknown commands
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f'Missing argument: {error.param.name}')
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send('You do not have permission to use this command.')
    else:
        await ctx.send(f'An error occurred: {error}')

# --- FLASK WEB SERVER FOR RENDER HEALTH CHECKS ---
app = Flask(__name__)

@app.route('/')
def home():
    """Simple health check endpoint to keep the bot awake on Render."""
    return "Bot is running!", 200

def run_flask():
    """Runs the Flask server in a separate thread."""
    # Render provides the port via the PORT environment variable
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

# Start Flask in a separate thread so it doesn't block the bot
Thread(target=run_flask).start()

# --- RUN BOT ---
if TOKEN is None:
    print("Error: DISCORD_TOKEN environment variable not set.")
else:
    bot.run(TOKEN)
