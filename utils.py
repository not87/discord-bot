import discord
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

def format_time(timestamp):
    """Format timestamp for display"""
    return timestamp.strftime("%Y-%m-%d %H:%M:%S")

def create_confirmation_embed(source_guild: discord.Guild, target_guild: discord.Guild) -> discord.Embed:
    """Create a confirmation embed for the cloning operation"""
    embed = discord.Embed(
        title="⚠️ Server Clone Confirmation",
        description="**WARNING: This operation is destructive and irreversible!**",
        color=discord.Color.red()
    )
    
    embed.add_field(
        name="📤 Source Server (TO BE WIPED)",
        value=f"**{source_guild.name}**\nID: `{source_guild.id}`\nChannels: {len(source_guild.channels)}",
        inline=True
    )
    
    embed.add_field(
        name="📥 Target Server (TO CLONE FROM)",
        value=f"**{target_guild.name}**\nID: `{target_guild.id}`\nChannels: {len(target_guild.channels)}",
        inline=True
    )
    
    embed.add_field(
        name="🔄 What will happen:",
        value=(
            "1. **ALL channels** in the current server will be **DELETED**\n"
            "2. All categories, text channels, and voice channels from the target server will be recreated\n"
            "3. Channel permissions will be copied where possible\n"
            "4. This process cannot be undone!"
        ),
        inline=False
    )
    
    embed.add_field(
        name="⏱️ Estimated Time:",
        value=f"~{estimate_operation_time(len(source_guild.channels), len(target_guild.channels))} minutes",
        inline=False
    )
    
    embed.set_footer(
        text="React with ✅ to confirm or ❌ to cancel (30 seconds timeout)",
        icon_url="https://cdn.discordapp.com/emojis/⚠️.png"
    )
    
    return embed

def estimate_operation_time(source_channels: int, target_channels: int) -> int:
    """Estimate the time needed for the operation in minutes"""
    # Rough estimate: 0.5s per deletion + 0.3s per creation + overhead
    deletion_time = source_channels * 0.5
    creation_time = target_channels * 0.3
    overhead = 10  # Account for API delays and processing
    
    total_seconds = deletion_time + creation_time + overhead
    return max(1, int(total_seconds / 60))

def safe_channel_name(name: str) -> str:
    """Ensure channel name follows Discord's naming conventions"""
    # Discord channel names must be lowercase, no spaces, limited special chars
    safe_name = name.lower().replace(' ', '-')
    safe_name = ''.join(c for c in safe_name if c.isalnum() or c in '-_')
    
    # Ensure it's not empty and not too long
    if not safe_name:
        safe_name = "unnamed-channel"
    
    return safe_name[:100]  # Discord channel name limit

def log_operation(operation: str, guild: discord.Guild, details: str = ""):
    """Log an operation for debugging and audit purposes"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_message = f"[{timestamp}] {operation} in {guild.name} ({guild.id})"
    
    if details:
        log_message += f" - {details}"
    
    logger.info(log_message)

def validate_guild_permissions(guild: discord.Guild, bot_member: discord.Member) -> tuple[bool, str]:
    """
    Validate that the bot has necessary permissions in the guild
    
    Returns:
        tuple: (is_valid, error_message)
    """
    required_permissions = [
        'administrator',
        'manage_channels',
        'manage_roles'
    ]
    
    missing_permissions = []
    
    for perm_name in required_permissions:
        if not getattr(bot_member.guild_permissions, perm_name, False):
            missing_permissions.append(perm_name.replace('_', ' ').title())
    
    if missing_permissions:
        error_msg = f"Missing permissions: {', '.join(missing_permissions)}"
        return False, error_msg
    
    return True, ""

def create_progress_embed(title: str, description: str, current: int = 0, total: int = 0) -> discord.Embed:
    """Create a progress embed for long-running operations"""
    embed = discord.Embed(
        title=title,
        description=description,
        color=discord.Color.blue()
    )
    
    if total > 0:
        percentage = (current / total) * 100
        progress_bar = create_progress_bar(percentage)
        embed.add_field(
            name="Progress",
            value=f"{progress_bar} {current}/{total} ({percentage:.1f}%)",
            inline=False
        )
    
    embed.timestamp = datetime.utcnow()
    return embed

def create_progress_bar(percentage: float, length: int = 20) -> str:
    """Create a visual progress bar"""
    filled = int(length * percentage / 100)
    empty = length - filled
    
    bar = "█" * filled + "░" * empty
    return f"[{bar}]"

def truncate_text(text: str, max_length: int = 1024) -> str:
    """Truncate text to fit Discord embed field limits"""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."

class RateLimiter:
    """Simple rate limiter for Discord API calls"""
    
    def __init__(self, calls_per_second: float = 2.0):
        self.calls_per_second = calls_per_second
        self.last_call = 0
    
    async def wait(self):
        """Wait if necessary to respect rate limits"""
        import time
        import asyncio
        
        now = time.time()
        time_since_last = now - self.last_call
        min_interval = 1.0 / self.calls_per_second
        
        if time_since_last < min_interval:
            sleep_time = min_interval - time_since_last
            await asyncio.sleep(sleep_time)
        
        self.last_call = time.time()
