import os
import asyncio
import discord
from dotenv  import load_dotenv

load_dotenv()

async def send_discord_message(message):
    token = os.getenv("DISCORD_BOT_TOKEN")
    user_id = int(os.getenv("DISCORD_USER_ID"))
    
    intents = discord.Intents.default()
    client = discord.Client(intents=intents)
    
    @client.event
    async def on_ready():
        user = await client.fetch_user(user_id)
        await user.send(message)
        await client.close()
    
    await client.start(token)

def notify(message):
    asyncio.run(send_discord_message(message))

if __name__ == '__main__':
    notify("✅ Watchtower Discord test successful!")
