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
        embed = discord.Embed(
            title="🤖 Server Cloner Bot Commands",
            description="Bot for cloning Discord server structures and roles between servers",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="🏗️ `!srvclone [server_id]`",
            value="Clone all channels and categories from another server\n• Aliases: `!sc`\n• Requires: Administrator permissions",
            inline=False
        )
        
        embed.add_field(
            name="🎭 `!roleclone [server_id]`", 
            value="Clone all roles with permissions from another server\n• Aliases: `!rc`\n• Requires: Administrator permissions",
            inline=False
        )
        
        embed.add_field(
            name="ℹ️ How to get Server ID:",
            value="1. Enable Developer Mode in Discord settings\n2. Right-click on server name\n3. Click 'Copy Server ID'",
            inline=False
        )
        
        embed.add_field(
            name="⚠️ Important Notes:",
            value="• Both commands are **destructive** - they delete existing content\n• Bot needs Administrator permissions in both servers\n• Confirmation required before any destructive action",
            inline=False
        )
        
        embed.add_field(
            name="🗑️ `!channeldel`",
            value="Delete the current channel where command is used\n• Use with extreme caution",
            inline=False
        )
        
        embed.add_field(
            name="🗑️ `!channeldel [channel_id]`",
            value="Delete a specific channel by its ID\n• Get channel ID by right-clicking channel",
            inline=False
        )
        
        embed.add_field(
            name="🗑️ `!channeldel [channel_name]`",
            value="Delete any channel with the specified name\n• Example: `!channeldel welcome`",
            inline=False
        )
        
        embed.add_field(
            name="📋 `!embed [title] | [description] | [color]`",
            value="Send custom embedded messages with formatting\n• Use `!embed` alone for detailed help",
            inline=False
        )
        
        embed.add_field(
            name="📢 `!announce [text]`",
            value="Send formatted announcement with timestamp\n• Creates professional announcement embeds",
            inline=False
        )
        
        embed.set_footer(text="Bot created for server management • Use with caution")
        await ctx.send(embed=embed)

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

    @commands.command(name='embed', aliases=['emb'])
    @commands.has_permissions(manage_messages=True)
    async def send_embed(self, ctx, *, content=None):
        """Send a custom embedded message"""
        if not content:
            # Show help for embed command
            help_embed = discord.Embed(
                title="📋 Embed Message Help",
                description="Create custom embedded messages with various formatting options",
                color=discord.Color.blue()
            )
            
            help_embed.add_field(
                name="🔹 Basic Usage:",
                value="`!embed [title] | [description] | [color]`",
                inline=False
            )
            
            help_embed.add_field(
                name="🔹 With Fields:",
                value="`!embed [title] | [description] | [color] | [field1_name:field1_value] | [field2_name:field2_value]`",
                inline=False
            )
            
            help_embed.add_field(
                name="🎨 Color Options:",
                value="red, green, blue, yellow, orange, purple, pink, teal, gold, default",
                inline=False
            )
            
            help_embed.add_field(
                name="📝 Examples:",
                value="```!embed Welcome! | Welcome to our server | blue\n\n!embed Rules | Server rules here | red | Rule 1:Be respectful | Rule 2:No spam```",
                inline=False
            )
            
            help_embed.add_field(
                name="💡 Tips:",
                value="• Use `|` to separate sections\n• Leave sections empty if not needed\n• Fields show as separate boxes in the embed",
                inline=False
            )
            
            await ctx.send(embed=help_embed)
            return
        
        try:
            # Parse the content
            parts = [part.strip() for part in content.split('|')]
            
            # Get title, description, and color
            title = parts[0] if len(parts) > 0 and parts[0] else "Embedded Message"
            description = parts[1] if len(parts) > 1 and parts[1] else ""
            color_name = parts[2].lower() if len(parts) > 2 and parts[2] else "default"
            
            # Color mapping
            color_map = {
                'red': discord.Color.red(),
                'green': discord.Color.green(),
                'blue': discord.Color.blue(),
                'yellow': discord.Color.gold(),
                'orange': discord.Color.orange(),
                'purple': discord.Color.purple(),
                'pink': discord.Color.magenta(),
                'teal': discord.Color.teal(),
                'gold': discord.Color.gold(),
                'default': discord.Color.default()
            }
            
            embed_color = color_map.get(color_name, discord.Color.default())
            
            # Create the embed
            embed = discord.Embed(
                title=title,
                description=description,
                color=embed_color
            )
            
            # Add fields if provided
            if len(parts) > 3:
                for field_part in parts[3:]:
                    if ':' in field_part:
                        field_name, field_value = field_part.split(':', 1)
                        embed.add_field(
                            name=field_name.strip(),
                            value=field_value.strip(),
                            inline=False
                        )
            
            # Add footer with author info
            embed.set_footer(text=f"Created by {ctx.author.display_name}")
            
            # Delete the original command message
            try:
                await ctx.message.delete()
            except:
                pass  # If we can't delete, just continue
            
            # Send the embed
            await ctx.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Error creating embed: {e}")
            error_embed = discord.Embed(
                title="❌ Embed Creation Error",
                description="There was an error creating your embed. Please check the format and try again.",
                color=discord.Color.red()
            )
            await ctx.send(embed=error_embed)

    @commands.command(name='announce', aliases=['ann'])
    @commands.has_permissions(manage_messages=True)
    async def announcement(self, ctx, *, content=None):
        """Send a formatted announcement embed"""
        if not content:
            help_embed = discord.Embed(
                title="📢 Announcement Help",
                description="Create announcement embedded messages",
                color=discord.Color.gold()
            )
            
            help_embed.add_field(
                name="Usage:",
                value="`!announce [announcement text]`",
                inline=False
            )
            
            help_embed.add_field(
                name="Example:",
                value="`!announce Server maintenance will begin at 3 PM EST today`",
                inline=False
            )
            
            await ctx.send(embed=help_embed)
            return
        
        try:
            # Create announcement embed
            embed = discord.Embed(
                title="📢 Announcement",
                description=content,
                color=discord.Color.gold()
            )
            
            embed.set_footer(text=f"Announced by {ctx.author.display_name}")
            embed.timestamp = ctx.message.created_at
            
            # Delete the original command message
            try:
                await ctx.message.delete()
            except:
                pass
            
            # Send the announcement
            await ctx.send(embed=embed)
            
        except Exception as e:
            logger.error(f"Error creating announcement: {e}")
            error_embed = discord.Embed(
                title="❌ Announcement Error",
                description="There was an error creating your announcement.",
                color=discord.Color.red()
            )
            await ctx.send(embed=error_embed)

    def create_progress_bar(self, percentage, length=20):
        """Create a visual progress bar"""
        filled = int(length * percentage / 100)
        bar = "█" * filled + "░" * (length - filled)
        return f"[{bar}]"

async def setup(bot):
    await bot.add_cog(CloneCommands(bot))