import discord
from discord.ext import commands
import asyncio
import logging
from server_cloner import ServerCloner

logger = logging.getLogger(__name__)

class CloneCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='srvclone', aliases=['sc'])
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(administrator=True, manage_channels=True)
    async def clone_server(self, ctx, server_id: int):
        """Clone all channels and categories from another server"""
        try:
            # Get target guild
            target_guild = self.bot.get_guild(server_id)
            if not target_guild:
                embed = discord.Embed(
                    title="❌ Server Not Found",
                    description="I couldn't find that server. Make sure:\n• The server ID is correct\n• I'm a member of that server\n• The server exists",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
                return
            
            # Check bot permissions in target guild
            if not target_guild.me.guild_permissions.administrator:
                embed = discord.Embed(
                    title="❌ Missing Permissions",
                    description=f"I need Administrator permissions in `{target_guild.name}` to read channels.",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
                return
            
            # Create confirmation embed
            embed = discord.Embed(
                title="🏗️ Server Clone Confirmation",
                description=f"**WARNING: This will delete ALL channels and recreate them from:**\n`{target_guild.name}`",
                color=discord.Color.orange()
            )
            
            embed.add_field(
                name="📊 Current Server",
                value=f"**{ctx.guild.name}**\nChannels: {len(ctx.guild.channels)}",
                inline=True
            )
            
            embed.add_field(
                name="📊 Target Server", 
                value=f"**{target_guild.name}**\nChannels: {len(target_guild.channels)}",
                inline=True
            )
            
            embed.add_field(
                name="⚠️ What will happen:",
                value="• Delete ALL existing channels\n• Create channels from target server\n• Copy permissions and settings\n• Maintain category structure",
                inline=False
            )
            
            embed.set_footer(text="React with ✅ to confirm or ❌ to cancel | 30 second timeout")
            
            confirmation_msg = await ctx.send(embed=embed)
            await confirmation_msg.add_reaction("✅")
            await confirmation_msg.add_reaction("❌")
            
            def check(reaction, user):
                return (user == ctx.author and 
                       str(reaction.emoji) in ["✅", "❌"] and 
                       reaction.message.id == confirmation_msg.id)
            
            try:
                reaction, user = await self.bot.wait_for('reaction_add', timeout=30.0, check=check)
                
                if str(reaction.emoji) == "❌":
                    embed = discord.Embed(
                        title="❌ Server Clone Cancelled",
                        description="Server cloning operation has been cancelled.",
                        color=discord.Color.red()
                    )
                    await confirmation_msg.edit(embed=embed)
                    return
                
                elif str(reaction.emoji) == "✅":
                    await self.start_cloning_process(ctx, confirmation_msg, target_guild)
                    
            except asyncio.TimeoutError:
                embed = discord.Embed(
                    title="⏰ Server Clone Timeout",
                    description="Server cloning confirmation timed out.",
                    color=discord.Color.red()
                )
                await confirmation_msg.edit(embed=embed)
                
        except Exception as e:
            logger.error(f"Error in server clone command: {e}")
            embed = discord.Embed(
                title="❌ Error",
                description="An error occurred while setting up server cloning.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)

    @commands.command(name='roleclone', aliases=['rc'])
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(administrator=True, manage_roles=True)
    async def clone_roles(self, ctx, server_id: int):
        """Clone roles from another server"""
        try:
            # Get target guild
            target_guild = self.bot.get_guild(server_id)
            if not target_guild:
                embed = discord.Embed(
                    title="❌ Server Not Found",
                    description="I couldn't find that server. Make sure:\n• The server ID is correct\n• I'm a member of that server\n• The server exists",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
                return
            
            # Check bot permissions in target guild
            if not target_guild.me.guild_permissions.view_audit_log:
                embed = discord.Embed(
                    title="❌ Missing Permissions",
                    description=f"I need Administrator permissions in `{target_guild.name}` to read roles.",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
                return
            
            # Create confirmation embed
            embed = discord.Embed(
                title="🎭 Role Clone Confirmation",
                description=f"**WARNING: This will delete ALL current roles and replace them with roles from:**\n`{target_guild.name}`",
                color=discord.Color.orange()
            )
            
            embed.add_field(
                name="📊 Current Server",
                value=f"**{ctx.guild.name}**\nRoles: {len([r for r in ctx.guild.roles if r.name != '@everyone' and not r.managed])}",
                inline=True
            )
            
            embed.add_field(
                name="📊 Target Server", 
                value=f"**{target_guild.name}**\nRoles: {len([r for r in target_guild.roles if r.name != '@everyone' and not r.managed])}",
                inline=True
            )
            
            embed.add_field(
                name="⚠️ What will happen:",
                value="• Delete all existing roles (except @everyone and bot roles)\n• Create roles from target server with same permissions\n• Maintain role hierarchy and order",
                inline=False
            )
            
            embed.set_footer(text="React with ✅ to confirm or ❌ to cancel | 30 second timeout")
            
            confirmation_msg = await ctx.send(embed=embed)
            await confirmation_msg.add_reaction("✅")
            await confirmation_msg.add_reaction("❌")
            
            def check(reaction, user):
                return (user == ctx.author and 
                       str(reaction.emoji) in ["✅", "❌"] and 
                       reaction.message.id == confirmation_msg.id)
            
            try:
                reaction, user = await self.bot.wait_for('reaction_add', timeout=30.0, check=check)
                
                if str(reaction.emoji) == "❌":
                    embed = discord.Embed(
                        title="❌ Role Clone Cancelled",
                        description="Role cloning operation has been cancelled.",
                        color=discord.Color.red()
                    )
                    await confirmation_msg.edit(embed=embed)
                    return
                
                elif str(reaction.emoji) == "✅":
                    await self.start_role_cloning_process(ctx, confirmation_msg, target_guild)
                    
            except asyncio.TimeoutError:
                embed = discord.Embed(
                    title="⏰ Role Clone Timeout",
                    description="Role cloning confirmation timed out.",
                    color=discord.Color.red()
                )
                await confirmation_msg.edit(embed=embed)
                
        except Exception as e:
            logger.error(f"Error in role clone command: {e}")
            embed = discord.Embed(
                title="❌ Error",
                description="An error occurred while setting up role cloning.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)

    async def start_cloning_process(self, ctx, message, target_guild):
        """Start the server cloning process with progress updates"""
        cloner = ServerCloner(self.bot)
        
        # Create progress embed
        progress_embed = discord.Embed(
            title="🔄 Cloning in Progress",
            description="Starting server cloning process...",
            color=discord.Color.yellow()
        )
        progress_embed.add_field(name="Status", value="Initializing...", inline=False)
        
        await message.edit(embed=progress_embed)
        
        try:
            # Define progress callback
            async def progress_callback(status, current=0, total=0):
                progress_embed.clear_fields()
                progress_embed.add_field(name="Status", value=status, inline=False)
                
                if total > 0:
                    percentage = (current / total) * 100
                    progress_bar = self.create_progress_bar(percentage)
                    progress_embed.add_field(
                        name="Progress", 
                        value=f"{progress_bar} {current}/{total} ({percentage:.1f}%)", 
                        inline=False
                    )
                
                try:
                    await message.edit(embed=progress_embed)
                except discord.NotFound:
                    # Message may have been deleted, skip updating progress
                    pass
            
            # Start cloning
            success = await cloner.clone_server(ctx.guild, target_guild, progress_callback)
            
            if success:
                success_embed = discord.Embed(
                    title="✅ Cloning Complete!",
                    description=f"Successfully cloned server structure from `{target_guild.name}`",
                    color=discord.Color.green()
                )
            else:
                success_embed = discord.Embed(
                    title="❌ Cloning Failed",
                    description="The cloning process failed. Please check the logs for details.",
                    color=discord.Color.red()
                )
            
            try:
                await message.edit(embed=success_embed)
            except discord.NotFound:
                # Original message may have been deleted during channel deletion
                await ctx.send(embed=success_embed)
            
        except Exception as e:
            logger.error(f"Error during cloning process: {e}")
            error_embed = discord.Embed(
                title="❌ Cloning Error",
                description=f"An error occurred during cloning: {str(e)}",
                color=discord.Color.red()
            )
            try:
                await message.edit(embed=error_embed)
            except discord.NotFound:
                # Original message may have been deleted during channel deletion
                await ctx.send(embed=error_embed)

    async def start_role_cloning_process(self, ctx, message, target_guild):
        """Start the role cloning process with progress updates"""
        cloner = ServerCloner(self.bot)
        
        # Create progress embed
        progress_embed = discord.Embed(
            title="🎭 Role Cloning in Progress",
            description="Starting role cloning process...",
            color=discord.Color.yellow()
        )
        progress_embed.add_field(name="Status", value="Initializing...", inline=False)
        
        await message.edit(embed=progress_embed)
        
        try:
            # Define progress callback
            async def progress_callback(status, current=0, total=0):
                progress_embed.clear_fields()
                progress_embed.add_field(name="Status", value=status, inline=False)
                
                if total > 0:
                    percentage = (current / total) * 100
                    progress_bar = self.create_progress_bar(percentage)
                    progress_embed.add_field(
                        name="Progress", 
                        value=f"{progress_bar} {current}/{total} ({percentage:.1f}%)", 
                        inline=False
                    )
                
                try:
                    await message.edit(embed=progress_embed)
                except discord.NotFound:
                    # Message may have been deleted, skip updating progress
                    pass
            
            # Start role cloning
            success = await cloner.clone_roles(ctx.guild, target_guild, progress_callback)
            
            if success:
                success_embed = discord.Embed(
                    title="✅ Role Cloning Complete!",
                    description=f"Successfully cloned roles from `{target_guild.name}`",
                    color=discord.Color.green()
                )
            else:
                success_embed = discord.Embed(
                    title="❌ Role Cloning Failed",
                    description="The role cloning process failed. Please check the logs for details.",
                    color=discord.Color.red()
                )
            
            try:
                await message.edit(embed=success_embed)
            except discord.NotFound:
                # Original message may have been deleted during role deletion
                await ctx.send(embed=success_embed)
            
        except Exception as e:
            logger.error(f"Error during role cloning process: {e}")
            error_embed = discord.Embed(
                title="❌ Role Cloning Error",
                description=f"An error occurred during role cloning: {str(e)}",
                color=discord.Color.red()
            )
            try:
                await message.edit(embed=error_embed)
            except discord.NotFound:
                # Original message may have been deleted during role deletion
                await ctx.send(embed=error_embed)

    @commands.command(name='help')
    async def help_command(self, ctx):
        """Show available commands"""
        help_text = """**Server Cloner Bot Commands**

**!srvclone [server_id]** (alias: !sc)
- Clone all channels and categories from another server
- Requires Administrator permissions

**!roleclone [server_id]** (alias: !rc)
- Clone all roles with permissions from another server  
- Requires Administrator permissions

**!channeldel**
- Delete the current channel where command is used
- Use with extreme caution

**!channeldel [channel_id]**
- Delete a specific channel by its ID
- Get channel ID by right-clicking channel

**!channeldel [channel_name]**
- Delete any channel with the specified name
- Example: !channeldel welcome

**!purge [amount]**
- Delete specified number of messages from current channel
- Can delete up to 10,000 messages quickly
- Requires Manage Messages permission

**!purgeuser [user] [amount]**
- Delete messages from specific user in current channel
- Checks last [amount] messages (default 100, max 1000)
- Requires Manage Messages permission

**!setwelcome [#channel] [message]**
- Set welcome message for new members
- Use {user} in message to mention the new member
- Example: !setwelcome #general Welcome {user} to our server!

**!removewelcome**
- Remove welcome message for this server

**!testwelcome**
- Test the welcome message with yourself

**How to get Server ID:**
1. Enable Developer Mode in Discord settings
2. Right-click on server name
3. Click 'Copy Server ID'

**Important Notes:**
- Both commands are destructive - they delete existing content
- Bot needs Administrator permissions in both servers
- Confirmation required before any destructive action
- Bot created for server management - Use with caution"""
        
        await ctx.send(help_text)

    @commands.command(name='purge')
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def purge_messages(self, ctx, amount: int = 0):
        """Purge messages from the current channel"""
        if amount == 0:
            await ctx.send("Please specify the number of messages to purge. Example: `!purge 100`")
            return
        
        if amount <= 0:
            await ctx.send("Please specify a positive number of messages to purge.")
            return
        
        if amount > 10000:
            await ctx.send("Cannot purge more than 10,000 messages at once for safety reasons.")
            return
        
        try:
            # Delete the command message first
            await ctx.message.delete()
            
            # Send status message
            status_msg = await ctx.send(f"Starting to purge {amount} messages...")
            
            deleted_count = 0
            
            # Discord bulk delete can only handle messages less than 14 days old
            # and max 100 messages per bulk delete operation
            while deleted_count < amount:
                # Calculate how many messages to delete in this batch
                batch_size = min(100, amount - deleted_count)
                
                # Get messages to delete
                messages = []
                async for message in ctx.channel.history(limit=batch_size):
                    if message.id != status_msg.id:  # Don't delete our status message
                        messages.append(message)
                
                if not messages:
                    break  # No more messages to delete
                
                # Try bulk delete first (for messages < 14 days old)
                try:
                    await ctx.channel.delete_messages(messages)
                    deleted_count += len(messages)
                except discord.HTTPException:
                    # If bulk delete fails, delete messages individually
                    for message in messages:
                        try:
                            await message.delete()
                            deleted_count += 1
                        except discord.NotFound:
                            pass  # Message already deleted
                        except discord.Forbidden:
                            await status_msg.edit(content=f"Missing permissions to delete some messages. Deleted {deleted_count} messages.")
                            return
                
                # Update status message periodically
                if deleted_count % 100 == 0 or deleted_count >= amount:
                    try:
                        await status_msg.edit(content=f"Purged {deleted_count}/{amount} messages...")
                    except discord.NotFound:
                        # Status message was deleted, create a new one
                        status_msg = await ctx.send(f"Purged {deleted_count}/{amount} messages...")
            
            # Final status update
            try:
                await status_msg.edit(content=f"Successfully purged {deleted_count} messages!")
                # Delete the status message after 5 seconds
                await asyncio.sleep(5)
                await status_msg.delete()
            except discord.NotFound:
                pass
            
        except discord.Forbidden:
            await ctx.send("I don't have permission to delete messages in this channel.")
        except Exception as e:
            logger.error(f"Error in purge command: {e}")
            await ctx.send(f"An error occurred while purging messages: {str(e)}")

    @commands.command(name='purgeuser')
    @commands.has_permissions(manage_messages=True)
    @commands.bot_has_permissions(manage_messages=True)
    async def purge_user_messages(self, ctx, user: discord.Member, amount: int = 100):
        """Purge messages from a specific user"""
        if amount <= 0:
            await ctx.send("Please specify a positive number of messages to check.")
            return
        
        if amount > 1000:
            await ctx.send("Cannot check more than 1000 messages at once for safety reasons.")
            return
        
        try:
            # Delete the command message
            await ctx.message.delete()
            
            status_msg = await ctx.send(f"Searching for messages from {user.mention} in the last {amount} messages...")
            
            deleted_count = 0
            messages_to_delete = []
            
            # Collect messages from the specified user
            async for message in ctx.channel.history(limit=amount):
                if message.author == user and message.id != status_msg.id:
                    messages_to_delete.append(message)
            
            if not messages_to_delete:
                await status_msg.edit(content=f"No messages found from {user.mention} in the last {amount} messages.")
                await asyncio.sleep(3)
                await status_msg.delete()
                return
            
            await status_msg.edit(content=f"Found {len(messages_to_delete)} messages from {user.mention}. Deleting...")
            
            # Delete messages in batches
            for i in range(0, len(messages_to_delete), 100):
                batch = messages_to_delete[i:i+100]
                try:
                    await ctx.channel.delete_messages(batch)
                    deleted_count += len(batch)
                except discord.HTTPException:
                    # Delete individually if bulk delete fails
                    for message in batch:
                        try:
                            await message.delete()
                            deleted_count += 1
                        except:
                            pass
            
            await status_msg.edit(content=f"Successfully deleted {deleted_count} messages from {user.mention}!")
            await asyncio.sleep(5)
            await status_msg.delete()
            
        except Exception as e:
            logger.error(f"Error in purgeuser command: {e}")
            await ctx.send(f"An error occurred: {str(e)}")

    @commands.command(name='setwelcome')
    @commands.has_permissions(administrator=True)
    async def set_welcome_channel(self, ctx, channel: discord.TextChannel = None, *, message: str = None):
        """Set welcome message for new members"""
        if channel is None:
            await ctx.send("Please specify a channel. Example: `!setwelcome #general Welcome {user}!`")
            return
        
        if message is None:
            await ctx.send("Please specify a welcome message. Use {user} to mention the new member.\nExample: `!setwelcome #general Welcome {user} to our server!`")
            return
        
        # Store welcome settings in bot's memory (in a real bot, you'd use a database)
        if not hasattr(self.bot, 'welcome_settings'):
            self.bot.welcome_settings = {}
        
        self.bot.welcome_settings[ctx.guild.id] = {
            'channel_id': channel.id,
            'message': message
        }
        
        await ctx.send(f"Welcome message set for {channel.mention}!\nMessage: {message.replace('{user}', '@NewMember')}")

    @commands.command(name='removewelcome')
    @commands.has_permissions(administrator=True)
    async def remove_welcome(self, ctx):
        """Remove welcome message for this server"""
        if not hasattr(self.bot, 'welcome_settings'):
            self.bot.welcome_settings = {}
        
        if ctx.guild.id in self.bot.welcome_settings:
            del self.bot.welcome_settings[ctx.guild.id]
            await ctx.send("Welcome message removed for this server.")
        else:
            await ctx.send("No welcome message was set for this server.")

    @commands.command(name='testwelcome')
    @commands.has_permissions(administrator=True)
    async def test_welcome(self, ctx):
        """Test the welcome message with yourself"""
        if not hasattr(self.bot, 'welcome_settings'):
            self.bot.welcome_settings = {}
        
        if ctx.guild.id not in self.bot.welcome_settings:
            await ctx.send("No welcome message is set for this server. Use `!setwelcome` first.")
            return
        
        settings = self.bot.welcome_settings[ctx.guild.id]
        channel = self.bot.get_channel(settings['channel_id'])
        
        if not channel:
            await ctx.send("The welcome channel no longer exists. Please set a new one.")
            return
        
        welcome_msg = settings['message'].replace('{user}', ctx.author.mention)
        await channel.send(welcome_msg)
        await ctx.send(f"Test welcome message sent to {channel.mention}")

    @commands.command(name='channeldel', aliases=['chdel'])
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(manage_channels=True)
    async def delete_channel(self, ctx, target=None):
        """Delete channels by various methods"""
        try:
            if target is None:
                # Delete current channel
                channel_to_delete = ctx.channel
                
                # Send confirmation in DM or another channel first
                confirmation_embed = discord.Embed(
                    title="🗑️ Channel Deletion Confirmation",
                    description=f"**WARNING: This will permanently delete:**\n`#{channel_to_delete.name}`",
                    color=discord.Color.red()
                )
                confirmation_embed.add_field(
                    name="⚠️ This action cannot be undone!",
                    value="React with ✅ to confirm deletion or ❌ to cancel",
                    inline=False
                )
                
                confirmation_msg = await ctx.send(embed=confirmation_embed)
                await confirmation_msg.add_reaction("✅")
                await confirmation_msg.add_reaction("❌")
                
                def check(reaction, user):
                    return (user == ctx.author and 
                           str(reaction.emoji) in ["✅", "❌"] and 
                           reaction.message.id == confirmation_msg.id)
                
                try:
                    reaction, user = await self.bot.wait_for('reaction_add', timeout=15.0, check=check)
                    
                    if str(reaction.emoji) == "❌":
                        embed = discord.Embed(
                            title="❌ Channel Deletion Cancelled",
                            description="Channel deletion has been cancelled.",
                            color=discord.Color.green()
                        )
                        await confirmation_msg.edit(embed=embed)
                        return
                    
                    elif str(reaction.emoji) == "✅":
                        await channel_to_delete.delete(reason=f"Channel deletion requested by {ctx.author}")
                        
                except asyncio.TimeoutError:
                    embed = discord.Embed(
                        title="⏰ Channel Deletion Timeout",
                        description="Channel deletion confirmation timed out.",
                        color=discord.Color.red()
                    )
                    await confirmation_msg.edit(embed=embed)
                    
            else:
                # Try to parse as channel ID first
                try:
                    channel_id = int(target)
                    channel_to_delete = self.bot.get_channel(channel_id)
                    
                    if not channel_to_delete:
                        embed = discord.Embed(
                            title="❌ Channel Not Found",
                            description=f"Could not find a channel with ID: `{channel_id}`",
                            color=discord.Color.red()
                        )
                        await ctx.send(embed=embed)
                        return
                        
                    if channel_to_delete.guild != ctx.guild:
                        embed = discord.Embed(
                            title="❌ Invalid Channel",
                            description="That channel is not in this server.",
                            color=discord.Color.red()
                        )
                        await ctx.send(embed=embed)
                        return
                        
                except ValueError:
                    # Not a number, treat as channel name
                    channels_found = [ch for ch in ctx.guild.channels if ch.name.lower() == target.lower()]
                    
                    if not channels_found:
                        embed = discord.Embed(
                            title="❌ Channel Not Found",
                            description=f"Could not find any channel named: `{target}`",
                            color=discord.Color.red()
                        )
                        await ctx.send(embed=embed)
                        return
                    
                    if len(channels_found) > 1:
                        channel_list = "\n".join([f"• #{ch.name} (ID: {ch.id})" for ch in channels_found[:5]])
                        if len(channels_found) > 5:
                            channel_list += f"\n• ... and {len(channels_found) - 5} more"
                            
                        embed = discord.Embed(
                            title="🔍 Multiple Channels Found",
                            description=f"Found {len(channels_found)} channels named `{target}`:\n\n{channel_list}\n\nUse channel ID for specific deletion.",
                            color=discord.Color.orange()
                        )
                        await ctx.send(embed=embed)
                        return
                    
                    channel_to_delete = channels_found[0]
                
                # Confirm deletion for ID/name targets
                confirmation_embed = discord.Embed(
                    title="🗑️ Channel Deletion Confirmation",
                    description=f"**WARNING: This will permanently delete:**\n`#{channel_to_delete.name}` (ID: {channel_to_delete.id})",
                    color=discord.Color.red()
                )
                confirmation_embed.add_field(
                    name="⚠️ This action cannot be undone!",
                    value="React with ✅ to confirm deletion or ❌ to cancel",
                    inline=False
                )
                
                confirmation_msg = await ctx.send(embed=confirmation_embed)
                await confirmation_msg.add_reaction("✅")
                await confirmation_msg.add_reaction("❌")
                
                def check(reaction, user):
                    return (user == ctx.author and 
                           str(reaction.emoji) in ["✅", "❌"] and 
                           reaction.message.id == confirmation_msg.id)
                
                try:
                    reaction, user = await self.bot.wait_for('reaction_add', timeout=15.0, check=check)
                    
                    if str(reaction.emoji) == "❌":
                        embed = discord.Embed(
                            title="❌ Channel Deletion Cancelled",
                            description="Channel deletion has been cancelled.",
                            color=discord.Color.green()
                        )
                        await confirmation_msg.edit(embed=embed)
                        return
                    
                    elif str(reaction.emoji) == "✅":
                        await channel_to_delete.delete(reason=f"Channel deletion requested by {ctx.author}")
                        
                        success_embed = discord.Embed(
                            title="✅ Channel Deleted",
                            description=f"Successfully deleted channel: `#{channel_to_delete.name}`",
                            color=discord.Color.green()
                        )
                        await confirmation_msg.edit(embed=success_embed)
                        
                except asyncio.TimeoutError:
                    embed = discord.Embed(
                        title="⏰ Channel Deletion Timeout",
                        description="Channel deletion confirmation timed out.",
                        color=discord.Color.red()
                    )
                    await confirmation_msg.edit(embed=embed)
                    
        except Exception as e:
            logger.error(f"Error in channel deletion command: {e}")
            embed = discord.Embed(
                title="❌ Error",
                description="An error occurred while trying to delete the channel.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)



    def create_progress_bar(self, percentage, length=20):
        """Create a visual progress bar"""
        filled = int(length * percentage / 100)
        bar = "█" * filled + "░" * (length - filled)
        return f"[{bar}]"

async def setup(bot):
    await bot.add_cog(CloneCommands(bot))