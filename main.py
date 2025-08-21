import discord
from discord.ext import commands
import asyncio
import logging
import os
from config import Config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class ServerCloneBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.guilds = True
        
        super().__init__(
            command_prefix='!',
            intents=intents,
            help_command=None
        )
        
    async def on_ready(self):
        logger.info(f'{self.user} has logged in successfully!')
        logger.info(f'Bot is in {len(self.guilds)} servers')
        
        # Set bot status
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching,
                name="for !srvclone and !roleclone commands"
            )
        )
        
        # Load commands
        try:
            await self.load_extension('bot_commands')
            logger.info("Commands loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load commands: {e}")
        
    async def on_member_join(self, member):
        """Handle when a new member joins the server"""
        if not hasattr(self, 'welcome_settings'):
            self.welcome_settings = {}
        
        guild_id = member.guild.id
        if guild_id in self.welcome_settings:
            settings = self.welcome_settings[guild_id]
            channel = self.get_channel(settings['channel_id'])
            
            if channel:
                welcome_msg = settings['message'].replace('{user}', member.mention)
                try:
                    await channel.send(welcome_msg)
                    logger.info(f"Sent welcome message for {member} in {member.guild.name}")
                except Exception as e:
                    logger.error(f"Failed to send welcome message: {e}")
        
    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send("❌ You don't have the required permissions to use this command.")
        elif isinstance(error, commands.BotMissingPermissions):
            await ctx.send("❌ I don't have the required permissions to perform this action.")
        elif isinstance(error, commands.CommandNotFound):
            return  # Ignore unknown commands
        else:
            logger.error(f"Unexpected error: {error}")
            await ctx.send("❌ An unexpected error occurred. Please check the logs.")

def main():
    # Get bot token from environment
    token = os.getenv('DISCORD_BOT_TOKEN')
    if not token:
        logger.error("DISCORD_BOT_TOKEN environment variable not found!")
        return
    
    # Create bot instance
    bot = ServerCloneBot()
    
    # Run the bot
    try:
        bot.run(token)
    except Exception as e:
        logger.error(f"Failed to start bot: {e}")

if __name__ == "__main__":
    main()
